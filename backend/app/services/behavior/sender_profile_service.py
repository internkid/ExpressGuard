from __future__ import annotations

import json
from email.utils import parseaddr
from itertools import combinations
from collections import defaultdict

from sqlalchemy.orm import Session

from backend.app.models.analysis import Analysis
from backend.app.models.email_metadata import EmailMetadata
from backend.app.models.sender_profile import SenderProfile
from backend.app.services.behavior.embedding_service import (
    cosine_similarity,
    embed_text,
)


MIN_OBSERVATIONS_BEFORE_SCORING = 8
BASE_DEVIATION_THRESHOLD = 0.75


def _update_centroid(
    existing_centroid: list[float] | None,
    existing_count: int,
    new_vector: list[float],
) -> list[float]:
    if not existing_centroid or existing_count <= 0:
        return new_vector

    alpha = min(0.35, max(0.05, 2.0 / (existing_count + 1)))
    return [
        (1.0 - alpha) * old_dim + alpha * new_dim
        for old_dim, new_dim in zip(existing_centroid, new_vector)
    ]


def _deviation_threshold(observation_count: int) -> float:
    confidence = min(1.0, observation_count / 32.0)
    return BASE_DEVIATION_THRESHOLD + 0.10 * (1.0 - confidence)


def evaluate_sender_behavior(
    db: Session,
    user_id: int,
    sender_email: str | None,
    body_text: str | None,
) -> dict | None:
    if not sender_email or not body_text or not body_text.strip():
        return None

    clean_email = parseaddr(sender_email)[1].strip().lower()
    if not clean_email or "@" not in clean_email:
        return None

    profile = (
        db.query(SenderProfile)
        .filter(
            SenderProfile.user_id == user_id,
            SenderProfile.sender_email == clean_email,
        )
        .first()
    )
    new_vector = embed_text(body_text)

    if profile is None:
        db.add(
            SenderProfile(
                user_id=user_id,
                sender_email=clean_email,
                observation_count=1,
                centroid_vector=new_vector,
            )
        )
        return None

    finding = None
    count = profile.observation_count
    if count >= MIN_OBSERVATIONS_BEFORE_SCORING and profile.centroid_vector:
        similarity = cosine_similarity(profile.centroid_vector, new_vector)
        threshold = _deviation_threshold(count)
        if similarity < threshold:
            deviation = max(0.0, threshold - similarity) / threshold
            finding = {
                "code": "BEHAVIORAL_DEVIATION",
                "category": "behavior",
                "severity": 3,
                "confidence": round(min(1.0, deviation + 0.5), 2),
                "rule_weight": 15.0,
                "contribution": round(15.0 * deviation, 2),
                "evidence_text": (
                    f"This email's writing style diverges from "
                    f"{clean_email}'s established pattern "
                    f"(similarity {similarity:.2f}, threshold "
                    f"{threshold:.2f}, based on {count} prior emails)."
                ),
            }

    profile.centroid_vector = _update_centroid(
        profile.centroid_vector,
        count,
        new_vector,
    )
    profile.observation_count = count + 1
    return finding


def export_fine_tuning_pairs(db: Session) -> str:
    """Return same-author triplets as newline-delimited JSON."""
    samples: dict[str, list[str]] = defaultdict(list)
    rows = (
        db.query(EmailMetadata.body_text, EmailMetadata.from_addr)
        .join(Analysis, Analysis.id == EmailMetadata.analysis_id)
        .filter(EmailMetadata.body_text.isnot(None))
        .order_by(Analysis.created_at.asc())
        .all()
    )

    for body_text, sender_email in rows:
        clean_email = parseaddr(sender_email or "")[1].strip().lower()
        if (
            not body_text
            or not body_text.strip()
            or not clean_email
            or "@" not in clean_email
        ):
            continue

        samples[clean_email].append(body_text.strip())

    pairs: list[str] = []
    groups = [
        (sender, messages)
        for sender, messages in samples.items()
        if len(messages) >= 2
    ]

    for group_index, (sender, messages) in enumerate(groups):
        other_groups = [
            group
            for index, group in enumerate(groups)
            if index != group_index
        ]
        if not other_groups:
            continue

        negative_messages = [
            message
            for _, group_messages in other_groups
            for message in group_messages
        ]

        for pair_index, (anchor, positive) in enumerate(
            combinations(messages, 2)
        ):
            negative = negative_messages[pair_index % len(negative_messages)]
            pairs.append(
                json.dumps(
                    {
                        "anchor": anchor,
                        "positive": positive,
                        "negative": negative,
                        "sender": sender,
                    },
                    ensure_ascii=False,
                )
            )
    return "\n".join(pairs) + "\n"
