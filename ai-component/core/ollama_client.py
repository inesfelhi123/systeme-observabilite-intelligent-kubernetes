import ollama
from threading import Lock

class OllamaClient:
    """
    Singleton class to interact with the LLaMA model via Ollama.
    Ensures the model is loaded only once and provides a method
    to generate responses from prompts.
    """
    _instance = None
    _lock = Lock()

    def __new__(cls, model_name: str = "llama3.1"):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
        return cls._instance

    def __init__(self, model_name: str = "llama3.1"):
        if self._initialized:
            return
        self.client = ollama.Client()
        self.model_name = model_name
        self._initialized = True

    def generate(self, prompt: str ) -> str:
        """
        Generate a response from the model using a given prompt.

        :param prompt: Input text to analyze or complete.
        :param max_tokens: Maximum number of tokens for the response.
        :return: Generated text from the model.
        """
        try:
            response = self.client.generate(
                model=self.model_name,
                prompt=prompt,
            )
            return response.response
        except Exception as e:
            print(f"[ERROR] Failed to generate response: {e}")
            return ""
