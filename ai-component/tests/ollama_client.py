import os
import json
import requests

class OllamaClient:
    def __init__(self, base_url=None, model="llama3.1"):
        # Use the provided base URL or fallback to the environment variable,
        # defaulting to local Ollama server if none is set
        self.base = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        # Default model is now llama3.1
        self.model = model

    def generate_completion(self, prompt: str) -> str:
        # API endpoint for text generation
        url = f"{self.base}/api/generate"
        
        # Request payload for Ollama API
        payload = {"model": self.model, "prompt": prompt, "stream": False}
        
        # Send POST request to Ollama server
        resp = requests.post(
            url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
        )
        
        # Raise an exception if HTTP request failed
        resp.raise_for_status()
        
        # Parse response JSON
        data = resp.json()
        
        # Extract response depending on Ollama API format
        if "response" in data:
            return data["response"]
        if "choices" in data:
            return data["choices"][0]["text"]
        
        # If no known response structure, raise error
        raise RuntimeError(f"Unexpected response format: {data}")
