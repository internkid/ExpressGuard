from sqlalchemy.orm import Session

from backend.app.models.finding import Finding


_SEVERITY_RESCALE = {
    "SUSPICIOUS_SENDER_PATTERN": 1,
    "SUSPICIOUS_SENDER_DOMAIN": 2,
    "INVALID_SENDER": 3,
    "SUSPICIOUS_SUBJECT": 2,
    "SUSPICIOUS_URL": 3,
    "DANGEROUS_ATTACHMENT": 5,
    "DOUBLE_EXTENSION": 4,
    "ACTIVE_CONTENT": 4,
    "AUTH_HEADERS_MISSING": 2,
    "SPF_FAIL": 4,
    "SPF_SOFTFAIL": 3,
    "SPF_MISSING": 1,
    "DKIM_FAIL": 4,
    "DKIM_MISSING": 1,
    "DMARC_FAIL": 4,
    "DMARC_MISSING": 1,
    "OBFUSCATED_URL": 3,
    "LOOKALIKE_DOMAIN": 4,
    "SENDER_LOOKALIKE_DOMAIN": 5,
    "REPLY_TO_DOMAIN_MISMATCH": 4,
    "RETURN_PATH_DOMAIN_MISMATCH": 4,
}

_CONTENT_RESCALE = {
    "CONTENT_URGENCY_LANGUAGE": {
        "severity": 3, "confidence": 0.70, "rule_weight": 10.0,
    },
    "CONTENT_FINANCIAL_LANGUAGE": {
        "severity": 3, "confidence": 0.75, "rule_weight": 12.0,
    },
    "CONTENT_CREDENTIAL_LANGUAGE": {
        "severity": 4, "confidence": 0.80, "rule_weight": 15.0,
    },
}


def backfill_findings_v1_8(db: Session) -> int:
    """
    Rescales severity (1-10 -> 1-5) on every existing Finding row.
    Content-analysis findings also get their contribution recomputed
    under the new /5 normalizer, since their contribution is
    derived from severity. All other rules keep their existing
    contribution untouched - only their displayed severity changes.
    """

    updated = 0

    findings = db.query(Finding).all()

    for finding in findings:
        if finding.code in _CONTENT_RESCALE:
            config = _CONTENT_RESCALE[finding.code]
            finding.severity = config["severity"]
            finding.contribution = round(
                config["rule_weight"]
                * (config["severity"] / 5)
                * config["confidence"],
                2,
            )
            updated += 1

        elif finding.code in _SEVERITY_RESCALE:
            finding.severity = _SEVERITY_RESCALE[finding.code]
            updated += 1

    db.commit()

    return updated