from dataclasses import dataclass


from backend.app.services.analysis.rules.attachment_risk import (
    analyze_attachments,
)
from backend.app.services.analysis.rules.sender_checks import (
    analyze_sender,
)
from backend.app.services.analysis.rules.suspicious_subject import (
    analyze_subject,
)
from backend.app.services.analysis.rules.suspicious_urls import (
    analyze_single_url,
)
from backend.app.services.analysis.rules.auth_headers import (
    analyze_auth,
)
from backend.app.services.analysis.rules.url_intelligence import (
    analyze_url_intelligence,
    analyze_sender_domain_lookalike,
)
from backend.app.services.analysis.rules.content_analysis import (
    analyze_content,
)

from backend.app.services.rules.version import RULESET_VERSION  # noqa: F401


@dataclass(frozen=True)
class RuleResult:
    code: str
    category: str
    severity: int
    confidence: float
    rule_weight: float
    contribution: float
    evidence_text: str

    @property
    def score(self) -> int:
        return round(self.contribution)


@dataclass(frozen=True)
class RuleFailure:
    rule_name: str
    error_text: str


def _convert_legacy_finding(
    finding: dict,
) -> RuleResult:
    rule_weight = float(
        finding.get(
            "rule_weight",
            finding.get("score", 0),
        )
    )

    contribution = float(
        finding.get(
            "contribution",
            rule_weight,
        )
    )

    severity_value = finding.get("severity", 0)

    if isinstance(severity_value, str):
        severity_map = {
            "low": 3,
            "medium": 5,
            "high": 7,
            "critical": 10,
        }
        severity = severity_map.get(
            severity_value.lower(),
            0,
        )
    else:
        severity = int(severity_value)

    return RuleResult(
        code=str(
            finding.get(
                "code",
                "UNKNOWN_RULE",
            )
        ),
        category=str(
            finding.get(
                "category",
                "unknown",
            )
        ),
        severity=severity,
        confidence=float(
            finding.get(
                "confidence",
                1.0,
            )
        ),
        rule_weight=rule_weight,
        contribution=contribution,
        evidence_text=str(
            finding.get(
                "evidence_text",
                finding.get(
                    "description",
                    "Rule matched.",
                ),
            )
        ),
    )


def _safe_rule(
    rule_name: str,
    rule_callable,
    *args,
) -> tuple[list[RuleResult], RuleFailure | None]:
    """
    Execute one rule safely.

    A failure in one rule must not terminate the complete analysis
    pipeline. Failures are returned separately from findings so they
    can be routed to the audit trail instead of polluting the
    threat-detection findings table.
    """

    try:
        results = rule_callable(*args)

        if not results:
            return ([], None)

        return (
            [
                result
                if isinstance(result, RuleResult)
                else _convert_legacy_finding(result)
                for result in results
            ],
            None,
        )

    except Exception as exc:
        return (
            [],
            RuleFailure(
                rule_name=rule_name,
                error_text=f"{type(exc).__name__}: {exc}",
            ),
        )


def evaluate_sender_rules(
    metadata: dict,
) -> tuple[list[RuleResult], RuleFailure | None]:
    sender = metadata.get("from_addr")

    return _safe_rule(
        "sender_checks",
        analyze_sender,
        sender,
    )


def evaluate_subject_rules(
    metadata: dict,
) -> tuple[list[RuleResult], RuleFailure | None]:
    subject = metadata.get("subject")

    return _safe_rule(
        "suspicious_subject",
        analyze_subject,
        subject,
    )


def evaluate_url_rules(
    parsed_email: dict,
) -> tuple[list[RuleResult], RuleFailure | None]:
    urls = parsed_email.get("urls", [])

    return _safe_rule(
        "suspicious_urls",
        lambda items: [
            item
            for url_data in items
            for item in analyze_single_url(
                url_data.get("url", "")
            )
        ],
        urls,
    )


