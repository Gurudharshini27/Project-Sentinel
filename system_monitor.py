
import psutil
import os
from datetime import datetime


def get_system_metrics():

    # CPU usage
    cpu = psutil.cpu_percent(interval=1)

    # Memory usage
    memory = psutil.virtual_memory().percent

    # Cross-platform disk usage
    disk_path = os.path.abspath(os.sep)
    disk = psutil.disk_usage(disk_path).percent

    return {
        "cpu": cpu,
        "memory": memory,
        "disk": disk,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    }
