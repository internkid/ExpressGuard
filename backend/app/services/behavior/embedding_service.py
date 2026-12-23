from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import numpy as np
import torch
from sentence_transformers import SentenceTransformer
import logging


MAX_TOKENS = 256
DEVICE = "cpu"
logger = logging.getLogger(__name__)
LOCAL_MODEL = (
    Path(__file__).resolve().parents[3]
    / "app"
    / "models"
    / "custom_minilm_v1"
)
MODEL_NAME = (
    str(LOCAL_MODEL)
    if LOCAL_MODEL.is_dir()
    else "all-MiniLM-L6-v2"
)

torch.set_num_threads(4)
_MODEL: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    global _MODEL

    if _MODEL is None:
        _MODEL = SentenceTransformer(MODEL_NAME, device=DEVICE)
        _MODEL.max_seq_length = MAX_TOKENS
        if LOCAL_MODEL.is_dir():
            logger.info("Loaded fine-tuned model from custom_minilm_v1")
        else:
            logger.info(
                "Loaded fallback embedding model: all-MiniLM-L6-v2"
            )

    return _MODEL


def _truncate_text(text: str) -> str:
    tokenizer = get_model().tokenizer
    encoded = tokenizer(
        text,
        add_special_tokens=True,
        truncation=True,
        max_length=MAX_TOKENS,
    )
    return tokenizer.decode(
        encoded["input_ids"],
        skip_special_tokens=True,
    )


def embed_texts(
    texts: Sequence[str],
    *,
    batch_size: int = 32,
    quantized: bool = False,
) -> list[list[float]]:
    if not texts:
        return []

    kwargs: dict[str, object] = {
        "batch_size": batch_size,
        "convert_to_numpy": True,
        "normalize_embeddings": True,
        "show_progress_bar": False,
    }
    if quantized:
        kwargs["precision"] = "int8"

    vectors = get_model().encode(
        [_truncate_text(text) for text in texts],
        **kwargs,
    )
    return np.asarray(vectors, dtype=np.float32).tolist()


def embed_text(
    text: str,
    *,
    quantized: bool = False,
) -> list[float]:
    return embed_texts([text], quantized=quantized)[0]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    vec_a = np.asarray(a, dtype=np.float32)
    vec_b = np.asarray(b, dtype=np.float32)
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return float(np.dot(vec_a, vec_b) / (norm_a * norm_b))
