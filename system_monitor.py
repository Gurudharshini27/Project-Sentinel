
import psutil
from datetime import datetime


def get_system_metrics():
    cpu = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory()

    disk = psutil.disk_usage("C:\\")

    return {
        "cpu": cpu,
        "memory": memory.percent,
        "disk": disk.percent,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    }


if __name__ == "__main__":
    metrics = get_system_metrics()

    print("PROJECT SENTINEL - SYSTEM MONITOR")
    print("---------------------------------")
    print("CPU Usage:", metrics["cpu"], "%")
    print("Memory Usage:", metrics["memory"], "%")
    print("Disk Usage:", metrics["disk"], "%")
    print("Time:", metrics["timestamp"])
