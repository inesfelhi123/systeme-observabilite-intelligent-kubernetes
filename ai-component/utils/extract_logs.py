def extract_logs(data):
    logs = []
    log_ids = []

    for resource_log in data.get("resourceLogs", []):
        for scope_log in resource_log.get("scopeLogs", []):
            for log_record in scope_log.get("logRecords", []):
                # Commence par copier tous les champs "de base" du log_record
                log_entry = {
                    "observedTimeUnixNano": log_record.get("observedTimeUnixNano", ""),
                    "timeUnixNano": log_record.get("timeUnixNano", ""),
                    "traceId": log_record.get("traceId", ""),
                    "spanId": log_record.get("spanId", ""),
                    "flags": log_record.get("flags", ""),
                    "severityText": log_record.get("severityText", ""),
                    "severityNumber": log_record.get("severityNumber", ""),
                    "body": log_record.get("body", {}).get("stringValue", "")
                }

                # Ajoute dynamiquement tous les attributs trouvés
                for attr in log_record.get("attributes", []):
                    value = next(iter(attr["value"].values()))
                    log_entry[attr["key"]] = value

                    # Si l'attribut est log_id, le stocke aussi dans log_ids
                    if attr["key"] == "log_id":
                        log_ids.append(value)

                logs.append(log_entry)

    return logs, log_ids
