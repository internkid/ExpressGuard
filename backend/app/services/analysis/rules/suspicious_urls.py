import re


URL_PATTERN = re.compile(
    r"https?://[^\s<>\"]+",
    re.IGNORECASE
)


SUSPICIOUS_URL_KEYWORDS = [
    "login",
    "verify",
    "secure",
    "account",
    "password",
    "update",
    "confirm",
]


def _keyword_finding(url: str) -> dict | None:
    normalized_url = url.lower()

    suspicious_matches = [
        keyword
        for keyword in SUSPICIOUS_URL_KEYWORDS
        if keyword in normalized_url
    ]

    if not suspicious_matches:
        return None

    return {
        "code": "SUSPICIOUS_URL",
        "category": "url",
        "severity": 3,
        "confidence": 0.80,
        "rule_weight": 12.0,
        "contribution": 12.0,
        "evidence_text": (
            f"Potentially suspicious URL detected: {url}"
        ),
    }


def analyze_urls(body: str | None) -> list[dict]:
    """
    Extracts URLs from a full body of text via regex, then checks
    each for suspicious keywords. Used when scanning raw body text.
    """

    findings = []

    if not body:
        return findings

    for url in URL_PATTERN.findall(body):
        finding = _keyword_finding(url)

        if finding:
            findings.append(finding)

    return findings


def analyze_single_url(url: str) -> list[dict]:
    """
    Checks one already-extracted URL for suspicious keywords directly,
    without re-running regex extraction on it.
    """

    if not url:
        return []

    finding = _keyword_finding(url)

    return [finding] if finding else []