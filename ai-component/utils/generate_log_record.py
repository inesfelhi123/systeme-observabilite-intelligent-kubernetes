import time
from datetime import datetime

def generate_log_record(message, log_id=None, root_cause="", suggestion=""):
    """
    Génère dynamiquement un logRecord avec les champs root_cause, severity, suggestion et log_id.
    """
    now_ns = int(time.time() * 1_000_000_000)  
    return {
        "timeUnixNano": str(now_ns),
        "observedTimeUnixNano": str(now_ns),
        "severityText": "INFO",  
        "severityNumber": 9, 
        "body": {"stringValue": message},
        "attributes": [
            {"key": "log_id", "value": {"stringValue": log_id }},
            {"key": "root_cause", "value": {"stringValue": root_cause}},
            {"key": "suggestion", "value": {"stringValue": suggestion}},
            {"key": "timestamp", "value": {"stringValue": datetime.now().isoformat()}}
        ]
    }


ai_logs_template = {
    "resourceLogs": [
        {
            "resource": {
                "attributes": [
                    {"key": "service.name", "value": {"stringValue": "ai-suggestion-service"}},
                    {"key": "service.namespace", "value": {"stringValue": "default"}},
                    {"key": "service.version", "value": {"stringValue": "1.0.0"}}
                ]
            },
            "scopeLogs": [
                {
                    "scope": {"name": "ai-suggestion-processor", "version": "1.0.0"},
                    "logRecords": [] 
                }
            ]
        }
    ]
}


