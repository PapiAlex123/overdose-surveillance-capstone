# ============================================================
# API SERVER - REAL-TIME OVERDOSE SURVEILLANCE DASHBOARD
# ============================================================

from pathlib import Path
from contextlib import asynccontextmanager
from datetime import date, datetime
from typing import Literal, Optional
import asyncio
import json
import logging

import pandas as pd
import numpy as np
import requests
from fastapi import FastAPI, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    ValidationError,
    model_validator,
)

# ============================================================
# PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "synthetic_overdose_events_v1.csv"
FRONTEND_DIR = BASE_DIR / "frontend"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("overdose_api")

# ============================================================
# BACKEND INITIALIZATION
# ============================================================

from replay_engine import ChronologicalReplay
from detector_integration import DetectorIntegration
from investigation_agent import investigate_alert, investigate_evidence
from ml_engine.contracts import Jurisdiction
from ml_engine.models.ensemble.evidence_tools import (
    AssessmentRequest,
    EvidenceIdentityRequest,
    EvidenceToolContext,
    PriorEvidenceRequest,
    WeeklyEvidenceRequest,
    compare_anomaly_methods,
    compare_forecast_components,
    get_prior_evidence_context,
    get_weekly_evidence,
    get_ensemble_assessment,
)
from ml_engine.models.ensemble.published_reader import (
    EvidenceNotFoundError,
    EvidencePublicationError,
    PublishedEvidenceReader,
)


@asynccontextmanager
async def app_lifespan(_):
    global published_evidence_reader

    try:
        published_evidence_reader = PublishedEvidenceReader()
        logger.info(
            "Verified pinned Phase 2G evidence publication %s.",
            published_evidence_reader.run_id,
        )
    except EvidencePublicationError:
        published_evidence_reader = None
        logger.exception("Pinned Phase 2G evidence is unavailable.")
    yield


app = FastAPI(
    title="Real-Time Overdose Surveillance API",
    description="API bridge for the overdose surveillance prototype",
    version="1.0.0",
    lifespan=app_lifespan,
)


def make_json_safe(obj):
    if isinstance(obj, dict):
        return {
            key: make_json_safe(value)
            for key, value in obj.items()
        }
    elif isinstance(obj, list):
        return [make_json_safe(value) for value in obj]
    elif isinstance(obj, pd.Timestamp):
        return obj.isoformat()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj) if np.isfinite(obj) else None
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, np.ndarray):
        return make_json_safe(obj.tolist())
    elif isinstance(obj, float) and not np.isfinite(obj):
        return None
    else:
        return obj


# ============================================================
# REPLAY CONFIGURATION
# ============================================================

EVALUATION_INTERVAL = pd.Timedelta(hours=1)

# ============================================================
# GLOBAL REPLAY STATE
# ============================================================

replay = None
detector_system = None
published_evidence_reader: Optional[PublishedEvidenceReader] = None

accumulated_events = pd.DataFrame()

simulation_running = False
simulation_speed = 10

current_simulated_time = None

# ============================================================
# INITIALIZATION FUNCTION
# ============================================================

def initialize_backend():
    global replay
    global detector_system
    global accumulated_events
    global simulation_running
    global current_simulated_time

    logger.info("Initializing surveillance backend...")

    replay = ChronologicalReplay(
        str(DATASET_PATH)
    )

    detector_system = DetectorIntegration(
        db_path=str(BASE_DIR / "api_replay.db")
    )

    accumulated_events = pd.DataFrame()

    simulation_running = False
    current_simulated_time = None

    logger.info("Backend initialized successfully.")
    logger.info("Dataset events: %s", len(replay.events))


# Initialize immediately when API module loads
initialize_backend()


# ============================================================
# API REQUEST MODELS
# ============================================================

class SpeedRequest(BaseModel):
    speed: int


class ChatRequest(BaseModel):
    alert_id: Optional[str] = None
    question: str


class EvidenceInvestigationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dataset_id: Literal["frozen_stage4_v1"]
    copy_id: StrictInt = Field(ge=1, le=15)
    jurisdiction: Jurisdiction
    target_week_start: date
    evidence_mode: Literal["retrospective", "as_of"]
    question: str = Field(min_length=1, max_length=2000)

    @model_validator(mode="after")
    def validate_target_week(self):
        if self.target_week_start.weekday() != 0:
            raise ValueError("target_week_start must be a Monday")
        return self


def _require_published_evidence_reader() -> PublishedEvidenceReader:
    if published_evidence_reader is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "The pinned Phase 2G evidence publication is unavailable. "
                "Check the API logs."
            ),
        )
    return published_evidence_reader


def _reject_unexpected_query_parameters(
    request: Request,
    allowed: set[str],
) -> None:
    unexpected = sorted(set(request.query_params.keys()) - allowed)
    duplicates = sorted(
        key
        for key in allowed
        if len(request.query_params.getlist(key)) > 1
    )
    if unexpected or duplicates:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Evidence query parameters must match the request schema.",
                "unexpected": unexpected,
                "duplicates": duplicates,
            },
        )

# ============================================================
# WEBSOCKET CONNECTION MANAGER
# ============================================================

class ConnectionManager:

    def __init__(self):
        self.active_connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(
            "WebSocket connected. Active clients: %s",
            len(self.active_connections)
        )

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

        logger.info(
            "WebSocket disconnected. Active clients: %s",
            len(self.active_connections)
        )

    async def broadcast(self, message: dict):
        disconnected = []

        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        for connection in disconnected:
            self.disconnect(connection)


# Global WebSocket manager
manager = ConnectionManager()

# ============================================================
# REPLAY PROCESSING
# ============================================================

async def process_replay_batch():

    global accumulated_events
    global current_simulated_time

    processed_events = []

    for _ in range(simulation_speed):

        if not replay.has_next():
            break

        event = replay.next_event()

        if event is None:
            break

        # Replay events are already sorted and exclude evaluation labels.
        accumulated_events = replay.events.iloc[:replay.current_index]

        current_simulated_time = event["event_time"]

        processed_events.append(event)

        # Run detector evaluation on the current replay time
        generated_alerts = detector_system.evaluate(
            accumulated_events,
            current_simulated_time
        )

        # Broadcast newly generated alerts
        for alert in generated_alerts:

            await manager.broadcast({
                "type": "alert",
                "alert": make_json_safe(alert.to_dict())
            })

    # Send event batch to dashboard
    if processed_events:

        await manager.broadcast(make_json_safe({
            "type": "events",
            "events": processed_events,
            "progress": replay.get_progress(),
            "current_time": (
                str(current_simulated_time)
                if current_simulated_time is not None
                else None
            )
        }))

    return len(processed_events)

# ============================================================
# CONTINUOUS REPLAY LOOP
# ============================================================

replay_task = None


async def replay_loop():

    global simulation_running

    logger.info("Replay loop started.")

    while simulation_running:

        if not replay.has_next():

            simulation_running = False

            await manager.broadcast({
                "type": "replay_status",
                "status": "completed"
            })

            logger.info("Replay completed.")
            break

        try:
            processed = await process_replay_batch()
        except Exception:
            simulation_running = False
            logger.exception("Replay processing failed.")
            await manager.broadcast({
                "type": "replay_status",
                "status": "error",
                "message": "Replay processing failed. Check the API logs."
            })
            break

        if processed == 0:
            simulation_running = False
            break

        # Small delay to control replay pacing
        await asyncio.sleep(0.1)

    logger.info("Replay loop stopped.")


async def start_replay():

    global simulation_running
    global replay_task

    if simulation_running:
        return

    if not replay.has_next():

        await manager.broadcast({
            "type": "replay_status",
            "status": "completed"
        })

        return

    simulation_running = True

    replay_task = asyncio.create_task(replay_loop())

    await manager.broadcast({
        "type": "replay_status",
        "status": "running"
    })


