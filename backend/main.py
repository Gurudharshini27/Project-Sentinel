
import os
import requests
import sqlite3

from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.anomaly_detector import detect_anomalies

from backend.recovery_manager import (
    create_recovery_plan,
    verify_recovery
)


# ---------------- APPLICATION SETTINGS ----------------

app = FastAPI(title="Project Sentinel API")

DATABASE = Path(__file__).resolve().parent.parent / "sentinel.db"

# Local URL is used on your laptop.
# Render uses the environment variable.

DEMO_SERVICE_URL = os.getenv(
    "DEMO_SERVICE_URL",
    "http://127.0.0.1:9001"
).rstrip("/")


# ---------------- SYSTEM STATE ----------------

system_state = {
    "cpu": 25,
    "memory": 40,
    "disk": 30,
    "response_time": 200,
    "errors": 0,
    "status": "Healthy"
}

last_detected_alerts = set()


# ---------------- REQUEST MODELS ----------------

class RecoveryRequest(BaseModel):
    action: str


class VerificationRequest(BaseModel):
    before_metrics: dict
    after_metrics: dict


class DemoRecoveryRequest(BaseModel):
    approved: bool = False


# ---------------- DATABASE ----------------

def create_database():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_incident(event, status):

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO incidents (event, timestamp, status)
        VALUES (?, ?, ?)
        """,
        (
            event,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            status
        )
    )

    connection.commit()
    connection.close()


create_database()


# ---------------- HOME ----------------

@app.get("/")
def home():

    return {
        "message": "Welcome to Project Sentinel API",
        "status": "online"
    }


# ---------------- HEALTH CHECK ----------------

@app.get("/health")
def health_check():

    return {
        "status": "online",
        "system_status": system_state["status"]
    }


# ---------------- SYSTEM METRICS ----------------

@app.get("/metrics")
def get_metrics():

    return system_state


# ---------------- SIMULATE FAILURE ----------------

@app.post("/simulate-failure")
def simulate_failure():

    global last_detected_alerts

    system_state["cpu"] = 95
    system_state["memory"] = 90
    system_state["disk"] = 30
    system_state["response_time"] = 5000
    system_state["errors"] = 20
    system_state["status"] = "Unhealthy"

    last_detected_alerts = set()

    save_incident(
        "High CPU failure simulated",
        "Unhealthy"
    )

    return {
        "success": True,
        "message": "High CPU failure simulated successfully.",
        "metrics": system_state
    }


# ---------------- SIMULATE HEALING ----------------

@app.post("/heal")
def heal_system():

    global last_detected_alerts

    system_state["cpu"] = 30
    system_state["memory"] = 45
    system_state["disk"] = 30
    system_state["response_time"] = 250
    system_state["errors"] = 0
    system_state["status"] = "Healthy"

    last_detected_alerts = set()

    save_incident(
        "System recovery simulated",
        "Healthy"
    )

    return {
        "success": True,
        "message": "System recovery simulated successfully.",
        "metrics": system_state
    }


# ---------------- ANOMALY DETECTION ----------------

@app.post("/detect-anomalies")
def detect_system_anomalies(metrics: dict | None = None):

    global last_detected_alerts

    if metrics:

        allowed_metrics = [
            "cpu",
            "memory",
            "disk",
            "response_time",
            "errors"
        ]

        for metric in allowed_metrics:

            if metric in metrics:
                system_state[metric] = metrics[metric]

    alerts = detect_anomalies(system_state)

    current_alerts = {
        (
            alert["metric"],
            alert["message"],
            alert["severity"]
        )
        for alert in alerts
    }

    new_alerts = current_alerts - last_detected_alerts

    for alert in alerts:

        alert_key = (
            alert["metric"],
            alert["message"],
            alert["severity"]
        )

        if alert_key in new_alerts:

            save_incident(
                f'{alert["message"]} Value: {alert["value"]}%',
                alert["severity"]
            )

    last_detected_alerts = current_alerts

    if alerts:
        system_state["status"] = "Unhealthy"
    else:
        system_state["status"] = "Healthy"

    return {
        "success": True,
        "alert_count": len(alerts),
        "alerts": alerts,
        "status": system_state["status"]
    }


# ---------------- CREATE RECOVERY PLAN ----------------

@app.post("/recovery-plan")
def recovery_plan(request: RecoveryRequest):

    result = create_recovery_plan(request.action)

    if not result["success"]:
        return result

    save_incident(
        f'Recovery plan created: {result["name"]}',
        result["risk"]
    )

    return result


# ---------------- APPROVE RECOVERY ----------------

@app.post("/approve-recovery")
def approve_recovery(request: RecoveryRequest):

    result = create_recovery_plan(request.action)

    if not result["success"]:
        return result

    save_incident(
        f'Human approved recovery recommendation: {result["name"]}',
        "Approved - Not Executed"
    )

    return {
        "success": True,
        "action": request.action,
        "approval": "Approved",
        "executed": False,
        "message": (
            "Approval recorded successfully. "
            "No operating-system recovery command was executed."
        )
    }


# ---------------- CONTROLLED DEMO SELF-HEALING ----------------

@app.post("/demo-recovery")
def demo_recovery(request: DemoRecoveryRequest):

    if not request.approved:

        raise HTTPException(
            status_code=403,
            detail="Human approval is required."
        )

    try:

        # STEP 1: Check demo application health.
        # Longer timeout allows Render free service to wake up.

        health_response = requests.get(
            f"{DEMO_SERVICE_URL}/health",
            timeout=90
        )

        if health_response.status_code == 200:

            return {
                "success": True,
                "message": "Demo application is already healthy.",
                "recovery_executed": False,
                "verified": True
            }

        if health_response.status_code != 503:

            raise HTTPException(
                status_code=502,
                detail=(
                    "Unexpected demo application response: "
                    + str(health_response.status_code)
                )
            )

        # STEP 2: Execute approved recovery.

        recovery_response = requests.post(
            f"{DEMO_SERVICE_URL}/recover",
            timeout=30
        )

        recovery_response.raise_for_status()

        # STEP 3: Verify recovery.

        verification_response = requests.get(
            f"{DEMO_SERVICE_URL}/health",
            timeout=30
        )

        verified = verification_response.status_code == 200

        save_incident(
            "Demo application recovery executed",
            "Verified" if verified else "Not Verified"
        )

        return {
            "success": True,
            "recovery_executed": True,
            "verified": verified,
            "recovery_result": recovery_response.json(),
            "message": (
                "Demo application recovered successfully."
                if verified
                else "Recovery executed but health verification failed."
            )
        }

    except requests.RequestException as error:

        save_incident(
            "Demo application recovery failed: " + str(error),
            "Failed"
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "Could not communicate with the demo application. "
                "Check the demo service URL and Render deployment. "
                "Error: " + str(error)
            )
        )


# ---------------- RECOVERY VERIFICATION ----------------

@app.post("/verify-recovery")
def recovery_verification(request: VerificationRequest):

    result = verify_recovery(
        request.before_metrics,
        request.after_metrics
    )

    status = (
        "Verified"
        if result["verified"]
        else "Not Verified"
    )

    save_incident(
        "Recovery verification: " + result["message"],
        status
    )

    return result


# ---------------- INCIDENT HISTORY ----------------

@app.get("/incidents")
def get_incidents():

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, event, timestamp, status
        FROM incidents
        ORDER BY id DESC
    """)

    incidents = [
        dict(row)
        for row in cursor.fetchall()
    ]

    connection.close()

    return incidents
