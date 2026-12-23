from __future__ import annotations

import random
from collections import defaultdict
from email.utils import parseaddr
from pathlib import Path

import torch
from datasets import Dataset
from sentence_transformers import SentenceTransformer
from sentence_transformers import SentenceTransformerTrainer
from sentence_transformers import SentenceTransformerTrainingArguments

try:
    from sentence_transformers.sentence_transformer.losses import TripletLoss
except ImportError:
    from sentence_transformers.losses import TripletLoss

from backend.app.core.database import SessionLocal
from backend.app.models.email_metadata import EmailMetadata


BASE_MODEL = "all-MiniLM-L6-v2"
MAX_TEXT_CHARS = 12_000
OUTPUT_DIR = Path("backend/app/models/custom_minilm_v1")

def load_samples() -> dict[str, list[str]]:
    samples: dict[str, list[str]] = defaultdict(list)

    with SessionLocal() as db:
        rows = (
            db.query(
                EmailMetadata.body_text,
                EmailMetadata.from_addr,
            )
            .filter(EmailMetadata.body_text.isnot(None))
            .all()
        )

    for body_text, sender_email in rows:
        text = body_text.strip()[:MAX_TEXT_CHARS] if body_text else ""
        sender = parseaddr(sender_email or "")[1].strip().lower()
        if not text or not sender or "@" not in sender:
            continue
        samples[sender].append(text)

    return samples


def make_pairs(samples: dict[str, list[str]]) -> list[dict[str, str]]:
    groups = [messages for messages in samples.values() if len(messages) >= 2]
    if len(groups) < 2:
        return []

    pairs: list[dict[str, str]] = []
    for group_index, messages in enumerate(groups):
        negatives = [
            message
            for index, group in enumerate(groups)
            if index != group_index
            for message in group
        ]
        shuffled = list(messages)
        random.Random(42 + group_index).shuffle(shuffled)
        for pair_index in range(len(shuffled) - 1):
            pairs.append(
                {
                    "anchor": shuffled[pair_index],
                    "positive": shuffled[pair_index + 1],
                    "negative": negatives[pair_index % len(negatives)],
                }
            )
    return pairs


def train() -> None:
    samples = load_samples()
    pairs = make_pairs(samples)
    if not pairs:
        raise RuntimeError(
            "At least two emails from each of two senders are required."
        )
    while len(pairs) < 2:
        pairs.append(pairs[0].copy())
    random.Random(42).shuffle(pairs)

    train_dataset = Dataset.from_list(pairs)
    model = SentenceTransformer(BASE_MODEL, device="cpu")
    model.max_seq_length = 256
    loss = TripletLoss(model)

    arguments = SentenceTransformerTrainingArguments(
        output_dir="backend/app/models/custom_minilm_v1",
        num_train_epochs=3,
        per_device_train_batch_size=16,
        learning_rate=2e-5,
        logging_steps=10,
        save_strategy="epoch",
        warmup_steps=10,
        use_cpu=True,
        dataloader_num_workers=0,
        report_to="none",
    )

    trainer = SentenceTransformerTrainer(
        model=model,
        args=arguments,
        train_dataset=train_dataset,
        loss=loss,
    )
    trainer.train()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    model.save(str(OUTPUT_DIR))
    print(f"Saved fine-tuned model to {OUTPUT_DIR}")


if __name__ == "__main__":
    torch.set_num_threads(4)
    train()
