
import os
import requests

# Cloud backend URL
BACKEND_URL = os.getenv(
    "SENTINEL_BACKEND_URL",
    "https://project-sentinel-api-pjs4.onrender.com"
)


def api_get(endpoint):
    try:
        response = requests.get(
            f"{BACKEND_URL}/{endpoint}",
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": str(e)}


def api_post(endpoint, data=None):
    try:
        response = requests.post(
            f"{BACKEND_URL}/{endpoint}",
            json=data,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": str(e)}


def get_health():
    return api_get("health")


def get_metrics():
    return api_get("metrics")


def simulate_failure():
    return api_post("simulate-failure")


def heal_system():
    return api_post("heal")


def get_incidents():
    return api_get("incidents")


def create_recovery_plan(action):
    return api_post("recovery-plan", {"action": action})


def approve_recovery():
    return api_post("approve-recovery")


def verify_recovery(before_metrics, after_metrics):
    return api_post(
        "verify-recovery",
        {
            "before_metrics": before_metrics,
            "after_metrics": after_metrics
        }
    )
