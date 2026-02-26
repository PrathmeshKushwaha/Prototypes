import os
import requests
from dotenv import load_dotenv

load_dotenv()

class HFClient:
    def __init__(self):
        self.api_token = os.getenv("HF_API_TOKEN")
        self.model_id = os.getenv("HF_MODEL")

        if not self.api_token:
            raise ValueError("HF_API_TOKEN not set in environment")
        if not self.model_id:
            raise ValueError("HF_MODEL not set in environment")

        self.api_url = f"https://api-inference.huggingface.co/models/{self.model_id}"
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }

    def generate(self, prompt: str, timeout: int = 60) -> str:
        payload = {
            "inputs": prompt,
            "options": {
                "wait_for_model": True
            }
        }

        response = requests.post(
            self.api_url,
            headers=self.headers,
            json=payload,
            timeout=timeout
        )

        if response.status_code != 200:
            raise RuntimeError(
                f"HF API error {response.status_code}: {response.text}"
            )

        data = response.json()

        # Most text-generation models return this format
        if isinstance(data, list) and "generated_text" in data[0]:
            return data[0]["generated_text"]

        # Fallback (some lightweight models behave differently)
        if isinstance(data, str):
            return data

        raise RuntimeError(f"Unexpected HF response format: {data}")
