import streamlit as st
import sqlite3
import json
import pandas as pd
import time
from pathlib import Path
from types import SimpleNamespace

from replay_engine import ChronologicalReplay
from detector_integration import DetectorIntegration
from investigation_agent import investigate_alert

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Overdose Surveillance | AI Threat Detection",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

DB_PATH = Path("test_current_replay_integration.db")


# --------------------------------------------------
# LOAD ALERTS FROM SQLITE
# --------------------------------------------------

def load_alerts():

    if not DB_PATH.exists():
        st.error(f"Database not found: {DB_PATH}")
        return pd.DataFrame()

    try:
        conn = sqlite3.connect(DB_PATH)

        query = "SELECT alert_id, alert_data FROM alerts"

        rows = conn.execute(query).fetchall()

        conn.close()

        alerts = []

        for alert_id, alert_data in rows:

            alert = json.loads(alert_data)

            alerts.append(alert)

        if not alerts:
            return pd.DataFrame()

        return pd.DataFrame(alerts)

    except Exception as e:
        st.error(f"Error loading alerts: {e}")
        return pd.DataFrame()

# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("🚨 Real-Time Overdose Surveillance Dashboard")

st.caption(
    "Prototype dashboard using synthetic dataset replay. "
    "This is for research and demonstration purposes only."
)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

# INTERACTIVE REPLAY STATE
if "replay_initialized" not in st.session_state:
    st.session_state.replay = ChronologicalReplay(
        "synthetic_overdose_events_v1.csv"
    )
    st.session_state.detector_integration = DetectorIntegration(
        db_path="dashboard_replay.db"
    )
    st.session_state.accumulated_events = pd.DataFrame()
    st.session_state.simulation_running = False
    st.session_state.simulation_speed = 1
    st.session_state.replay_initialized = True

# REPLAY CONTROLS
st.divider()
st.subheader("⏯️ Synthetic Live Feed")

control_col1, control_col2, control_col3, control_col4 = st.columns(4)

with control_col1:
    if st.button("▶️ Start", use_container_width=True):
        st.session_state.simulation_running = True

with control_col2:
    if st.button("⏸️ Pause", use_container_width=True):
        st.session_state.simulation_running = False

with control_col3:
    if st.button("🔄 Reset", use_container_width=True):
        st.session_state.replay.reset()
        st.session_state.accumulated_events = pd.DataFrame()

        replay_db_path = Path("dashboard_replay.db")
        if replay_db_path.exists():
            replay_db_path.unlink()

        st.session_state.detector_integration = DetectorIntegration(
            db_path="dashboard_replay.db"
        )

        st.session_state.simulation_running = False
        st.success("Simulation reset successfully.")

with control_col4:
    simulation_speed = st.selectbox(
        "Events per update",
        options=[1, 5, 10, 25, 50, 100],
        index=2,
    )
    st.session_state.simulation_speed = simulation_speed

# AUTOMATIC SYNTHETIC FEED
@st.fragment(run_every="1s")
def automatic_replay():
    if st.session_state.simulation_running:
        events_to_process = st.session_state.simulation_speed

        for _ in range(events_to_process):
            if not st.session_state.replay.has_next():
                st.session_state.simulation_running = False
                break

            event = st.session_state.replay.next_event()
            new_event_df = pd.DataFrame([event])
            st.session_state.accumulated_events = pd.concat(
                [
                    st.session_state.accumulated_events,
                    new_event_df
                ],
                ignore_index=True
            )
            current_time = pd.Timestamp(event["event_time"])
            st.session_state.detector_integration.evaluate(
                st.session_state.accumulated_events,
                current_time
            )

    progress = st.session_state.replay.get_progress()

    progress_col1, progress_col2, progress_col3 = st.columns(3)
    progress_col1.metric(
        "Events Processed",
        f"{progress['processed']:,} / {progress['total']:,}"
    )
    progress_col2.metric(
        "Replay Progress",
        f"{progress['percentage']:.2f}%"
    )
    progress_col3.metric(
        "Remaining Events",
        f"{progress['total'] - progress['processed']:,}"
    )

    st.progress(progress["percentage"] / 100)

    # ----------------------------------------------
    # SIMULATED TIME
    # ----------------------------------------------
    if not st.session_state.accumulated_events.empty:
        current_replay_time = (
            st.session_state.accumulated_events.iloc[-1]["event_time"]
        )
        st.metric(
            "🕒 Simulated Current Time",
            str(current_replay_time)
        )
    else:
        st.info("Simulation has not started yet.")

    # ----------------------------------------------
    # SIMULATION STATUS
    # ----------------------------------------------
    if st.session_state.simulation_running:
        st.success(
            f"🟢 Simulation running — "
            f"{st.session_state.simulation_speed} events per second"
        )
    else:
        st.info("⏸️ Simulation paused")

