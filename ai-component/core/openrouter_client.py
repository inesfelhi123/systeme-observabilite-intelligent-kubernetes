"""
Simple client to interact with OpenRouter (DeepSeek).
"""

import json  
import requests  
from config.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, MODEL_NAME  


class OpenRouterClient:
    """
    Client to interact with the OpenRouter API.
    """

    def __init__(self, api_key: str = OPENROUTER_API_KEY,
                 base_url: str = OPENROUTER_BASE_URL,
                 model_name: str = MODEL_NAME):
        self.api_key = api_key
        self.base_url = base_url
        self.model_name = model_name

    def generate(self, prompt: str) -> str:
        """
        Generates a response from the prompt via OpenRouter.

        :param prompt: Text to analyze or complete.
        :return: Generated text from the model.
        """
        try:
            url = f"{self.base_url}/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.model_name,
                "messages": [{"role": "user", "content": prompt}]
            }

            response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=10)
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]

            return f"[ERROR] API returned {response.status_code}: {response.text}"
        except requests.RequestException as e:
            return f"[ERROR] Exception: {str(e)}"
