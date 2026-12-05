
from fastapi import FastAPI, HTTPException
from datetime import datetime

app = FastAPI(title="Sentinel Demo Application")

service_state = {
    "status": "Healthy",
    "requests": 0,
    "last_updated": datetime.now().isoformat()
}


@app.get("/")
def home():
    return {
        "message": "Sentinel Demo Application",
        "status": service_state["status"]
    }


@app.get("/health")
def health_check():
    service_state["requests"] += 1

    if service_state["status"] != "Healthy":
        raise HTTPException(
            status_code=503,
            detail="Application is unhealthy"
        )

    return {
        "status": "Healthy",
        "message": "Application is running",
        "requests": service_state["requests"],
        "last_updated": service_state["last_updated"]
    }


@app.post("/simulate-failure")
def simulate_failure():
    service_state["status"] = "Unhealthy"
    service_state["last_updated"] = datetime.now().isoformat()

    return {
        "success": True,
        "status": "Unhealthy",
        "message": "Demo application failure simulated"
    }


@app.post("/recover")
def recover_application():
    service_state["status"] = "Healthy"
    service_state["last_updated"] = datetime.now().isoformat()

    return {
        "success": True,
        "status": "Healthy",
        "message": "Demo application recovered successfully"
    }
