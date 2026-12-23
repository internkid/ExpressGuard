import re
from email.utils import parseaddr


def analyze_sender(sender: str | None) -> list[dict]:

    findings = []

    if not sender:
        return findings

    _, clean_address = parseaddr(sender)

    if "@" not in clean_address:

        findings.append(
            {
                "code": "INVALID_SENDER",
                "category": "sender",
                "severity": 3,
                "confidence": 0.95,
                "rule_weight": 15.0,
                "contribution": 15.0,
                "evidence_text": (
                    "Sender address does not appear to be valid."
                ),
            }
        )

        return findings

    local_part, domain = clean_address.rsplit("@", 1)

    suspicious_pattern = re.search(
        r"\d{4,}",
        local_part
    )

    if suspicious_pattern:

        findings.append(
            {
                "code": "SUSPICIOUS_SENDER_PATTERN",
                "category": "sender",
                "severity": 1,
                "confidence": 0.60,
                "rule_weight": 5.0,
                "contribution": 5.0,
                "evidence_text": (
                    "Sender local-part contains an unusual "
                    "numeric pattern."
                ),
            }
        )

    if len(domain.split(".")) < 2:

        findings.append(
            {
                "code": "SUSPICIOUS_SENDER_DOMAIN",
                "category": "sender",
                "severity": 2,
                "confidence": 0.70,
                "rule_weight": 8.0,
                "contribution": 8.0,
                "evidence_text": (
                    "Sender domain does not appear to contain "
                    "a normal domain structure."
                ),
            }
        )

    return findings