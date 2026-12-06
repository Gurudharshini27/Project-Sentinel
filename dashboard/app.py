
import streamlit as st
import pandas as pd
import sys
import requests

from pathlib import Path
from datetime import datetime

# ---------------- PROJECT CONNECTION ----------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DASHBOARD_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(DASHBOARD_DIR))

from system_monitor import get_system_metrics
from ai_analyzer import analyze_incident

from api_client import (
    get_health,
    get_incidents,
    simulate_failure,
    heal_system
)

# ---------------- CLOUD CONNECTION ----------------

BACKEND_URL = "https://project-sentinel-api-pjs4.onrender.com"

DEMO_SERVICE_URL = "https://project-sentinel-demo.onrender.com"

REQUEST_TIMEOUT = 120

RECOVERY_ACTIONS = {
    "restart_worker_service": "Restart Worker Service",
    "clear_application_cache": "Clear Application Cache",
    "reset_db_connection_pool": "Reset Database Connection Pool",
    "rollback_recent_deployment": "Rollback Recent Deployment"
}


# ---------------- API FUNCTIONS ----------------

def api_post(endpoint, data=None):

    try:
        response = requests.post(
            f"{BACKEND_URL}/{endpoint}",
            json=data,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        return {"error": str(error)}


def check_anomalies(metrics):
    return api_post("detect-anomalies", metrics)


def create_recovery_plan(action):
    return api_post("recovery-plan", {"action": action})


def approve_recovery(action):
    return api_post("approve-recovery", {"action": action})


def recover_demo_service():
    return api_post(
        "demo-recovery",
        {"approved": True}
    )


def verify_recovery(before_metrics, after_metrics):

    return api_post(
        "verify-recovery",
        {
            "before_metrics": before_metrics,
            "after_metrics": after_metrics
        }
    )


# ---------------- RECOVERY SUGGESTION ----------------

def suggest_recovery_action():

    cpu = st.session_state.cpu
    memory = st.session_state.memory
    disk = st.session_state.disk
    latency = st.session_state.latency
    errors = st.session_state.errors

    if isinstance(cpu, (int, float)) and cpu >= 85:
        return "restart_worker_service"

    if isinstance(memory, (int, float)) and memory >= 90:
        return "clear_application_cache"

    if isinstance(disk, (int, float)) and disk >= 95:
        return "clear_application_cache"

    if isinstance(latency, (int, float)) and latency >= 2000:
        return "reset_db_connection_pool"

    if isinstance(errors, (int, float)) and errors >= 10:
        return "rollback_recent_deployment"

    return "clear_application_cache"


# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Project Sentinel",
    page_icon="🛡️",
    layout="wide"
)


# ---------------- SESSION DATA ----------------

if "cpu" not in st.session_state:

    st.session_state.cpu = 25.0
    st.session_state.memory = 40.0
    st.session_state.disk = 30.0
    st.session_state.latency = 200
    st.session_state.errors = 0

    st.session_state.status = "Healthy"
    st.session_state.incidents = []
    st.session_state.alerts = []

    st.session_state.history = [
        {"Time": "Start", "CPU": 25.0, "Memory": 40.0}
    ]

    st.session_state.active_mode = "Demo"
    st.session_state.ai_result = None
    st.session_state.recovery_plan = None
    st.session_state.approval_result = None
    st.session_state.verification_result = None
    st.session_state.before_metrics = None
    st.session_state.demo_recovery_result = None


if "demo_recovery_result" not in st.session_state:
    st.session_state.demo_recovery_result = None


# ---------------- SIDEBAR ----------------

st.sidebar.title("🛡️ Sentinel Control")

monitoring_mode = st.sidebar.radio(
    "Monitoring Mode",
    ["Real Laptop", "Demo"]
)

if monitoring_mode != st.session_state.active_mode:

    st.session_state.active_mode = monitoring_mode
    st.session_state.ai_result = None
    st.session_state.alerts = []
    st.session_state.recovery_plan = None
    st.session_state.approval_result = None
    st.session_state.verification_result = None
    st.session_state.before_metrics = None

    if monitoring_mode == "Demo":

        st.session_state.cpu = 25.0
        st.session_state.memory = 40.0
        st.session_state.disk = 30.0
        st.session_state.latency = 200
        st.session_state.errors = 0
        st.session_state.status = "Healthy"

    else:

        st.session_state.latency = None
        st.session_state.errors = None


if st.sidebar.button("🔄 Refresh Dashboard"):
    st.rerun()


