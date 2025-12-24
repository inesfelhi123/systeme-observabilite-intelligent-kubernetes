import json
from utils.load_logs import load_log
from utils.enrich_logs_with_ai import enrich_logs_with_ai  # Remplace 'your_module' par le nom de ton fichier

# Load logs from file
json_string = load_log("./logs/log_collector2.json")
data = json.loads(json_string)

# Call the function with the loaded JSON data and force OpenRouter
ai_enriched_json_str = enrich_logs_with_ai(data, tool_name="openrouter")

# Print the AI-enriched JSON
print("=== AI Enriched Logs JSON ===")
print(ai_enriched_json_str)

# Optionally, parse back to dict to inspect
ai_enriched_dict = json.loads(ai_enriched_json_str)
print("\nNumber of enriched log records:", len(ai_enriched_dict["resourceLogs"][0]["scopeLogs"][0]["logRecords"]))
