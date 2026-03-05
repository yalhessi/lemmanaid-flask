from threading import Lock
from typing import Any

try:
    from lemma_exploration.dataset import (
        EOS_TOKEN,
        OUTPUT_TOKEN,
        stringify_input_with_types_no_defs,
    )
except ModuleNotFoundError:
    import sys
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[3]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    from lemma_exploration.dataset import (
        EOS_TOKEN,
        OUTPUT_TOKEN,
        stringify_input_with_types_no_defs,
    )

class ModelService:
    def __init__(
        self,
        *,
        model_name: str,
        base_model_name: str,
        device_map: str = "auto",
        trust_remote_code: bool = False,
        max_seq_length: int = 1024,
        input_truncation_buffer: int = 200,
        max_new_tokens: int = 192,
    ):
        self._model_name = model_name
        self._base_model_name = base_model_name
        self._device_map = device_map
        self._trust_remote_code = trust_remote_code
        self._max_seq_length = max_seq_length
        self._input_truncation_buffer = input_truncation_buffer
        self._max_new_tokens = max_new_tokens
        self._load_lock = Lock()
        self._loaded: dict[str, Any] | None = None

    def _load(self) -> dict[str, Any]:
        if self._loaded is not None:
            return self._loaded

        with self._load_lock:
            if self._loaded is not None:
                return self._loaded

            try:
                import torch
                from peft import PeftModel
                from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
            except ImportError as exc:
                raise RuntimeError(
                    "LLM dependencies are missing. Install `torch`, `transformers`, and `peft`."
                ) from exc

            tokenizer = AutoTokenizer.from_pretrained(
                self._base_model_name,
                padding_side="left",
                trust_remote_code=self._trust_remote_code,
            )
            tokenizer.add_tokens([EOS_TOKEN])
            if tokenizer.pad_token is None:
                tokenizer.pad_token = tokenizer.eos_token

            base_model = AutoModelForCausalLM.from_pretrained(
                self._base_model_name,
                device_map=self._device_map,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                trust_remote_code=self._trust_remote_code,
            )
            base_model.resize_token_embeddings(len(tokenizer))
            model = PeftModel.from_pretrained(
                model=base_model,
                model_id=self._model_name,
                device_map=self._device_map,
            )

            predictor = pipeline(
                "text-generation",
                model=model,
                tokenizer=tokenizer,
                max_length=self._max_seq_length,
                return_full_text=False,
                truncation=True,
            )

            self._loaded = {"model": model, "tokenizer": tokenizer, "predictor": predictor}
            return self._loaded

    def warmup(self) -> None:
        self._load()

    @staticmethod
    def _build_model_input(symbols: list[dict[str, str]]) -> str:
        example = {
            "symbols": [entry["symbol"] for entry in symbols],
            "types": [entry["type"] for entry in symbols],
        }
        return stringify_input_with_types_no_defs(example)

    @staticmethod
    def _truncate_input(model_input: str, tokenizer: Any, max_len: int) -> str:
        tokenized = tokenizer.encode(
            model_input,
            max_length=max_len,
            truncation=True,
            padding=True,
            return_tensors="pt",
        )
        return tokenizer.decode(tokenized[0], skip_special_tokens=False)

    def generate_from_symbols(self, symbols: list[dict[str, str]]) -> dict[str, str]:
        loaded = self._load()
        predictor = loaded["predictor"]
        tokenizer = loaded["tokenizer"]

        model_input = self._build_model_input(symbols)
        truncate_len = max(1, self._max_seq_length - self._input_truncation_buffer)
        truncated_input = self._truncate_input(model_input, tokenizer, truncate_len)
        prompt = truncated_input + OUTPUT_TOKEN

        eos_token_id = [
            tokenizer.eos_token_id,
            tokenizer.convert_tokens_to_ids(EOS_TOKEN),
        ]
        predictions = predictor(
            prompt,
            max_new_tokens=self._max_new_tokens,
            do_sample=False,
            num_return_sequences=1,
            eos_token_id=eos_token_id,
            pad_token_id=tokenizer.eos_token_id,
        )
        generated = predictions[0]["generated_text"] if predictions else ""
        completion = generated.split(EOS_TOKEN)[0].strip()

        return {"prompt": prompt, "completion": completion}