# ---------------- BACKEND STATUS ----------------

backend_health = get_health()

st.sidebar.subheader("Backend Connection")

if backend_health.get("status") == "online":

    st.sidebar.success("FastAPI Connected")

else:

    st.sidebar.error("Backend Offline")

    st.sidebar.caption(
        "Check your Render backend URL and deployment."
    )


# ---------------- DESIGN ----------------

st.markdown("""
<style>

.main {
    background-color: #0e1117;
}

.block-container {
    padding-top: 2rem;
}

[data-testid="stMetric"] {
    background: #1c2333;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #30394b;
}

</style>
""", unsafe_allow_html=True)


# ---------------- LIVE DASHBOARD ----------------

@st.fragment(
    run_every="5s" if monitoring_mode == "Real Laptop" else None
)

def live_dashboard(mode):

    # -------- REAL LAPTOP MODE --------

    if mode == "Real Laptop":

        metrics = get_system_metrics()

        st.session_state.cpu = metrics["cpu"]
        st.session_state.memory = metrics["memory"]
        st.session_state.disk = metrics["disk"]

        st.session_state.latency = None
        st.session_state.errors = None

        detection = check_anomalies({
            "cpu": metrics["cpu"],
            "memory": metrics["memory"],
            "disk": metrics["disk"]
        })

        if detection.get("error"):

            st.warning(
                "Anomaly detection unavailable: "
                + detection["error"]
            )

        else:

            st.session_state.alerts = detection.get("alerts", [])

            st.session_state.status = detection.get(
                "status", "Healthy"
            )

        st.session_state.history.append({
            "Time": metrics["timestamp"],
            "CPU": metrics["cpu"],
            "Memory": metrics["memory"]
        })

        st.session_state.history = (
            st.session_state.history[-30:]
        )

    # -------- HEADER --------

    st.title("🛡️ PROJECT SENTINEL")

    st.caption("AI-POWERED SELF-HEALING DEVOPS SYSTEM")

    if st.session_state.status == "Healthy":

        st.success("● SYSTEM HEALTHY")

    else:

        st.error("● SYSTEM UNHEALTHY - INCIDENT DETECTED")

    st.caption(f"Monitoring Mode: {mode}")

    st.divider()

    # -------- SIDEBAR STATUS --------

    st.sidebar.subheader("System Status")

    if st.session_state.status == "Healthy":

        st.sidebar.success("Healthy")

    else:

        st.sidebar.error("Unhealthy")

    st.sidebar.metric(
        "Active Alerts",
        len(st.session_state.alerts)
    )

    # -------- METRICS --------

    st.subheader("📊 System Monitoring")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("CPU Usage", f"{st.session_state.cpu:.1f}%")

    c2.metric("Memory Usage", f"{st.session_state.memory:.1f}%")

    c3.metric("Disk Usage", f"{st.session_state.disk:.1f}%")

    c4.metric(
        "Response Time",
        f"{st.session_state.latency} ms"
        if st.session_state.latency is not None
        else "N/A"
    )

    c5.metric(
        "Error Count",
        st.session_state.errors
        if st.session_state.errors is not None
        else "N/A"
    )

    # -------- ANOMALY ALERTS --------

    st.divider()

    st.subheader("🚨 Automatic Anomaly Detection")

    if st.session_state.alerts:

        for alert in st.session_state.alerts:

            message = (
                f'{alert["metric"]}: {alert["message"]} '
                f'Current value: {alert["value"]}%'
            )

            if alert["severity"] == "CRITICAL":

                st.error("🔴 CRITICAL - " + message)

            elif alert["severity"] == "HIGH":

                st.warning("🟠 HIGH - " + message)

            else:

                st.info(message)

    else:

        st.success(
            "No anomalies detected. All monitored resources are within limits."
        )

    st.divider()

    # -------- TABS --------

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Overview",
        "🤖 AI Diagnosis",
        "🕒 Incident Timeline",
        "🔧 Recovery Management",
        "📊 Recovery Verification"
    ])

    # -------- OVERVIEW --------

    with tab1:

        st.subheader("Resource Usage")

        history = pd.DataFrame(st.session_state.history)

        st.line_chart(
            history.set_index("Time")[["CPU", "Memory"]]
        )

        st.subheader("🚨 Chaos Control Panel")

        if mode == "Demo":

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "🚨 Simulate High CPU Failure",
                    use_container_width=True
                ):

                    result = simulate_failure()

                    if result.get("error"):

                        st.error("Backend error: " + result["error"])

                    else:

                        metrics = result.get("metrics", {})

                        st.session_state.cpu = metrics.get("cpu", 95.0)
                        st.session_state.memory = metrics.get("memory", 90.0)
                        st.session_state.disk = metrics.get("disk", 30.0)
                        st.session_state.latency = metrics.get("response_time", 5000)
                        st.session_state.errors = metrics.get("errors", 20)

                        detection = check_anomalies({
                            "cpu": st.session_state.cpu,
                            "memory": st.session_state.memory,
                            "disk": st.session_state.disk,
                            "response_time": st.session_state.latency,
                            "errors": st.session_state.errors
                        })

                        if detection.get("error"):

                            st.error(detection["error"])

                        else:

                            st.session_state.alerts = detection.get("alerts", [])

                            st.session_state.status = detection.get(
                                "status", "Unhealthy"
                            )

                        st.session_state.ai_result = None
                        st.session_state.recovery_plan = None
                        st.session_state.approval_result = None
                        st.session_state.verification_result = None
                        st.session_state.before_metrics = None

                        st.session_state.incidents.append({
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "event": "High CPU failure simulated through FastAPI"
                        })

                        st.success("Failure simulated successfully!")

                        st.rerun()

            with col2:

                if st.button(
                    "🔄 Simulate Recovery (Demo)",
                    use_container_width=True
                ):

                    if st.session_state.status == "Unhealthy":

                        st.session_state.before_metrics = {
                            "cpu": st.session_state.cpu,
                            "memory": st.session_state.memory,
                            "disk": st.session_state.disk
                        }

                        result = heal_system()

                        if result.get("error"):

                            st.error("Backend error: " + result["error"])

                        else:

                            metrics = result.get("metrics", {})

                            st.session_state.cpu = metrics.get("cpu", 30.0)
                            st.session_state.memory = metrics.get("memory", 45.0)
                            st.session_state.disk = metrics.get("disk", 30.0)
                            st.session_state.latency = metrics.get("response_time", 250)
                            st.session_state.errors = metrics.get("errors", 0)

                            st.session_state.status = "Healthy"
                            st.session_state.alerts = []
                            st.session_state.ai_result = None

                            st.session_state.recovery_plan = None
                            st.session_state.approval_result = None
                            st.session_state.verification_result = None

                            st.session_state.incidents.append({
                                "time": datetime.now().strftime("%H:%M:%S"),
                                "event": "Demo recovery simulated through FastAPI"
                            })

                            st.success(
                                "Demo recovery completed! "
                                "You can now verify the metrics."
                            )

                            st.rerun()

                    else:

                        st.info("No recovery required.")

        else:

            st.info(
                "Real Laptop Mode is active. "
                "Your actual laptop metrics are monitored every 5 seconds."
            )

    # -------- AI DIAGNOSIS --------

    with tab2:

        st.subheader("🤖 AI Root Cause Analysis")

        st.write(
            "Analyse the current system metrics using "
            "Gemini AI or local rule-based analysis."
        )

        if st.button(
            "🧠 Run AI Analysis",
            use_container_width=True
        ):

            analysis_metrics = {
                "cpu": st.session_state.cpu,
                "memory": st.session_state.memory,
                "disk": st.session_state.disk,
                "response_time": st.session_state.latency,
                "errors": st.session_state.errors,
                "logs": [
                    f"{item['time']} - {item['event']}"
                    for item in st.session_state.incidents[-10:]
                ]
            }

            with st.spinner("Analysing system metrics..."):

                st.session_state.ai_result = analyze_incident(
                    analysis_metrics
                )

        result = st.session_state.ai_result

        if result:

            if result.get("success"):

                analysis = result["analysis"]

                if result.get("source") == "gemini":

                    st.success("Gemini AI Analysis Completed")

                else:

                    st.info("Local Rule-Based Analysis Completed")

                st.markdown("### Incident Summary")
                st.write(analysis["incident_summary"])

                st.markdown("### Confirmed Facts")

                for fact in analysis["confirmed_facts"]:
                    st.write(f"• {fact}")

                st.markdown("### Possible Root Causes")

                for cause in analysis["possible_root_causes"]:
                    st.write(f"• {cause}")

                st.markdown("### Evidence")

                for evidence in analysis["evidence_citations"]:
                    st.write(f"• {evidence}")

                st.markdown("### Recommended Recovery Action")
                st.info(analysis["recommended_action"])
                st.write(analysis["action_justification"])

                st.markdown("### Risk Level")

                risk = analysis["risk_level"]

                if risk == "HIGH":
                    st.error(risk)

                elif risk == "MEDIUM":
                    st.warning(risk)

                else:
                    st.success(risk)

                st.markdown("### Verification Steps")

                for step in analysis["verification_steps"]:
                    st.write(f"☑ {step}")

                st.caption(
                    "Recommendations require human review. "
                    "No recovery action is executed automatically."
                )

            else:

                st.error("AI analysis could not be completed.")

                st.write(result.get("error", "Unknown error"))

        else:

            st.info(
                "Click 'Run AI Analysis' to analyse "
                "the current system metrics."
            )

    # -------- INCIDENT TIMELINE --------

    with tab3:

        st.subheader("🕒 Incident History")

        database_incidents = get_incidents()

        if isinstance(database_incidents, dict) and database_incidents.get("error"):

            st.warning(
                "Could not retrieve database history: "
                + database_incidents["error"]
            )

        else:

            if database_incidents:

                st.markdown("#### Saved Backend Incidents")

                for incident in database_incidents:

                    st.write(
                        f"**{incident['timestamp']}** — "
                        f"{incident['event']} "
                        f"({incident['status']})"
                    )

            else:

                st.info("No incidents saved in the database yet.")

        if st.session_state.incidents:

            st.markdown("#### Current Session Events")

            for incident in reversed(st.session_state.incidents):

                st.write(
                    f"**{incident['time']}** — "
                    f"{incident['event']}"
                )

    # -------- RECOVERY MANAGEMENT --------

    with tab4:

        st.subheader("🔧 Smart Recovery Management")

        st.warning(
            "Human approval is required. "
            "The controlled self-healing demo only operates on "
            "the separate demo application."
        )

        # -------- CONTROLLED SELF-HEALING DEMO --------

        st.markdown("### 🛡️ Controlled Self-Healing Demo")

        st.write(
            "Simulate a failure in a separate demo application, "
            "approve recovery, execute it, and verify application health."
        )

        try:

            demo_health = requests.get(
                f"{DEMO_SERVICE_URL}/health",
                timeout=REQUEST_TIMEOUT
            )

            if demo_health.status_code == 200:

                st.success("Demo Application: HEALTHY")

            elif demo_health.status_code == 503:

                st.error("Demo Application: UNHEALTHY")

            else:

                st.warning(
                    f"Unexpected demo application response: "
                    f"{demo_health.status_code}"
                )

        except requests.RequestException as error:

            st.error(
                f"Demo application connection failed: {error}"
            )

        # Simulate failure

        if st.button(
            "🚨 Simulate Demo Application Failure",
            use_container_width=True
        ):

            try:

                response = requests.post(
                    f"{DEMO_SERVICE_URL}/simulate-failure",
                    timeout=REQUEST_TIMEOUT
                )

                response.raise_for_status()

                st.session_state.demo_recovery_result = None

                st.success("Demo application failure simulated!")

                st.rerun()

            except requests.RequestException as error:

                st.error(
                    f"Failure simulation failed: {error}"
                )

        st.divider()

        # Human approval

        st.markdown("#### Human Approval")

        approved = st.checkbox(
            "I approve recovery of the controlled demo application.",
            key="demo_recovery_approved"
        )

        if st.button(
            "✅ Approve and Execute Self-Healing",
            disabled=not approved,
            use_container_width=True
        ):

            with st.spinner(
                "Executing approved recovery and verifying health..."
            ):

                result = recover_demo_service()

                st.session_state.demo_recovery_result = result

        # Display recovery result

        result = st.session_state.demo_recovery_result

        if result:

            st.markdown("#### Recovery Execution Result")

            if result.get("error"):

                st.error(result["error"])

            elif result.get("verified"):

                st.success("SELF-HEALING SUCCESSFUL!")

                st.write(
                    "Recovery executed:",
                    result.get("recovery_executed")
                )

                st.write(
                    "Health verified:",
                    result.get("verified")
                )

                st.info(result.get("message"))

            else:

                st.error(
                    result.get(
                        "message",
                        "Recovery could not be verified."
                    )
                )

        st.divider()

        # -------- EXISTING RECOVERY PLANNING --------

        st.markdown("### Smart Recovery Planning")

        recommended_action = suggest_recovery_action()

        selected_action = st.selectbox(
            "Select Recovery Action",
            options=list(RECOVERY_ACTIONS.keys()),
            index=list(RECOVERY_ACTIONS.keys()).index(recommended_action),
            format_func=lambda action: RECOVERY_ACTIONS[action]
        )

        st.caption(
            "Suggested action: "
            + RECOVERY_ACTIONS[recommended_action]
        )

        if st.button(
            "📋 Create Recovery Plan",
            use_container_width=True
        ):

            plan = create_recovery_plan(selected_action)

            if plan.get("error"):

                st.error(plan["error"])

            elif plan.get("success"):

                st.session_state.recovery_plan = plan
                st.session_state.approval_result = None

                st.success("Recovery plan created!")

            else:

                st.error(
                    plan.get("message", "Plan creation failed.")
                )

        plan = st.session_state.recovery_plan

        if plan:

            st.markdown("### Recovery Plan Details")

            st.write("**Action:**", plan.get("name"))
            st.write("**Description:**", plan.get("description"))

            risk = plan.get("risk", "UNKNOWN")

            if risk == "HIGH":
                st.error("Risk Level: HIGH")

            elif risk == "MEDIUM":
                st.warning("Risk Level: MEDIUM")

            else:
                st.success("Risk Level: LOW")

            st.write(
                "**Human approval required:**",
                plan.get("approval_required")
            )

            if st.button(
                "✅ Approve Recovery Plan",
                use_container_width=True
            ):

                approval = approve_recovery(plan["action"])

                if approval.get("error"):

                    st.error(approval["error"])

                elif approval.get("success"):

                    st.session_state.approval_result = approval

                    st.success("Approval recorded!")

                else:

                    st.error(
                        approval.get("message", "Approval failed.")
                    )

            approval = st.session_state.approval_result

            if approval:

                st.markdown("### Approval Result")

                st.success(
                    "Approval Status: "
                    + approval.get("approval", "Approved")
                )

                st.write(
                    "**Executed:**",
                    approval.get("executed")
                )

                st.info(approval.get("message"))

    # -------- RECOVERY VERIFICATION --------

    with tab5:

        st.subheader("📊 Recovery Verification")

        st.write(
            "Compare system metrics before and after recovery."
        )

        before = st.session_state.before_metrics

        if before:

            st.success(
                "Before-recovery metrics captured from Demo Mode."
            )

            st.markdown("### Before Recovery")

            a, b, c = st.columns(3)

            a.metric("CPU", f'{before["cpu"]}%')
            b.metric("Memory", f'{before["memory"]}%')
            c.metric("Disk", f'{before["disk"]}%')

            st.markdown("### After Recovery")

            after = {
                "cpu": st.session_state.cpu,
                "memory": st.session_state.memory,
                "disk": st.session_state.disk
            }

            a, b, c = st.columns(3)

            a.metric("CPU", f'{after["cpu"]}%')
            b.metric("Memory", f'{after["memory"]}%')
            c.metric("Disk", f'{after["disk"]}%')

            if st.button(
                "🔍 Verify Recovery",
                use_container_width=True
            ):

                with st.spinner("Verifying recovery..."):

                    result = verify_recovery(before, after)

                if result.get("error"):

                    st.error(result["error"])

                else:

                    st.session_state.verification_result = result

            verification = st.session_state.verification_result

            if verification:

                st.divider()

                st.markdown("### Verification Result")

                if verification.get("verified"):

                    st.success(
                        "✅ Recovery Verified Successfully!"
                    )

                else:

                    st.warning(
                        "⚠️ Recovery Not Fully Verified."
                    )

                improvements = verification.get(
                    "improvements", {}
                )

                for metric, details in improvements.items():

                    st.write(
                        f"**{metric.upper()}**: "
                        f'{details["before"]}% → '
                        f'{details["after"]}%'
                    )

                    if details["improved"]:
                        st.success(f"{metric.upper()} improved.")

                    else:
                        st.warning(
                            f"{metric.upper()} did not improve."
                        )

                st.info(verification.get("message", ""))

        else:

            st.info(
                "No before-recovery metrics available yet. "
                "Switch to Demo mode, simulate a failure, "
                "and then simulate recovery to capture metrics."
            )

            st.write(
                "This verification feature uses the "
                "Demo Mode recovery workflow."
            )

    # -------- FOOTER --------

    st.divider()

    st.caption(
        "PROJECT SENTINEL | AI-Powered DevOps Monitoring System"
    )


# ---------------- START DASHBOARD ----------------

live_dashboard(monitoring_mode)
