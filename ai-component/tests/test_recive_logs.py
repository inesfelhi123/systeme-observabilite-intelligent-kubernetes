from utils.extract_logs import extract_logs
from utils.load_logs import load_log
import json

# Example usage with your JSON
json_string = load_log("./logs/log_collector2.json")
data = json.loads(json_string)

logs, log_ids = extract_logs(data)

print("=== Extracted Logs ===")
for log in logs:
    print(json.dumps(log, indent=2))

print("\n=== Log IDs ===")
print(log_ids)
