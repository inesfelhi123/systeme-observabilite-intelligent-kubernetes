import json
from utils.extract_logs import extract_logs
from utils.log_to_json_string import log_to_json_string
from core.generate_doc import generate_documentation
from utils.generate_log_record import generate_log_record, ai_logs_template


def enrich_logs_with_ai(json_data: dict, tool_name: str = "openrouter") -> str:
    """
    Enrich logs from a given JSON dictionary using AI and return a JSON string.

    Args:
        json_data (dict): A Python dictionary representing the logs (parsed JSON).
        tool_name (str, optional): AI tool to use: "ollama" or "openrouter".
                                   Defaults to "openrouter".

    Returns:
        str: JSON string containing the AI-enriched logs.

    Raises:
        ValueError: If json_data is not a dictionary.
    """
    if not isinstance(json_data, dict):
        raise ValueError("❌ json_data must be a dictionary (already parsed JSON).")

    # Extract logs and their unique IDs
    logs, log_ids = extract_logs(json_data)

    # Process each log and enrich with AI-generated message, root cause, and suggestion
    for log, log_id in zip(logs, log_ids):
        log_str = log_to_json_string(log)

        # Generate AI documentation using the specified tool (default = OpenRouter)
        response = generate_documentation(
            log_content=log_str,
            prompt_file="./prompts/prompt_final.prompt",
            tool_name=tool_name
        )

        try:
            # Expect AI to return a JSON with "message", "root_cause", and "suggestion"
            result = json.loads(response)
        except json.JSONDecodeError:
            print(f"⚠️ Invalid AI response for log: {log_str} response: {response}")
            continue

        # Append enriched log to the AI logs template
        ai_logs_template["resourceLogs"][0]["scopeLogs"][0]["logRecords"].append(
            generate_log_record(
                message=result.get("message", ""),
                log_id=log_id,
                root_cause=result.get("root_cause", ""),
                suggestion=result.get("suggestion", "")
            )
        )

    # Return the final AI-enriched logs as a formatted JSON string
    return json.dumps(ai_logs_template, indent=2)
