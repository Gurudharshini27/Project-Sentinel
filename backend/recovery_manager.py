
# PROJECT SENTINEL
# Smart Recovery Manager

ALLOWED_ACTIONS = {
    "restart_worker_service": {
        "name": "Restart Worker Service",
        "description": "Restart an application worker to recover from high CPU usage.",
        "risk": "MEDIUM"
    },

    "clear_application_cache": {
        "name": "Clear Application Cache",
        "description": "Clear temporary application cache to reduce memory or disk pressure.",
        "risk": "LOW"
    },

    "reset_db_connection_pool": {
        "name": "Reset Database Connection Pool",
        "description": "Refresh database connections when response time is high.",
        "risk": "MEDIUM"
    },

    "rollback_recent_deployment": {
        "name": "Rollback Recent Deployment",
        "description": "Recommend reverting a recent deployment when application errors increase.",
        "risk": "HIGH"
    }
}


def create_recovery_plan(action):
    """
    Create a safe recovery recommendation.
    This function does not execute system commands.
    """

    if not action:
        return {
            "success": False,
            "message": "No recovery action is required."
        }

    if action not in ALLOWED_ACTIONS:
        return {
            "success": False,
            "message": "Recovery action is not allowed."
        }

    recovery = ALLOWED_ACTIONS[action]

    return {
        "success": True,
        "action": action,
        "name": recovery["name"],
        "description": recovery["description"],
        "risk": recovery["risk"],
        "approval_required": True,
        "executed": False,
        "message": "Recovery plan created. Human approval is required."
    }


def verify_recovery(before_metrics, after_metrics):
    """
    Compare system metrics before and after recovery.
    """

    improvements = {}

    for metric in ["cpu", "memory", "disk"]:
        before = before_metrics.get(metric)
        after = after_metrics.get(metric)

        if (
            isinstance(before, (int, float))
            and isinstance(after, (int, float))
        ):
            improvements[metric] = {
                "before": before,
                "after": after,
                "improved": after < before
            }

    recovered = (
        improvements
        and all(item["improved"] for item in improvements.values())
    )

    return {
        "verified": bool(recovered),
        "improvements": improvements,
        "message": (
            "System metrics improved."
            if recovered
            else "Recovery has not been fully verified."
        )
    }
