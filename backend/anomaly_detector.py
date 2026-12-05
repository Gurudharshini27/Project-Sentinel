
def detect_anomalies(metrics):
    """
    Detect abnormal system resource usage.
    """

    alerts = []

    cpu = metrics.get("cpu")
    memory = metrics.get("memory")
    disk = metrics.get("disk")

    if isinstance(cpu, (int, float)) and cpu >= 85:
        alerts.append({
            "metric": "CPU",
            "value": cpu,
            "message": "High CPU usage detected!",
            "severity": "HIGH"
        })

    if isinstance(memory, (int, float)) and memory >= 90:
        alerts.append({
            "metric": "Memory",
            "value": memory,
            "message": "High memory usage detected!",
            "severity": "HIGH"
        })

    if isinstance(disk, (int, float)) and disk >= 95:
        alerts.append({
            "metric": "Disk",
            "value": disk,
            "message": "Critical disk usage detected!",
            "severity": "CRITICAL"
        })

    return alerts
