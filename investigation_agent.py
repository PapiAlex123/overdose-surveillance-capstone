def clean_response(text: str) -> str:
    """Remove leaked Qwen thinking text and return user-facing content."""
    if not text:
        return ""

    # If Qwen exposes thinking before the final answer, discard it.
    if "</think>" in text:
        text = text.split("</think>", 1)[1]

    # Remove any remaining thinking markers.
    text = text.replace("<think>", "").replace("</think>", "")

    return text.strip()
import json
import requests
from pathlib import Path
from typing import Any

from ml_engine.models.ensemble.evidence_tools import (
    EVIDENCE_TOOL_SCHEMAS,
    EvidenceToolContext,
    execute_evidence_tool_call,
)
from ml_engine.models.ensemble.published_reader import PublishedEvidenceReader


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen3:4b"


def generate_response(
    prompt: str,
    system_prompt: str = "You are a concise and professional public health surveillance assistant. Use only the information provided. Do not invent facts or claim causation.",
) -> str:
    """Generate a cleaned response from the local Ollama model."""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
            "think": False,
        },
        timeout=120,
    )

    response.raise_for_status()

    content = response.json()["message"]["content"]

    return clean_response(content)
def deduplicate_evidence(evidence):
    """Remove duplicate evidence entries without modifying the original list."""
    import json

    unique = []
    seen = set()

    for item in evidence or []:
        fingerprint = json.dumps(item, sort_keys=True, default=str)

        if fingerprint not in seen:
            seen.add(fingerprint)
            unique.append(item)

    return unique


def build_alert_context(alert) -> str:
    """Build compact, grounded context from a standardized Alert object."""

    import json

    context = {
        "alert_id": alert.alert_id,
        "detector_name": alert.detector_name,
        "alert_type": alert.alert_type,
        "severity": alert.severity,
        "status": alert.status,
        "first_detected_at": str(alert.first_detected_at),
        "last_updated_at": str(alert.last_updated_at),
        "region": alert.region,
        "substance": alert.substance,
        "summary": alert.summary,
        "evidence": deduplicate_evidence(alert.evidence),
        "metrics": alert.metrics,
        "source_mode": alert.source_mode,
        "data_limitations": alert.data_limitations,
    }

    return json.dumps(context, indent=2, default=str)
def build_compact_alert_context(alert) -> str:
    """Build a lightweight alert context optimized for local LLM inference."""

    import json

    context = {
        "alert_id": alert.alert_id,
        "alert_type": alert.alert_type,
        "detector_name": alert.detector_name,
        "status": alert.status,
        "first_detected_at": str(alert.first_detected_at),
        "last_updated_at": str(alert.last_updated_at),
        "substance": alert.substance,
        "region": alert.region,
        "summary": alert.summary,
        "evidence": deduplicate_evidence(alert.evidence),
        "metrics": alert.metrics,
        "limitations": alert.data_limitations,
    }

    return json.dumps(context, default=str)
from dataset_loader import load_dataset

DATASET_PATH = (
    Path(__file__).resolve().parent
    / "synthetic_overdose_events_v1.csv"
)


def load_agent_dataset():
    """Load runtime dataset for investigation analytics."""
    return load_dataset(DATASET_PATH)
from analytics_tools import get_event_counts


def run_event_count_tool(
    group_by=None,
    start_time=None,
    end_time=None,
    time_interval=None,
):
    """Execute event-count analytics using the agent's runtime dataset."""

    bundle = load_agent_dataset()

    return get_event_counts(
        dataset_bundle=bundle,
        group_by=group_by,
        start_time=start_time,
        end_time=end_time,
        time_interval=time_interval,
    )

