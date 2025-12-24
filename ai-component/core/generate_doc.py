from core.ollama_client import OllamaClient
from core.openrouter_client import OpenRouterClient
from utils.load_prompt import load_prompt


def generate_documentation(
    log_content: str,
    prompt_file: str = "./prompts/prompt_final.prompt",
    tool_name: str = "ollama"
) -> str:
    """
    Generate documentation from log content using the specified AI tool.

    Args:
        log_content (str): The logs or text to include in the documentation.
        prompt_file (str, optional): Path to the prompt template file.
                                      Defaults to "./prompts/prompt_final.prompt".
        tool_name (str, optional): Which tool to use: "ollama" or "openrouter".
                                   Defaults to "ollama".

    Returns:
        str: The generated documentation.
    
    Raises:
        ValueError: If an unknown tool_name is provided.
    """
    # Load prompt template
    prompt_template = load_prompt(prompt_file)

    # Replace placeholder with log content
    final_prompt = prompt_template.replace("{{LOG_CONTENT}}", str(log_content))

    # Select AI tool
    tool_name = tool_name.lower()
    if tool_name == "ollama":
        client = OllamaClient()
        return client.generate(final_prompt)
    elif tool_name == "openrouter":
        client = OpenRouterClient()
        return client.generate(final_prompt)
    else:
        raise ValueError(f"Unknown tool_name: '{tool_name}'. Use 'ollama' or 'openrouter'.")
