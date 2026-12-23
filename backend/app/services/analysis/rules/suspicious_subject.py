SUSPICIOUS_KEYWORDS = [
    "urgent",
    "immediate action",
    "verify your account",
    "account suspended",
    "password expired",
    "unusual activity",
    "confirm your identity",
    "payment failed",
    "limited time",
    "click here immediately",
]


def analyze_subject(subject: str | None) -> list[dict]:
    """
    Analyze an email subject for common social-engineering language.
    """

    findings = []

    if not subject:
        return findings

    normalized_subject = subject.lower()

    for keyword in SUSPICIOUS_KEYWORDS:

        if keyword in normalized_subject:

            findings.append(
                {
                    "code": "SUSPICIOUS_SUBJECT",
                    "category": "social_engineering",
                    "severity": 2,
                    "confidence": 0.85,
                    "rule_weight": 8.0,
                    "contribution": 8.0,
                    "evidence_text": (
                        f"Suspicious keyword detected in subject: "
                        f"'{keyword}'"
                    ),
                }
            )

    return findings