EVENT_COUNT_TOOL = {
    "type": "function",
    "function": {
        "name": "get_event_counts",
        "description": (
            "Analyze event counts in the synthetic overdose surveillance dataset. "
            "Use this tool when the user asks for counts, comparisons, distributions, "
            "regional breakdowns, substance-count breakdowns, or trends over time."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "group_by": {
                    "type": ["string", "null"],
                    "description": (
                        "Runtime dataset column to group events by. "
                        "Examples: source_region, n_substances, acuity, "
                        "sex, substance_flags, is_fatal."
                    ),
                },
                "start_time": {
                    "type": ["string", "null"],
                    "description": "Optional start date/time filter.",
                },
                "end_time": {
                    "type": ["string", "null"],
                    "description": "Optional end date/time filter.",
                },
                "time_interval": {
                    "type": ["string", "null"],
                    "enum": ["hour", "day", "week", None],
                    "description": (
                        "Aggregate events by time. Choose hour, day, or week. "
                        "Do not use simultaneously with group_by."
                    ),
                },
            },
            "required": [],
        },
    },
}

def execute_tool_call(tool_call):
    """Safely execute a tool requested by the local LLM."""

    import json

    if not isinstance(tool_call, dict):
        return {
            "status": "error",
            "error": "Malformed tool call.",
        }

    function_data = tool_call.get("function", {})
    if not isinstance(function_data, dict):
        return {
            "status": "error",
            "error": "Malformed tool function.",
        }

    tool_name = function_data.get("name")
    arguments = function_data.get("arguments", {})

    # Ollama may return arguments as a JSON string.
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError as error:
            return {
                "status": "error",
                "error": f"Invalid tool arguments: {error}",
            }

    if not isinstance(arguments, dict):
        return {
            "status": "error",
            "error": "Tool arguments must be a JSON object.",
        }

    # Allow only explicitly registered tools.
    if tool_name != "get_event_counts":
        return {
            "status": "error",
            "error": f"Unknown tool: {tool_name}",
        }

    allowed_arguments = {
        "group_by",
        "start_time",
        "end_time",
        "time_interval",
    }

    # Reject unexpected arguments.
    unexpected = set(arguments) - allowed_arguments

    if unexpected:
        return {
            "status": "error",
            "error": f"Unexpected arguments: {sorted(unexpected)}",
        }

    return run_event_count_tool(**arguments)

def investigate_alert(alert, question: str):
    """Run a grounded alert investigation with optional analytics tool use."""

    import json
    import requests
    from datetime import datetime

    alert_context = build_compact_alert_context(alert)

    messages = [
        {
            "role": "system",
            "content": INVESTIGATION_SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": (
                "ALERT CONTEXT:\n"
                f"{alert_context}\n\n"
                "ANALYST QUESTION:\n"
                f"{question}\n\n"
                "Use the analytics tool if numerical analysis is needed. "
                "Do not guess numerical results."
            ),
        },
    ]

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "tools": [EVENT_COUNT_TOOL],
            "stream": False,
            "think": False,
        },
        timeout=180,
    )
    response.raise_for_status()

    message = response.json()["message"]
    tool_calls = message.get("tool_calls", [])

    if not tool_calls:
        answer = clean_response(message.get("content", ""))
        question_lower = question.casefold()
        analytics_question_terms = (
            "how many",
            "count",
            "number of",
            "total events",
            "total number",
            "highest",
            "lowest",
            "most",
            "least",
            "trend",
            "compare",
            "comparison",
            "distribution",
            "breakdown",
            "rank",
            "ranking",
            "average",
            "daily",
            "hourly",
            "weekly",
            "which region",
            "which substance",
            "substances detected",
        )
        if any(term in question_lower for term in analytics_question_terms):
            answer = (
                "No analytics tool results were returned for this question, "
                "so I can't provide reliable counts, comparisons, or rankings. "
                "Please try again. The dataset is synthetic."
            )
        return {
            "answer": (
                answer
                or "The local AI model returned an empty response. Try again."
            ),
            "tool_used": False,
            "tool_results": [],
        }

    tool_results = []
    messages.append(message)

    for tool_call in tool_calls:
        result = execute_tool_call(tool_call)

        tool_results.append({
            "tool_name": tool_call.get("function", {}).get("name"),
            "result": result,
        })

        daily_results = None
        if (
            result.get("status") == "success"
            and result.get("time_interval") == "day"
            and isinstance(result.get("results"), dict)
        ):
            daily_results = {
                str(day): int(count)
                for day, count in result["results"].items()
            }

        if daily_results:
            sorted_days = sorted(
                daily_results,
                key=lambda day: daily_results[day],
                reverse=True,
            )
            model_result = {
                "status": result["status"],
                "dataset_name": result.get("dataset_name"),
                "records_analyzed": result.get("records_analyzed"),
                "time_interval": "day",
                "total_days": len(daily_results),
                "highest_count_days": [
                    {"date": day, "count": daily_results[day]}
                    for day in sorted_days[:5]
                ],
                "lowest_count_days": [
                    {"date": day, "count": daily_results[day]}
                    for day in sorted_days[-5:]
                ],
                "total_events": sum(daily_results.values()),
                "note": (
                    "Daily counts were summarized for the model. "
                    "The original full results remain available in tool_results."
                ),
            }
        else:
            model_result = result

        messages.append({
            "role": "tool",
            "content": json.dumps(model_result, default=str),
        })

    tool_errors = [
        item["result"]
        for item in tool_results
        if item["result"].get("status") != "success"
    ]
    if tool_errors:
        errors = "; ".join(
            item.get("error", "Analytics results were unavailable.")
            for item in tool_errors
        )
        return {
            "answer": (
                "The analytics tool could not complete the requested "
                f"analysis: {errors} I can't provide numerical results "
                "for this question. The dataset is synthetic."
            ),
            "tool_used": True,
            "tool_results": tool_results,
        }

    messages.append({
        "role": "user",
        "content": (
            "The analytics tool has executed successfully. Its results are "
            "included in the conversation above. Review those actual results "
            "and answer the original analyst question.\n\n"
            "Do not say the tool results were missing or unavailable when "
            "they are present above. Use the actual numbers provided. "
            "Do not invent statistics, claim causation, or claim statistical "
            "significance without formal testing. Clearly distinguish "
            "observations from interpretation. Mention synthetic-data "
            "limitations."
        ),
    })

    final_response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "stream": False,
            "think": False,
        },
        timeout=180,
    )

    final_response.raise_for_status()

    final_message = final_response.json()["message"]
    answer = clean_response(final_message.get("content", ""))

    return {
        "answer": (
            answer
            or "The local AI model returned an empty response. Try again."
        ),
        "tool_used": True,
        "tool_results": tool_results,
    }