async def pause_replay():

    global simulation_running

    simulation_running = False

    await manager.broadcast({
        "type": "replay_status",
        "status": "paused"
    })

# ============================================================
# API ENDPOINTS
# ============================================================

@app.get("/api/status")
async def get_status():

    progress = replay.get_progress()

    return {
        "status": (
            "running" if simulation_running
            else "completed" if not replay.has_next()
            else "paused"
        ),
        "progress": progress,
        "current_time": (
            str(current_simulated_time)
            if current_simulated_time is not None
            else None
        ),
        "events_processed": len(accumulated_events),
        "total_events": len(replay.events),
        "speed": simulation_speed,
    }


@app.post("/api/start")
async def api_start():

    await start_replay()

    return {
        "success": True,
        "status": (
            "running" if simulation_running
            else "completed" if not replay.has_next()
            else "paused"
        )
    }


@app.post("/api/pause")
async def api_pause():

    await pause_replay()

    return {
        "success": True,
        "status": "paused"
    }


@app.post("/api/reset")
async def api_reset():

    global replay
    global detector_system
    global accumulated_events
    global simulation_running
    global simulation_speed
    global current_simulated_time
    global replay_task

    simulation_running = False

    if replay_task and not replay_task.done():
        replay_task.cancel()
        try:
            await replay_task
        except asyncio.CancelledError:
            pass

    replay_task = None

    # Reset the existing detector and clear its alert history.
    detector_system.alert_manager.reset()

    # Reinitialize the replay engine.
    replay = ChronologicalReplay(
        str(DATASET_PATH)
    )

    # Reinitialize detector system with the same database.
    detector_system = DetectorIntegration(
        db_path=str(BASE_DIR / "api_replay.db")
    )

    accumulated_events = pd.DataFrame()

    simulation_speed = 10
    current_simulated_time = None

    await manager.broadcast({
        "type": "replay_status",
        "status": "reset"
    })

    return {
        "success": True,
        "status": "reset",
        "total_events": len(replay.events)
    }


@app.post("/api/speed")
async def api_speed(request: SpeedRequest):

    global simulation_speed

    allowed_speeds = [1, 5, 10, 25, 50, 100]

    if request.speed not in allowed_speeds:

        return {
            "success": False,
            "error": "Invalid speed.",
            "allowed_speeds": allowed_speeds
        }

    simulation_speed = request.speed

    return {
        "success": True,
        "speed": simulation_speed
    }


@app.get("/api/alerts")
async def get_alerts():

    alerts = detector_system.get_all_alerts()

    return {
        "alerts": [
            make_json_safe(alert.to_dict())
            for alert in alerts
        ],
        "summary": detector_system.get_summary(),
    }


@app.get("/api/analytics")
async def get_analytics():
    events = accumulated_events

    if events.empty:
        return {
            "daily": [],
            "hourly": [],
            "substances": [],
            "regions": [],
            "acuity": [],
            "top_combinations": [],
            "processed": 0,
            "fatal": 0,
        }

    event_times = pd.to_datetime(
        events["event_time"],
        errors="coerce"
    )
    valid_events = events.loc[event_times.notna()].copy()
    valid_events["event_time"] = event_times[event_times.notna()]

    daily_counts = (
        valid_events.set_index("event_time")
        .resample("D")
        .size()
    )
    hourly_counts = (
        valid_events.groupby(valid_events["event_time"].dt.hour)
        .size()
        .reindex(range(24), fill_value=0)
    )

    def value_counts(column, limit=None):
        if column not in valid_events:
            return []

        counts = (
            valid_events[column]
            .dropna()
            .astype(str)
            .str.strip()
        )
        counts = counts[counts.ne("") & counts.str.lower().ne("nan")]
        counts = counts.value_counts()
        if limit is not None:
            counts = counts.head(limit)
        return [[str(label), int(count)] for label, count in counts.items()]

    if "substance_flags" in valid_events:
        substances = (
            valid_events["substance_flags"]
            .dropna()
            .astype(str)
            .str.split(";")
            .explode()
            .str.strip()
        )
        substances = substances[
            substances.ne("") & substances.str.lower().ne("nan")
        ]
        substance_counts = substances.value_counts()
        substance_data = [
            [str(label), int(count)]
            for label, count in substance_counts.items()
        ]
    else:
        substance_data = []

    fatal_count = 0
    if "is_fatal" in valid_events:
        fatal_count = int(
            pd.to_numeric(
                valid_events["is_fatal"],
                errors="coerce"
            ).fillna(0).astype(bool).sum()
        )

    return {
        "daily": [
            [timestamp.strftime("%Y-%m-%d"), int(count)]
            for timestamp, count in daily_counts.items()
        ],
        "hourly": [
            [f"{hour:02d}:00", int(hourly_counts.loc[hour])]
            for hour in range(24)
        ],
        "substances": substance_data,
        "regions": value_counts("source_region"),
        "acuity": value_counts("acuity"),
        "top_combinations": value_counts("substance_flags", limit=10),
        "processed": len(events),
        "fatal": fatal_count,
    }


