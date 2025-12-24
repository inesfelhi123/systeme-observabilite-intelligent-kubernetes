from core.ollama_client import OllamaClient
from utils.load_logs import load_log
from utils.load_prompt import load_prompt

def generate_documentation(logfile: str, prompt_file: str = "./prompts/prompt_log.prompt") -> str:
    """
    Generate documentation based on a log file using Ollama and a predefined prompt.

    :param logfile: Path to the log file (JSON or text).
    :param prompt_file: Path to the prompt template file.
    :return: AI-generated analysis.
    """
    # Load prompt template
    prompt_template = load_prompt(prompt_file)

    # Load log content
    log_content = load_log(logfile)

    # Replace placeholder in prompt
    final_prompt = prompt_template.replace("{{LOG_CONTENT}}", str(log_content))

    # Use OllamaClient (singleton)
    client = OllamaClient()
    response = client.generate(final_prompt)

    return response


if __name__ == "__main__":
    result = generate_documentation("./logs/exemple_logs.json")
    print("==== Documentation Result ====")
    print(result)