def evaluate_attachment_rules(
    attachments: list[dict],
) -> tuple[list[RuleResult], RuleFailure | None]:
    return _safe_rule(
        "attachment_risk",
        analyze_attachments,
        attachments,
    )


def evaluate_header_rules(
    metadata: dict,
) -> tuple[list[RuleResult], RuleFailure | None]:
    from_addr = metadata.get("from_addr")
    reply_to = metadata.get("reply_to")
    return_path = metadata.get("return_path")

    def _run(_metadata):
        findings: list[RuleResult] = []

        if not from_addr:
            return findings

        from_domain = (
            from_addr.split("@")[-1]
            .lower()
            .replace(">", "")
            .strip()
        )

        if reply_to:
            reply_domain = (
                reply_to.split("@")[-1]
                .lower()
                .replace(">", "")
                .strip()
            )

            if from_domain != reply_domain:
                findings.append(
                    RuleResult(
                        code="REPLY_TO_DOMAIN_MISMATCH",
                        category="header",
                        severity=4,
                        confidence=0.95,
                        rule_weight=20.0,
                        contribution=19.0,
                        evidence_text=(
                            "The Reply-To domain differs "
                            "from the sender domain."
                        ),
                    )
                )

        if return_path:
            return_domain = (
                return_path.split("@")[-1]
                .lower()
                .replace(">", "")
                .strip()
            )

            if from_domain != return_domain:
                findings.append(
                    RuleResult(
                        code="RETURN_PATH_DOMAIN_MISMATCH",
                        category="header",
                        severity=4,
                        confidence=0.90,
                        rule_weight=15.0,
                        contribution=13.5,
                        evidence_text=(
                            "The Return-Path domain differs "
                            "from the sender domain."
                        ),
                    )
                )

        return findings

    return _safe_rule("header_forensics", _run, metadata)


def evaluate_auth_rules(
    parsed_email: dict,
) -> tuple[list[RuleResult], RuleFailure | None]:
    auth_headers = parsed_email.get("auth_results_headers", [])

    return _safe_rule(
        "auth_headers",
        analyze_auth,
        auth_headers,
    )


def evaluate_url_intelligence_rules(
    parsed_email: dict,
) -> tuple[list[RuleResult], RuleFailure | None]:
    urls = parsed_email.get("urls", [])

    return _safe_rule(
        "url_intelligence",
        analyze_url_intelligence,
        urls,
    )


def evaluate_sender_lookalike_rules(
    parsed_email: dict,
) -> tuple[list[RuleResult], RuleFailure | None]:
    metadata = parsed_email.get("metadata", {})

    return _safe_rule(
        "sender_domain_lookalike",
        analyze_sender_domain_lookalike,
        metadata,
    )
def evaluate_content_rules(
    parsed_email: dict,
) -> tuple[list[RuleResult], RuleFailure | None]:
    body = parsed_email.get("body_text", "")

    return _safe_rule(
        "content_analysis",
        analyze_content,
        body,
    )

def run_rules(
    parsed_email: dict,
) -> tuple[list[RuleResult], list[RuleFailure]]:
    """
    Execute all enabled analysis rules.

    Rule groups are isolated so one failure does not terminate the
    complete analysis. Returns (findings, failures) separately.
    """

    findings: list[RuleResult] = []
    failures: list[RuleFailure] = []

    evaluators = (
        (evaluate_sender_rules, parsed_email.get("metadata", {})),
        (evaluate_subject_rules, parsed_email.get("metadata", {})),
        (evaluate_url_rules, parsed_email),
        (evaluate_attachment_rules, parsed_email.get("attachments", [])),
        (evaluate_header_rules, parsed_email.get("metadata", {})),
        (evaluate_auth_rules, parsed_email),
        (evaluate_url_intelligence_rules, parsed_email),
        (evaluate_sender_lookalike_rules, parsed_email),
        (evaluate_content_rules, parsed_email),
    )

    for evaluator, arg in evaluators:
        result_findings, failure = evaluator(arg)
        findings.extend(result_findings)

        if failure is not None:
            failures.append(failure)

    return findings, failures