@app.get("/api/evidence/options")
async def api_evidence_options(
    request: Request,
    dataset_id: Literal["frozen_stage4_v1"] = Query(...),
    copy_id: int = Query(..., ge=1, le=15),
    jurisdiction: Jurisdiction = Query(...),
):
    _reject_unexpected_query_parameters(
        request,
        {"dataset_id", "copy_id", "jurisdiction"},
    )
    reader = _require_published_evidence_reader()
    try:
        target_weeks = reader.list_target_weeks(copy_id, jurisdiction)
    except EvidenceNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {
        "dataset_id": dataset_id,
        "copy_id": copy_id,
        "jurisdiction": jurisdiction,
        "target_week_starts": [week.isoformat() for week in target_weeks],
        "phase2g_run_id": reader.run_id,
    }


@app.get("/api/evidence/weekly")
async def api_weekly_evidence(
    request: Request,
    dataset_id: Literal["frozen_stage4_v1"] = Query(...),
    copy_id: int = Query(..., ge=1, le=15),
    jurisdiction: Jurisdiction = Query(...),
    target_week_start: date = Query(...),
    evidence_mode: Literal["retrospective", "as_of"] = Query("retrospective"),
):
    _reject_unexpected_query_parameters(
        request,
        {
            "dataset_id",
            "copy_id",
            "jurisdiction",
            "target_week_start",
            "evidence_mode",
        },
    )
    reader = _require_published_evidence_reader()
    try:
        query = WeeklyEvidenceRequest.model_validate({
            "dataset_id": dataset_id,
            "copy_id": copy_id,
            "jurisdiction": jurisdiction,
            "target_week_start": target_week_start,
            "evidence_mode": evidence_mode,
        })
        return get_weekly_evidence(query, reader)
    except EvidencePublicationError as error:
        logger.exception("A pinned Phase 2G record failed strict validation.")
        raise HTTPException(
            status_code=503,
            detail="The pinned Phase 2G record failed validation.",
        ) from error
    except EvidenceNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.get("/api/evidence/forecasts")
async def api_compare_forecasts(
    request: Request,
    dataset_id: Literal["frozen_stage4_v1"] = Query(...),
    copy_id: int = Query(..., ge=1, le=15),
    jurisdiction: Jurisdiction = Query(...),
    target_week_start: date = Query(...),
    evidence_mode: Literal["retrospective", "as_of"] = Query("retrospective"),
):
    _reject_unexpected_query_parameters(
        request,
        {
            "dataset_id",
            "copy_id",
            "jurisdiction",
            "target_week_start",
            "evidence_mode",
        },
    )
    if evidence_mode != "retrospective":
        raise HTTPException(
            status_code=409,
            detail=(
                "Forecast components for the selected target are masked in as-of mode."
            ),
        )
    reader = _require_published_evidence_reader()
    try:
        query = EvidenceIdentityRequest.model_validate({
            "dataset_id": dataset_id,
            "copy_id": copy_id,
            "jurisdiction": jurisdiction,
            "target_week_start": target_week_start,
        })
        return compare_forecast_components(query, reader)
    except EvidencePublicationError as error:
        logger.exception("A pinned Phase 2G record failed strict validation.")
        raise HTTPException(
            status_code=503,
            detail="The pinned Phase 2G record failed validation.",
        ) from error
    except EvidenceNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.get("/api/evidence/anomalies")
