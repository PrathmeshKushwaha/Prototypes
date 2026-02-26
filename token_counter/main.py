import os
from dotenv import load_dotenv

from tracker import SLMTracker
from database import init_db


load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")

if not HF_TOKEN:
    raise ValueError("HF_TOKEN not found in environment variables")

init_db()

tracker = SLMTracker(hf_token=HF_TOKEN)

# List your models here
MODELS = [
    "mistralai/Mistral-7B-Instruct-v0.2",
    "google/gemma-2b",
    "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    "meta-llama/Llama-3.2-1B-Instruct"
]

prompt = "Explain why token tracking is important in LLM applications."

for model_id in MODELS:
    try:
        result = tracker.query_slm(model_id, prompt)
        print("\n---")
        print(f"Model: {model_id}")
        print(f"Total Tokens: {result['total_tokens']}")
        print(f"Response:\n{result['response']}")
    except Exception as e:
        print(f"Error querying {model_id}: {e}")