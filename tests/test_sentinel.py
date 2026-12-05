
from backend.anomaly_detector import detect_anomalies
from backend.recovery_manager import create_recovery_plan, verify_recovery


def test_high_cpu_detection():
    metrics = {
        "cpu": 95,
        "memory": 40,
        "disk": 30
    }

    alerts = detect_anomalies(metrics)

    assert len(alerts) == 1
    assert alerts[0]["metric"] == "CPU"
    assert alerts[0]["severity"] == "HIGH"


def test_healthy_system():
    metrics = {
        "cpu": 25,
        "memory": 40,
        "disk": 30
    }

    alerts = detect_anomalies(metrics)

    assert alerts == []


def test_valid_recovery_plan():
    result = create_recovery_plan("restart_worker_service")

    assert result["success"] is True
    assert result["approval_required"] is True
    assert result["executed"] is False


def test_invalid_recovery_plan():
    result = create_recovery_plan("unknown_action")

    assert result["success"] is False


def test_recovery_verification_success():
    before = {"cpu": 95, "memory": 90, "disk": 98}
    after = {"cpu": 30, "memory": 45, "disk": 50}

    result = verify_recovery(before, after)

    assert result["verified"] is True


def test_recovery_verification_failure():
    before = {"cpu": 95, "memory": 90, "disk": 30}
    after = {"cpu": 30, "memory": 45, "disk": 30}

    result = verify_recovery(before, after)

    assert result["verified"] is False
