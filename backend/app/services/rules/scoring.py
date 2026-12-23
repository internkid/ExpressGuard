import math

from backend.app.services.rules.rule_engine import RuleResult


MAX_SCORE = 100
COMPRESSION_K = 60.0


def calculate_score(
    findings: list[RuleResult],
) -> int:
    """
    Calculate deterministic risk score.

    Raw contributions are summed uncapped, then compressed into
    the 0-100 range with an asymptotic curve so that high-severity
    emails remain distinguishable instead of all clipping to 100.
    """

    raw_total = sum(
        max(0.0, finding.contribution)
        for finding in findings
    )

    if raw_total <= 0:
        return 0

    compressed = MAX_SCORE * (1 - math.exp(-raw_total / COMPRESSION_K))

    return min(round(compressed), MAX_SCORE)


def get_risk_band(score: int) -> str:
    """
    Convert a 0-100 score into the Express-Guard risk band,
    per SRS: Low 0-20, Guarded 21-40, Medium 41-60,
    High 61-80, Critical 81-100.
    """

    normalized_score = max(
        0,
        min(int(score), MAX_SCORE),
    )

    if normalized_score >= 81:
        return "Critical"

    if normalized_score >= 61:
        return "High"

    if normalized_score >= 41:
        return "Medium"

    if normalized_score >= 21:
        return "Guarded"

    return "Low"