async def api_compare_anomalies(
    request: Request,
    dataset_id: Literal["frozen_stage4_v1"] = Query(...),
    copy_id: int = Query(..., ge=1, le=15),
    jurisdiction: Jurisdiction = Query(...),
    target_week_start: date = Query(...),
    evidence_mode: Literal["retrospective", "as_of"] = Query("retrospective"),
):
    _reject_unexpected_query_parameters(
        request,
        {
            "dataset_id",
            "copy_id",
            "jurisdiction",
            "target_week_start",
            "evidence_mode",
        },
    )
    if evidence_mode != "retrospective":
        raise HTTPException(
            status_code=409,
            detail=(
                "Anomaly components for the selected target are masked in as-of mode."
            ),
        )
    reader = _require_published_evidence_reader()
    try:
        query = EvidenceIdentityRequest.model_validate({
            "dataset_id": dataset_id,
            "copy_id": copy_id,
            "jurisdiction": jurisdiction,
            "target_week_start": target_week_start,
        })
        return compare_anomaly_methods(query, reader)
    except EvidencePublicationError as error:
        logger.exception("A pinned Phase 2G record failed strict validation.")
        raise HTTPException(
            status_code=503,
            detail="The pinned Phase 2G record failed validation.",
        ) from error
    except EvidenceNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.get("/api/evidence/prior")
async def api_prior_evidence_context(
    request: Request,
    dataset_id: Literal["frozen_stage4_v1"] = Query(...),
    copy_id: int = Query(..., ge=1, le=15),
    jurisdiction: Jurisdiction = Query(...),
    before_week_start: date = Query(...),
    lookback_weeks: int = Query(13, ge=1, le=52),
):
    _reject_unexpected_query_parameters(
        request,
        {
            "dataset_id",
            "copy_id",
            "jurisdiction",
            "before_week_start",
            "lookback_weeks",
        },
    )
    reader = _require_published_evidence_reader()
    try:
        query = PriorEvidenceRequest.model_validate({
            "dataset_id": dataset_id,
            "copy_id": copy_id,
            "jurisdiction": jurisdiction,
            "before_week_start": before_week_start,
            "lookback_weeks": lookback_weeks,
        })
        return get_prior_evidence_context(query, reader)
    except EvidencePublicationError as error:
        logger.exception("A pinned Phase 2G record failed strict validation.")
        raise HTTPException(
            status_code=503,
            detail="The pinned Phase 2G record failed validation.",
        ) from error
    except EvidenceNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.get("/api/evidence/assessment")
