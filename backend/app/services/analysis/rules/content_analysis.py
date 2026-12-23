CATEGORY_CONFIG = {
    "urgency": {
        "severity": 3,
        "confidence": 0.70,
        "rule_weight": 10.0,
        "keywords": [
            "act now",
            "act immediately",
            "within 24 hours",
            "final notice",
            "expires today",
            "immediate action required",
        ],
    },
    "financial": {
        "severity": 3,
        "confidence": 0.75,
        "rule_weight": 12.0,
        "keywords": [
            "wire transfer",
            "bank account number",
            "payment details",
            "tax refund",
            "gift card",
            "invoice attached",
        ],
    },
    "credential": {
        "severity": 4,
        "confidence": 0.80,
        "rule_weight": 15.0,
        "keywords": [
            "enter your password",
            "confirm your password",
            "social security number",
            "login credentials",
            "one-time code",
            "verification code",
        ],
    },
}


def _contribution(rule_weight: float, severity: int, confidence: float) -> float:
    """
    Formula: weight x normalized severity x confidence. Severity is
    now on a 1-5 scale (SRS-aligned), normalized by /5 instead of
    /10, keeping the dampener in the same 0.0-1.0 range as before.
    """

    return round(rule_weight * (severity / 5) * confidence, 2)


def analyze_content(body: str | None) -> list[dict]:
    findings = []

    if not body:
        return findings

    normalized_body = body.lower()

    for category, config in CATEGORY_CONFIG.items():
        matched_keywords = [
            keyword
            for keyword in config["keywords"]
            if keyword in normalized_body
        ]

        for keyword in matched_keywords:
            findings.append(
                {
                    "code": f"CONTENT_{category.upper()}_LANGUAGE",
                    "category": f"content_{category}",
                    "severity": config["severity"],
                    "confidence": config["confidence"],
                    "rule_weight": config["rule_weight"],
                    "contribution": _contribution(
                        config["rule_weight"],
                        config["severity"],
                        config["confidence"],
                    ),
                    "evidence_text": (
                        f"Body content contains {category} language: "
                        f"'{keyword}'"
                    ),
                }
            )

    return findings