
import requests

BACKEND_URL = "http://127.0.0.1:8000"


def get_health():
    try:
        response = requests.get(
            f"{BACKEND_URL}/health", timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": str(e)}


def get_metrics():
    try:
        response = requests.get(
            f"{BACKEND_URL}/metrics", timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": str(e)}


def simulate_failure():
    try:
        response = requests.post(
            f"{BACKEND_URL}/simulate-failure", timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": str(e)}


def heal_system():
    try:
        response = requests.post(
            f"{BACKEND_URL}/heal", timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": str(e)}


def get_incidents():
    try:
        response = requests.get(
            f"{BACKEND_URL}/incidents", timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": str(e)}