async def api_ensemble_assessment(
    request: Request,
    dataset_id: Literal["frozen_stage4_v1"] = Query(...),
    copy_id: int = Query(..., ge=1, le=15),
    jurisdiction: Jurisdiction = Query(...),
    target_week_start: date = Query(...),
    evidence_mode: Literal["retrospective", "as_of"] = Query("retrospective"),
):
    _reject_unexpected_query_parameters(
        request,
        {
            "dataset_id",
            "copy_id",
            "jurisdiction",
            "target_week_start",
            "evidence_mode",
        },
    )
    reader = _require_published_evidence_reader()
    try:
        query = AssessmentRequest.model_validate({
            "dataset_id": dataset_id,
            "copy_id": copy_id,
            "jurisdiction": jurisdiction,
            "target_week_start": target_week_start,
            "evidence_mode": evidence_mode,
        })
        return get_ensemble_assessment(query, reader)
    except EvidencePublicationError as error:
        logger.exception("A pinned Phase 2G record failed strict validation.")
        raise HTTPException(
            status_code=503,
            detail="The pinned Phase 2G record failed validation.",
        ) from error
    except EvidenceNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except (ValidationError, ValueError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.post("/api/evidence/investigate")
async def api_investigate_evidence(request: EvidenceInvestigationRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="A non-empty question is required.")
    reader = _require_published_evidence_reader()
    try:
        context = EvidenceToolContext.model_validate({
            "dataset_id": request.dataset_id,
            "copy_id": request.copy_id,
            "jurisdiction": request.jurisdiction,
            "target_week_start": request.target_week_start,
            "evidence_mode": request.evidence_mode,
        })
        result = await asyncio.to_thread(
            investigate_evidence,
            context,
            question,
            reader,
        )
    except EvidencePublicationError as error:
        logger.exception("Evidence investigator could not validate the publication.")
        raise HTTPException(
            status_code=503,
            detail="The pinned Phase 2G evidence publication failed validation.",
        ) from error
    except requests.RequestException as error:
        logger.warning("Ollama evidence investigator request failed: %s", error)
        raise HTTPException(
            status_code=503,
            detail="The local evidence investigator could not reach Ollama.",
        ) from error
    except ValueError as error:
        logger.exception("Evidence investigator response or tool handling failed.")
        raise HTTPException(
            status_code=502,
            detail="The local evidence investigator returned an invalid response.",
        ) from error
    return make_json_safe(result)


@app.post("/api/investigate")
async def api_investigate(request: ChatRequest):
    question = request.question.strip()
    if not question:
        return {
            "answer": "Enter a question to investigate.",
            "tool_used": False,
            "tool_results": [],
        }

    alert = (
        detector_system.alert_manager.get_alert(request.alert_id)
        if request.alert_id
        else None
    )
    if alert is None:
        return {
            "answer": "Select an available alert before starting an investigation.",
            "tool_used": False,
            "tool_results": [],
        }

    try:
        result = await asyncio.to_thread(
            investigate_alert,
            alert,
            question
        )
    except requests.RequestException as error:
        logger.warning("Ollama investigator request failed: %s", error)
        return {
            "answer": (
                "The local AI investigator could not reach Ollama. "
                "Confirm Ollama is running and that the configured model "
                "`qwen3:4b` is available. No AI analysis was produced."
            ),
            "tool_used": False,
            "tool_results": [],
            "error": str(error),
        }
    except OSError as error:
        logger.exception("Investigator could not access its runtime dataset.")
        return {
            "answer": (
                "The investigator could not access the synthetic dataset. "
                "Check that the project dataset is present. No AI analysis "
                "was produced."
            ),
            "tool_used": False,
            "tool_results": [],
            "error": str(error),
        }
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        logger.exception("Investigator response or tool handling failed.")
        return {
            "answer": (
                "The local AI investigator returned an invalid response. "
                "Check the Ollama model and try again. No AI analysis "
                "was produced."
            ),
            "tool_used": False,
            "tool_results": [],
            "error": str(error),
        }

    return make_json_safe(result)

# ============================================================
# WEBSOCKET ENDPOINT
# ============================================================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await manager.connect(websocket)

    # Send current state immediately upon connection
    await websocket.send_json({
        "type": "initial_state",
        "status": (
            "running" if simulation_running
            else "completed" if not replay.has_next()
            else "paused"
        ),
        "progress": replay.get_progress(),
        "events_processed": len(accumulated_events),
        "total_events": len(replay.events),
        "speed": simulation_speed,
        "current_time": (
            str(current_simulated_time)
            if current_simulated_time is not None
            else None
        ),
    })

    try:

        while True:

            # Keep the connection alive
            await websocket.receive_text()

    except WebSocketDisconnect:

        manager.disconnect(websocket)


# ============================================================
# FRONTEND ROUTE
# ============================================================

@app.get("/")
async def serve_dashboard():

    index_file = FRONTEND_DIR / "index.html"

    if not index_file.exists():

        return {
            "error": "Dashboard frontend not found."
        }

    return FileResponse(index_file)