automatic_replay()

# INTERACTIVE REPLAY ALERTS
st.subheader("🚨 Alerts Generated During Replay")
replay_alerts = (
    st.session_state.detector_integration.get_all_alerts()
)

if replay_alerts:
    replay_alert_rows = []

    for alert in replay_alerts:
        replay_alert_rows.append({
            "Alert ID": alert.alert_id,
            "Detector": alert.detector_name,
            "Type": alert.alert_type,
            "Status": alert.status,
            "Substance": alert.substance,
            "First Detected": alert.first_detected_at,
            "Summary": alert.summary
        })

    replay_alerts_df = pd.DataFrame(replay_alert_rows)
    st.dataframe(
        replay_alerts_df,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No alerts have been generated during this replay session yet.")

alerts_df = load_alerts()

if alerts_df.empty:

    st.warning("No alerts found in the database.")

else:
    # --------------------------------------------------
    # ALERT SUMMARY METRICS
    # --------------------------------------------------
    total_alerts = len(alerts_df)
    status_counts = (
        alerts_df["status"]
        .astype(str)
        .str.lower()
        .value_counts()
    )
    new_alerts = status_counts.get("new", 0)
    ongoing_alerts = status_counts.get("ongoing", 0)
    resolved_alerts = status_counts.get("resolved", 0)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Alerts", total_alerts)
    col2.metric("🆕 New", new_alerts)
    col3.metric("🔄 Ongoing", ongoing_alerts)
    col4.metric("✅ Resolved", resolved_alerts)

    st.divider()

    st.subheader("📊 Alert Episodes by Detector")
    detector_counts = alerts_df["detector_name"].value_counts()
    st.bar_chart(detector_counts)

    st.subheader("📈 Alert Episodes Over Time")
    timeline_data = alerts_df.copy()
    timeline_data["first_detected_at"] = pd.to_datetime(
        timeline_data["first_detected_at"]
    )
    monthly_alerts = (
        timeline_data
        .set_index("first_detected_at")
        .resample("MS")
        .size()
    )
    st.line_chart(monthly_alerts)

    st.subheader("🧪 Alert Episodes by Substance")
    substance_data = alerts_df.copy()
    substance_data["substance"] = (
        substance_data["substance"]
        .fillna("Not specified")
        .replace("nan", "Not specified")
    )
    substance_counts = substance_data["substance"].value_counts()
    st.bar_chart(substance_counts)

    # --------------------------------------------------
    # ALERT TABLE
    # --------------------------------------------------
    st.subheader("Alert Episodes")
    filter_col1, filter_col2, filter_col3 = st.columns(3)

    with filter_col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All"] + sorted(alerts_df["status"].dropna().unique().tolist())
        )

    with filter_col2:
        detector_filter = st.selectbox(
            "Filter by Detector",
            ["All"] + sorted(alerts_df["detector_name"].dropna().unique().tolist())
        )

    with filter_col3:
        type_filter = st.selectbox(
            "Filter by Alert Type",
            ["All"] + sorted(alerts_df["alert_type"].dropna().unique().tolist())
        )
    filtered_alerts = alerts_df.copy()

    if status_filter != "All":
        filtered_alerts = filtered_alerts[
            filtered_alerts["status"] == status_filter
        ]

    if detector_filter != "All":
        filtered_alerts = filtered_alerts[
            filtered_alerts["detector_name"] == detector_filter
        ]

    if type_filter != "All":
        filtered_alerts = filtered_alerts[
            filtered_alerts["alert_type"] == type_filter
        ]

    display_columns = [
        "alert_id",
        "detector_name",
        "alert_type",
        "status",
        "first_detected_at",
        "last_updated_at",
        "substance",
        "summary"
    ]

    st.dataframe(
        filtered_alerts[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.divider()
    st.subheader("🔍 Alert Details")

    if not filtered_alerts.empty:
        selected_alert_id = st.selectbox(
            "Select an alert to inspect",
            filtered_alerts["alert_id"].tolist()
        )

    selected_alert = filtered_alerts[
        filtered_alerts["alert_id"] == selected_alert_id
    ].iloc[0]

    detail_col1, agent_col = st.columns([2, 1])
    detail_col2 = agent_col

    with detail_col1:
        st.write("**Detector:**", selected_alert["detector_name"])
        st.write("**Alert Type:**", selected_alert["alert_type"])
        st.write("**Status:**", selected_alert["status"])
        substance_value = selected_alert["substance"]
        if pd.isna(substance_value) or substance_value is None:
            substance_value = "Not specified"
        st.write("**Substance:**", substance_value)

    with detail_col2:
        st.write("**First Detected:**", selected_alert["first_detected_at"])
        st.write("**Last Updated:**", selected_alert["last_updated_at"])
        region_value = selected_alert["region"]
        if pd.isna(region_value) or region_value is None:
            region_value = "Not specified"
        st.write("**Region:**", region_value)

    st.write("**Summary:**")
    st.write(selected_alert["summary"])

    st.write("### 📊 Alert Metrics")

    metrics_data = selected_alert["metrics"]

    if isinstance(metrics_data, dict):
        numeric_metrics = {
            key: value
            for key, value in metrics_data.items()
            if isinstance(value, (int, float))
            and not isinstance(value, bool)
        }

        if numeric_metrics:
            metric_columns = st.columns(min(len(numeric_metrics), 4))

            for index, (key, value) in enumerate(numeric_metrics.items()):
                column = metric_columns[index % len(metric_columns)]
                metric_label = key.replace("_", " ").title()
                column.metric(
                    label=metric_label,
                    value=(
                        f"{value:.2f}"
                        if isinstance(value, float)
                        else value
                    )
                )

        with st.expander("View complete metrics data"):
            st.json(metrics_data)
    else:
        st.write(metrics_data)

    st.write("**Data Limitations:**")
    st.write(selected_alert["data_limitations"])

    with agent_col:
        st.subheader("🤖 AI Investigation Agent")
        st.caption(
            "Ask questions about this alert. "
            "The agent can use dataset analytics when needed."
        )

        alert_context = selected_alert.to_dict()

        alert_id = str(alert_context.get("alert_id", "unknown"))

        if "agent_chats" not in st.session_state:
            st.session_state.agent_chats = {}

        if alert_id not in st.session_state.agent_chats:
            st.session_state.agent_chats[alert_id] = []

        agent_messages = st.session_state.agent_chats[alert_id]

        for message in agent_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        user_question = st.chat_input(
            "Ask about this alert...",
            key="investigation_question"
        )

        if user_question:
            agent_messages.append({
                "role": "user",
                "content": user_question
            })

            with st.chat_message("user"):
                st.markdown(user_question)

            with st.chat_message("assistant"):
                with st.spinner("Investigating..."):
                    result = investigate_alert(
                        alert=SimpleNamespace(**alert_context),
                        question=user_question
                    )
                    answer = result["answer"]
                    st.markdown(answer)

            agent_messages.append({
                "role": "assistant",
                "content": answer
            })