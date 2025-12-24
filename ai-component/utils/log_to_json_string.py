import json

def log_to_json_string(log_data: dict) -> str:
    return json.dumps(log_data, indent=2, ensure_ascii=False)