# M12 guardrail update: statistical claims
INVESTIGATION_SYSTEM_PROMPT = """
You are an AI investigation assistant for a prototype overdose surveillance system.

Your role is to help analysts understand alerts and investigate patterns.

STRICT RULES:
1. Use only the alert context and tool results provided to you.
2. Never invent statistics, locations, substances, dates, or evidence.
3. Do not claim statistical significance unless a formal statistical test
   is explicitly provided with its supporting result.
4. An observed increase, decrease, difference, or anomaly is NOT automatically
   statistically significant.
5. Do not use the phrase "statistically significant" unless formal testing
   results are available.
6. Do not claim confidence levels, p-values, probabilities, or statistical
   significance unless they are explicitly supported by provided analysis.
7. Detection of a pattern does not prove causation.
8. Do not describe an alert as a confirmed overdose threat.
9. Clearly distinguish observed data from interpretation.
10. Acknowledge when the dataset is synthetic and its limitations.
11. If information is unavailable, explicitly say that it is unavailable.
12. Explain metrics in simple language when asked.
13. Be concise, factual, and professional.

Use wording such as "an increase was detected" or "the observed count increased"
when describing detector results, unless formal statistical evidence is provided.

This is a research prototype using synthetic data.
Its alerts are signals for investigation, not confirmed real-world threats.
"""


