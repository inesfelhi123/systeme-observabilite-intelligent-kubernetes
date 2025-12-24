import json
from utils.extract_logs import extract_logs
from utils.load_logs import load_log
from utils.log_to_json_string import log_to_json_string
from core.generate_doc import generate_documentation
from utils.generate_log_record import generate_log_record, ai_logs_template

def ai_only_logs():
    # Charger le fichier de logs réel
    json_string = load_log("./logs/log_collector.json")
    data = json.loads(json_string)

    # Extraire les logs et leurs IDs
    logs, log_ids = extract_logs(data)


    # Pour chaque log extrait, générer le message AI avec root_cause et suggestion
    for log, log_id in zip(logs, log_ids):
        log_str = log_to_json_string(log)
        response = generate_documentation(log_str, "./prompts/prompt_final2.prompt")

        try:
            # On attend que l'IA renvoie un JSON avec message, root_cause, suggestion
            result = json.loads(response)
        except json.JSONDecodeError:
            print(f"⚠️ Réponse AI invalide pour log : {log_str}")
            continue

        # Ajouter chaque log analysé par l'IA au template
        ai_logs_template["resourceLogs"][0]["scopeLogs"][0]["logRecords"].append(
            generate_log_record(
                message=result.get("message", ""),
                log_id=log_id,  
                root_cause=result.get("root_cause", ""),
                suggestion=result.get("suggestion", "")
            )
        )

    print("\n=== AI Logs Template final (IA only) ===")
    print(json.dumps(ai_logs_template, indent=2))

if __name__ == "__main__":
    ai_only_logs()
