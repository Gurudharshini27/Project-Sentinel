
import os
import requests

# ---------------- CLOUD BACKEND SETTINGS ----------------

BACKEND_URL = os.getenv(
    "SENTINEL_BACKEND_URL",
    "https://project-sentinel-api-pjs4.onrender.com"
).rstrip("/")

TIMEOUT = 120


# ---------------- API GET ----------------

def api_get(endpoint):

    try:
        response = requests.get(
            f"{BACKEND_URL}/{endpoint}",
            timeout=TIMEOUT
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        return {
            "error": str(error)
        }


# ---------------- API POST ----------------

def api_post(endpoint, data=None):

    try:
        response = requests.post(
            f"{BACKEND_URL}/{endpoint}",
            json=data,
            timeout=TIMEOUT
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        return {
            "error": str(error)
        }


# ---------------- HEALTH ----------------

def get_health():
    return api_get("health")


# ---------------- METRICS ----------------

def get_metrics():
    return api_get("metrics")


# ---------------- FAILURE SIMULATION ----------------

def simulate_failure():
    return api_post("simulate-failure")


# ---------------- SYSTEM HEALING ----------------

def heal_system():
    return api_post("heal")


# ---------------- INCIDENT HISTORY ----------------

def get_incidents():
    return api_get("incidents")


# ---------------- RECOVERY PLANNING ----------------

def create_recovery_plan(action):

    return api_post(
        "recovery-plan",
        {"action": action}
    )


# ---------------- RECOVERY APPROVAL ----------------

def approve_recovery():

    return api_post(
        "approve-recovery"
    )


# ---------------- RECOVERY VERIFICATION ----------------

def verify_recovery(before_metrics, after_metrics):

    return api_post(
        "verify-recovery",
        {
            "before_metrics": before_metrics,
            "after_metrics": after_metrics
        }
    )


# ---------------- HUMAN-APPROVED DEMO SELF-HEALING ----------------

def recover_demo_service():

    return api_post(
        "demo-recovery",
        {"approved": True}
    )
