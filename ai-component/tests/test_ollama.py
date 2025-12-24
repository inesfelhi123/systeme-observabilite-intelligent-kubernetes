from core.ollama_client import OllamaClient
from utils.load_logs import load_log
from utils.log_to_json_string import log_to_json_string
from core.generate_doc import generate_documentation
def test_generate_response():
    log = load_log("./logs/exmple2.json")
    log_final = log_to_json_string(log)

    # Build the prompt
    response = generate_documentation ( log_final ,"./prompts/prompt_final2.prompt") 

    print("==== Test Result ====")
    print(response)


if __name__ == "__main__":
    test_generate_response()
