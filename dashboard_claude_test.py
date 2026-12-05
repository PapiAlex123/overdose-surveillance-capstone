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
    initial_sidebar_state="collapsed"
)

# --------------------------------------------------
# UI THEME (CSS ONLY - NO LOGIC)
# --------------------------------------------------

AMBER = "#f59e0b"
ORANGE = "#f97316"
RED = "#ef4444"
GREEN = "#a3b83a"

st.markdown(
    """
<style>
:root {
    --bg: #141414;
    --panel: #1c1c1c;
    --panel-2: #232323;
    --border: #2e2e2e;
    --text: #e8e6e3;
    --muted: #9a9690;
    --amber: #f59e0b;
    --orange: #f97316;
    --red: #ef4444;
    --green: #a3b83a;
}

/* ---------- App background ---------- */
.stApp {
    background:
        radial-gradient(1200px 400px at 50% -100px, #2b2b2b 0%, transparent 70%),
        var(--bg);
    color: var(--text);
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; max-width: 1700px; }

/* ---------- Typography ---------- */
h1, h2, h3, h4 { color: var(--text) !important; letter-spacing: .02em; }
h1 { font-weight: 600; text-transform: uppercase; font-size: 2rem !important; }
h2, h3 { font-size: 1.15rem !important; font-weight: 600; }
[data-testid="stCaptionContainer"], .stCaption { color: var(--muted) !important; }
hr { border-color: var(--border) !important; }

/* ---------- Panels (bordered containers) ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, #202020 0%, #181818 100%);
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    box-shadow: 0 6px 24px rgba(0,0,0,.35);
}
.panel-title {
    font-size: 1.05rem; font-weight: 600; color: var(--text);
    margin: 0 0 .6rem 0; letter-spacing: .03em;
}

/* ---------- Metric cards ---------- */
[data-testid="stMetric"] {
    background: var(--panel-2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: .8rem 1rem;
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; }
[data-testid="stMetricValue"] { color: var(--amber) !important; font-weight: 600; }

/* ---------- Buttons ---------- */
.stButton > button {
    background: var(--panel-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 10px;
    transition: all .15s ease;
}
.stButton > button:hover {
    border-color: var(--amber);
    color: var(--amber);
    box-shadow: 0 0 12px rgba(245,158,11,.25);
}

/* ---------- Inputs ---------- */
div[data-baseweb="select"] > div {
    background: var(--panel-2) !important;
    border-color: var(--border) !important;
    border-radius: 10px !important;
}
[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
}

/* ---------- Progress bar ---------- */
[data-testid="stProgress"] > div > div > div > div {
    background: linear-gradient(90deg, var(--amber), var(--orange));
}

/* ---------- Alerts / status boxes ---------- */
[data-testid="stAlert"] {
    background: var(--panel-2);
    border: 1px solid var(--border);
    border-radius: 12px;
    color: var(--text);
}

/* ---------- Gauges ---------- */
.gauge-wrap { text-align: center; }
.gauge-label { color: var(--muted); font-size: .85rem; margin-top: -6px; }
.gauge-delta { font-size: .85rem; margin-top: 2px; }

/* ---------- Chat panel (right) ---------- */
div[data-testid="stColumn"]:has(.chat-marker) {
    position: sticky;
    top: 3.5rem;
    align-self: flex-start;
}
.chat-header {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: .4rem;
}
.chat-title { font-weight: 600; font-size: 1.05rem; }
.chat-chip {
    background: #2a2417; color: var(--amber);
    border: 1px solid #4a3a12; border-radius: 999px;
    padding: 2px 10px; font-size: .75rem;
}
[data-testid="stChatMessage"] {
    background: transparent;
    padding: .4rem 0;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: #262626;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: .6rem .9rem;
    margin-left: 18%;
}
[data-testid="stChatInput"] {
    background: var(--panel-2);
    border: 1px solid var(--border);
    border-radius: 14px;
}
[data-testid="stChatInput"]:focus-within {
    border-color: var(--amber);
    box-shadow: 0 0 12px rgba(245,158,11,.25);
}
</style>
""",
    unsafe_allow_html=True,
)


# --------------------------------------------------
# UI HELPERS
# --------------------------------------------------

def panel_title(text):
    st.markdown(f'<div class="panel-title">{text}</div>', unsafe_allow_html=True)


