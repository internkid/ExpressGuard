from typing import Iterable


def calculate_risk_score(contributions: Iterable[float]) -> float:
    """
    Calculate a deterministic risk score between 0 and 100.

    The same contributions will always produce the same result.
    """

    total = sum(contributions)

    return round(min(max(total, 0.0), 100.0), 2)


def determine_verdict(score: float) -> str:
    """
    Convert a risk score into a security verdict.
    """

    if score >= 80:
        return "malicious"

    if score >= 50:
        return "suspicious"

    if score >= 20:
        return "warning"

    return "safe"