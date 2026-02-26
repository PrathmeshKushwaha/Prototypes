import logging
import time
from functools import lru_cache
from datetime import datetime

from huggingface_hub import InferenceClient
from transformers import AutoTokenizer
from transformers import GPT2TokenizerFast

from database import log_transaction


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SLMTracker:
    def __init__(self, hf_token: str):
        self.client = InferenceClient(token=hf_token)
        self.fallback_tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")

    @lru_cache(maxsize=32)
    def _load_tokenizer(self, model_id: str):
        try:
            logger.info(f"Loading tokenizer for {model_id}")
            return AutoTokenizer.from_pretrained(model_id)
        except Exception:
            logger.warning(
                f"No public tokenizer for {model_id}. Falling back to GPT2 tokenizer."
            )
            return self.fallback_tokenizer

    def count_tokens(self, model_id: str, text: str) -> int:
        tokenizer = self._load_tokenizer(model_id)
        return len(tokenizer.encode(text))

    def query_slm(self, model_id: str, prompt: str, max_tokens: int = 200):
        logger.info(f"Querying model: {model_id}")

        prompt_tokens = self.count_tokens(model_id, prompt)

        # Retry logic for 503 (model loading)
        retries = 3
        for attempt in range(retries):
            try:
                response = self.client.text_generation(
                    model=model_id,
                    prompt=prompt,
                    max_new_tokens=max_tokens,
                )
                break
            except Exception as e:
                if "503" in str(e) and attempt < retries - 1:
                    logger.warning("Model loading. Retrying in 5 seconds...")
                    time.sleep(5)
                else:
                    raise e

        completion_text = response
        completion_tokens = self.count_tokens(model_id, completion_text)

        total_tokens = prompt_tokens + completion_tokens

        log_transaction(
            model_id=model_id,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
        )

        logger.info(
            f"Prompt: {prompt_tokens} | Completion: {completion_tokens} | Total: {total_tokens}"
        )

        return {
            "model_id": model_id,
            "response": completion_text,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
        }   