def gauge_html(value, label, fraction, color, delta_text=""):
    """Semicircle gauge rendered as inline SVG."""
    fraction = max(0.0, min(1.0, float(fraction)))
    arc_len = 157.08  # pi * r (r = 50)
    dash = fraction * arc_len
    delta_html = (
        f'<div class="gauge-delta" style="color:{color}">{delta_text}</div>'
        if delta_text else ""
    )
    return (
        '<div class="gauge-wrap">'
        '<svg viewBox="0 0 120 75" width="100%" style="max-width:190px">'
        '<path d="M10 62 A50 50 0 0 1 110 62" fill="none" stroke="#333" '
        'stroke-width="8" stroke-linecap="round"/>'
        f'<path d="M10 62 A50 50 0 0 1 110 62" fill="none" stroke="{color}" '
        f'stroke-width="8" stroke-linecap="round" '
        f'stroke-dasharray="{dash:.2f} {arc_len}"/>'
        f'<text x="60" y="52" text-anchor="middle" fill="#e8e6e3" '
        f'font-size="20" font-weight="600">{value}</text>'
        '</svg>'
        f'<div class="gauge-label">{label}</div>'
        f'{delta_html}'
        '</div>'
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
# REPLAY STATE
# --------------------------------------------------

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


# --------------------------------------------------
# PAGE LAYOUT: DASHBOARD (LEFT)  |  AI CHAT PANEL (RIGHT)
# --------------------------------------------------

main_col, chat_col = st.columns([3, 1.15], gap="medium")

selected_alert = None

# ==================================================
# LEFT: DASHBOARD
# ==================================================
with main_col:

    # ---------------- HEADER ----------------
    st.title("🚨 Real-Time Overdose Surveillance Dashboard")
    st.caption(
        "Prototype dashboard using synthetic dataset replay. "
        "This is for research and demonstration purposes only."
    )

    # ---------------- REPLAY CONTROLS ----------------
    with st.container(border=True):
        panel_title("⏯️ Synthetic Live Feed")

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

            # SIMULATED TIME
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

            # SIMULATION STATUS
            if st.session_state.simulation_running:
                st.success(
                    f"🟢 Simulation running — "
                    f"{st.session_state.simulation_speed} events per second"
                )
            else:
                st.info("⏸️ Simulation paused")

        automatic_replay()

    # ---------------- REPLAY ALERTS ----------------
    with st.container(border=True):
        panel_title("🚨 Alerts Generated During Replay")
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
        # ---------------- KEY METRICS (GAUGES) ----------------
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

        def share(n):
            return (n / total_alerts) if total_alerts else 0

        with st.container(border=True):
            panel_title("Key Metrics")
            col1, col2, col3, col4 = st.columns(4)
            col1.markdown(
                gauge_html(total_alerts, "Total Alerts", 1.0, AMBER),
                unsafe_allow_html=True,
            )
            col2.markdown(
                gauge_html(new_alerts, "🆕 New", share(new_alerts), RED,
                           f"{share(new_alerts):.0%} of total"),
                unsafe_allow_html=True,
            )
            col3.markdown(
                gauge_html(ongoing_alerts, "🔄 Ongoing", share(ongoing_alerts),
                           ORANGE, f"{share(ongoing_alerts):.0%} of total"),
                unsafe_allow_html=True,
            )
            col4.markdown(
                gauge_html(resolved_alerts, "✅ Resolved", share(resolved_alerts),
                           GREEN, f"{share(resolved_alerts):.0%} of total"),
                unsafe_allow_html=True,
            )

        # ---------------- CHARTS ----------------
        chart_left, chart_right = st.columns(2)

        with chart_left:
            with st.container(border=True):
                panel_title("📊 Alert Episodes by Detector")
                detector_counts = alerts_df["detector_name"].value_counts()
                st.bar_chart(detector_counts, color=AMBER)

        with chart_right:
            with st.container(border=True):
                panel_title("🧪 Alert Episodes by Substance")
                substance_data = alerts_df.copy()
                substance_data["substance"] = (
                    substance_data["substance"]
                    .fillna("Not specified")
                    .replace("nan", "Not specified")
                )
                substance_counts = substance_data["substance"].value_counts()
                st.bar_chart(substance_counts, color=ORANGE)

        with st.container(border=True):
            panel_title("📈 Alert Episodes Over Time")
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
            st.line_chart(monthly_alerts, color=AMBER)

        # ---------------- ALERT TABLE ----------------
        with st.container(border=True):
            panel_title("Alert Episodes")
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

        # ---------------- ALERT DETAILS ----------------
        with st.container(border=True):
            panel_title("🔍 Alert Details")

            if filtered_alerts.empty:
                st.info("No alerts match the current filters.")
            else:
                selected_alert_id = st.selectbox(
                    "Select an alert to inspect",
                    filtered_alerts["alert_id"].tolist()
                )

                selected_alert = filtered_alerts[
                    filtered_alerts["alert_id"] == selected_alert_id
                ].iloc[0]

                detail_col1, detail_col2 = st.columns(2)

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


# ==================================================
# RIGHT: AI INVESTIGATION AGENT (CHAT PANEL)
# ==================================================
with chat_col:
    with st.container(border=True):
        st.markdown('<span class="chat-marker"></span>', unsafe_allow_html=True)

        if selected_alert is None:
            st.markdown(
                '<div class="chat-header"><span class="chat-title">'
                '🤖 AI Investigation Agent</span></div>',
                unsafe_allow_html=True,
            )
            st.caption("Select an alert to start investigating.")
        else:
            alert_context = selected_alert.to_dict()
            alert_id = str(alert_context.get("alert_id", "unknown"))

            st.markdown(
                '<div class="chat-header"><span class="chat-title">'
                '🤖 AI Investigation Agent</span>'
                f'<span class="chat-chip">{alert_id}</span></div>',
                unsafe_allow_html=True,
            )
            st.caption(
                "Ask questions about this alert. "
                "The agent can use dataset analytics when needed."
            )

            if "agent_chats" not in st.session_state:
                st.session_state.agent_chats = {}

            if alert_id not in st.session_state.agent_chats:
                st.session_state.agent_chats[alert_id] = []

            agent_messages = st.session_state.agent_chats[alert_id]

            message_box = st.container(height=560, border=False)

            with message_box:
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

                with message_box:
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