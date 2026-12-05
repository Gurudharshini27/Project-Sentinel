
import os
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

ALLOWED_ACTIONS = [
    "restart_worker_service",
    "clear_application_cache",
    "reset_db_connection_pool",
    "rollback_recent_deployment",
]


class IncidentAnalysis(BaseModel):
    incident_summary: str
    confirmed_facts: list[str]
    possible_root_causes: list[str]
    evidence_citations: list[str]
    recommended_action: Literal[
        "restart_worker_service",
        "clear_application_cache",
        "reset_db_connection_pool",
        "rollback_recent_deployment",
    ]
    action_justification: str
    risk_level: Literal["LOW", "MEDIUM", "HIGH"]
    verification_steps: list[str]


def local_analysis(metrics: dict, reason: str = "") -> dict:
    """Analyse system metrics locally without using an API."""

    cpu = metrics.get("cpu")
    memory = metrics.get("memory")
    disk = metrics.get("disk")
    response_time = metrics.get("response_time")
    errors = metrics.get("errors")

    facts = []
    causes = []
    evidence = []
    verification = []

    def available(value):
        return isinstance(value, (int, float))

    if available(cpu):
        facts.append(f"CPU usage is {cpu}%.")
        evidence.append(f"CPU usage: {cpu}%")

    if available(memory):
        facts.append(f"Memory usage is {memory}%.")
        evidence.append(f"Memory usage: {memory}%")

    if available(disk):
        facts.append(f"Disk usage is {disk}%.")
        evidence.append(f"Disk usage: {disk}%")

    if available(response_time):
        facts.append(f"Response time is {response_time} ms.")
        evidence.append(f"Response time: {response_time} ms")

    if available(errors):
        facts.append(f"Error count is {errors}.")
        evidence.append(f"Error count: {errors}")

    if not facts:
        facts.append("No usable system metrics were provided.")

    # Detect high CPU usage
    if available(cpu) and cpu >= 90:
        causes.append("High CPU usage may indicate heavy processing or a busy application.")
        action = "restart_worker_service"
        risk = "HIGH"
        summary = "High CPU usage detected."
        justification = "Investigate the busy worker service before considering a restart."

    # Detect high memory usage
    elif available(memory) and memory >= 90:
        causes.append("High memory usage may indicate memory pressure.")
        action = "clear_application_cache"
        risk = "HIGH"
        summary = "High memory usage detected."
        justification = "Investigate memory consumption and consider clearing the application cache."

    # Detect high disk usage
    elif available(disk) and disk >= 95:
        causes.append("Disk space is almost full.")
        action = "clear_application_cache"
        risk = "HIGH"
        summary = "Critical disk usage detected."
        justification = "Check disk usage and identify safe-to-remove temporary files."

    # Detect high response time
    elif available(response_time) and response_time >= 2000:
        causes.append("High response time may indicate application or database delays.")
        action = "reset_db_connection_pool"
        risk = "MEDIUM"
        summary = "Slow response time detected."
        justification = "Investigate database connection delays before considering a pool reset."

    # Detect application errors
    elif available(errors) and errors >= 10:
        causes.append("A high number of application errors was reported.")
        action = "rollback_recent_deployment"
        risk = "MEDIUM"
        summary = "High application error count detected."
        justification = "Review recent deployment changes before considering a rollback."

    else:
        action = None
        risk = "LOW"
        summary = "No critical system issue detected."
        causes.append("The available metrics do not currently indicate a critical problem.")

    if not causes:
        causes.append("No additional possible causes identified.")

    verification = [
        "Check CPU usage again.",
        "Check memory usage again.",
        "Check disk usage again.",
        "Review application logs for new errors.",
        "Confirm that system metrics return to normal levels.",
    ]

    if action is None:
        recommended_action = "No recovery action required"
    else:
        recommended_action = action

    if reason:
        summary = f"Local rule-based analysis (Gemini unavailable): {summary}"

    analysis = {
        "incident_summary": summary,
        "confirmed_facts": facts,
        "possible_root_causes": causes,
        "evidence_citations": evidence,
        "recommended_action": recommended_action,
        "action_justification": (
            justification if action else "Continue monitoring the system."
        ),
        "risk_level": risk,
        "verification_steps": verification,
    }

    return {
        "success": True,
        "analysis": analysis,
        "source": "local_rule_based",
    }


def analyze_incident(metrics: dict) -> dict:
    """Try Gemini first. Use local analysis if Gemini is unavailable."""

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-3-flash-preview"
    ).strip()

    if not api_key or api_key == "your_actual_gemini_api_key_here":
        return local_analysis(metrics, "Gemini API key unavailable.")

    try:
        from google import genai
        from google.genai import types

        logs_text = "\n".join(metrics.get("logs", [])[-10:])

        prompt = f"""
You are a Senior Site Reliability Engineer
analyzing Project Sentinel system failures.

Analyse the following system information.

Rules:
1. Never invent metrics or logs.
2. Separate confirmed facts from possible causes.
3. Choose only an approved recovery action.
4. Never generate shell commands.

CPU Usage: {metrics.get('cpu')}%
Memory Usage: {metrics.get('memory')}%
Disk Usage: {metrics.get('disk')}%
Response Time: {metrics.get('response_time')} ms
Error Count: {metrics.get('errors')}

Recent Logs:
{logs_text}

Allowed actions: {ALLOWED_ACTIONS}
"""

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=IncidentAnalysis,
                temperature=0.2,
            ),
        )

        if response.parsed:
            return {
                "success": True,
                "analysis": response.parsed.model_dump(),
                "source": "gemini",
            }

        return local_analysis(metrics, "Gemini returned an invalid response.")

    except Exception as e:
        return local_analysis(metrics, str(e))
