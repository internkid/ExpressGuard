import re

_MECHANISMS = ("spf", "dkim", "dmarc")

_RESULT_PATTERN = {
    mechanism: re.compile(rf"\b{mechanism}=(\w+)", re.IGNORECASE)
    for mechanism in _MECHANISMS
}

_SEVERITY = {
    "spf": {"fail": 4, "softfail": 3, "missing": 1},
    "dkim": {"fail": 4, "missing": 1},
    "dmarc": {"fail": 4, "missing": 1},
}

_WEIGHT = {
    "spf": {"fail": 18.0, "softfail": 10.0, "missing": 5.0},
    "dkim": {"fail": 18.0, "missing": 5.0},
    "dmarc": {"fail": 22.0, "missing": 5.0},
}


def _worst_result(auth_headers: list[str], mechanism: str) -> str | None:
    pattern = _RESULT_PATTERN[mechanism]
    results = []

    for header in auth_headers:
        results.extend(match.lower() for match in pattern.findall(header))

    if not results:
        return None

    for bad in ("fail", "softfail", "permerror", "temperror"):
        if bad in results:
            return bad

    if "pass" in results:
        return "pass"

    return results[0]


def analyze_auth(auth_headers: list[str] | None) -> list[dict]:
    findings = []

    if not auth_headers:
        findings.append(
            {
                "code": "AUTH_HEADERS_MISSING",
                "category": "authentication",
                "severity": 2,
                "confidence": 0.6,
                "rule_weight": 8.0,
                "contribution": 8.0,
                "evidence_text": (
                    "No Authentication-Results header present; "
                    "SPF/DKIM/DMARC outcome cannot be verified."
                ),
            }
        )
        return findings

    for mechanism in _MECHANISMS:
        result = _worst_result(auth_headers, mechanism)

        if result is None:
            findings.append(
                {
                    "code": f"{mechanism.upper()}_MISSING",
                    "category": "authentication",
                    "severity": _SEVERITY[mechanism]["missing"],
                    "confidence": 0.5,
                    "rule_weight": _WEIGHT[mechanism]["missing"],
                    "contribution": _WEIGHT[mechanism]["missing"],
                    "evidence_text": (
                        f"{mechanism.upper()} result not present in "
                        "Authentication-Results header."
                    ),
                }
            )
            continue

        if result in ("fail", "permerror", "temperror"):
            findings.append(
                {
                    "code": f"{mechanism.upper()}_FAIL",
                    "category": "authentication",
                    "severity": _SEVERITY[mechanism].get("fail", 4),
                    "confidence": 0.9,
                    "rule_weight": _WEIGHT[mechanism].get("fail", 18.0),
                    "contribution": _WEIGHT[mechanism].get("fail", 18.0),
                    "evidence_text": (
                        f"{mechanism.upper()} check reported '{result}'."
                    ),
                }
            )
        elif result == "softfail" and mechanism == "spf":
            findings.append(
                {
                    "code": "SPF_SOFTFAIL",
                    "category": "authentication",
                    "severity": _SEVERITY["spf"]["softfail"],
                    "confidence": 0.7,
                    "rule_weight": _WEIGHT["spf"]["softfail"],
                    "contribution": _WEIGHT["spf"]["softfail"],
                    "evidence_text": "SPF check reported 'softfail'.",
                }
            )

    return findings