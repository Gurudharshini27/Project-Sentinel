
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "online"


def test_metrics_endpoint():
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "cpu" in response.json()
    assert "memory" in response.json()
    assert "disk" in response.json()


def test_simulate_failure():
    response = client.post("/simulate-failure")

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["metrics"]["status"] == "Unhealthy"


def test_heal_endpoint():
    response = client.post("/heal")

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["metrics"]["status"] == "Healthy"


def test_recovery_plan_endpoint():
    response = client.post(
        "/recovery-plan",
        json={"action": "restart_worker_service"}
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["executed"] is False


def test_approve_recovery_endpoint():
    response = client.post(
        "/approve-recovery",
        json={"action": "restart_worker_service"}
    )

    assert response.status_code == 200
    assert response.json()["approval"] == "Approved"
    assert response.json()["executed"] is False


def test_verify_recovery_endpoint():
    response = client.post(
        "/verify-recovery",
        json={
            "before_metrics": {
                "cpu": 95,
                "memory": 90,
                "disk": 98
            },
            "after_metrics": {
                "cpu": 30,
                "memory": 40,
                "disk": 50
            }
        }
    )

    assert response.status_code == 200
    assert response.json()["verified"] is True


def test_incidents_endpoint():
    response = client.get("/incidents")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