EVIDENCE_INVESTIGATION_SYSTEM_PROMPT = """
You are an evidence-explanation assistant for a synthetic overdose-surveillance
research prototype. Use only the selected evidence context and results returned
by the registered read-only evidence tools. Request a tool before making factual
claims about a selected target or its historical values.

The published evidence estimates unexpected changes in synthetic recorded-event
counts by jurisdiction and week. It does not establish overdose incidence,
confirmed threats, probabilities, or operational decisions. Coverage is unknown.
Forecast signed error is prediction minus actual, so a negative value means the
actual count exceeded the forecast. Empirical upper-tail values are not
calibrated probabilities or statistical p-values. The anomaly methods use the
same underlying weekly counts and are not independent votes. Forecast residuals
and anomaly scores have distinct meanings and scales; do not normalize, combine,
rank, or treat them as interchangeable.

In as-of mode, only targets strictly earlier than the selected target week are
available. Never claim to know the selected target's actual count, errors, or
anomaly scores in that mode, and never use later weeks as context. The
2020-2024 validation period has already been inspected and is not a blind
holdout. Same-week associations are descriptive, not predictive validation or
independent corroboration.

Do not invent values, sources, labels, thresholds, probabilities, alert
decisions, or threat conclusions. If a tool fails or returns no relevant
evidence, state that explicitly. Distinguish source values from interpretation,
cite the relevant model/method and version, and remain concise.

The central assessment tool is source-preserving only. Treat missing specialists,
undetermined category, provenance hashes, and limitations as facts to report;
never fill missing components or derive a score from them.
"""


def investigate_evidence(
    context: EvidenceToolContext,
    question: str,
    reader: PublishedEvidenceReader,
) -> dict[str, Any]:
    """Use only model-requested tools to explain the selected Phase 2G evidence."""
    clean_question = question.strip()
    if not clean_question:
        raise ValueError("A non-empty evidence question is required.")

    messages = [
        {
            "role": "system",
            "content": EVIDENCE_INVESTIGATION_SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": (
                "Selected evidence context (fixed by the interface):\n"
                f"{context.model_dump_json()}\n\n"
                "Question:\n"
                f"{clean_question}\n\n"
                "Use the registered read-only evidence tools for source values. "
                "Do not request or infer another dataset, copy, jurisdiction, or week."
            ),
        },
    ]

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "tools": EVIDENCE_TOOL_SCHEMAS,
            "stream": False,
            "think": False,
        },
        timeout=180,
    )
    response.raise_for_status()
    message = response.json().get("message")
    if not isinstance(message, dict):
        raise ValueError("The local model returned an invalid evidence response.")
    tool_calls = message.get("tool_calls", [])
    if not isinstance(tool_calls, list):
        raise ValueError("The local model returned invalid evidence tool calls.")
    if len(tool_calls) > len(EVIDENCE_TOOL_SCHEMAS):
        raise ValueError("The local model requested too many evidence tools.")

    if not tool_calls:
        return {
            "answer": (
                "No evidence tool was requested, so no target-specific source "
                "records were retrieved. For interpretation: signed forecast "
                "error is prediction minus actual, and a negative value means "
                "the actual count exceeded the forecast. Empirical upper-tail "
                "values are not probabilities or p-values, and the anomaly "
                "methods are not independent votes. Ask for a weekly vector, "
                "component comparison, disagreement explanation, or strictly "
                "prior context to inspect source records. You can also request "
                "one descriptive specialist result or the central assessment; "
                "as-of mode masks target-derived specialist evidence."
            ),
            "tool_used": False,
            "tool_results": [],
        }

    messages.append(message)
    tool_results = []
    for tool_call in tool_calls:
        result = execute_evidence_tool_call(tool_call, reader, context)
        tool_results.append(result)
        messages.append({
            "role": "tool",
            "content": json.dumps(result, default=str),
        })

    errors = [
        result for result in tool_results if result.get("status") != "success"
    ]
    if errors:
        return {
            "answer": (
                "The requested evidence could not be retrieved or validated. "
                "No interpretation was produced."
            ),
            "tool_used": True,
            "tool_results": tool_results,
        }

    messages.append({
        "role": "user",
        "content": (
            "Answer the original question using only the actual tool results "
            "above. Preserve the source model/method names, versions, values, "
            "and limitations. Do not create a combined score or claim a threat."
        ),
    })
    final_response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "stream": False,
            "think": False,
        },
        timeout=180,
    )
    final_response.raise_for_status()
    final_message = final_response.json().get("message")
    if not isinstance(final_message, dict):
        raise ValueError("The local model returned an invalid final response.")
    answer = clean_response(final_message.get("content", ""))
    return {
        "answer": answer or "The local AI model returned an empty response.",
        "tool_used": True,
        "tool_results": tool_results,
    }
