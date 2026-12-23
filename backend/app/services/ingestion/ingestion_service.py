import logging

from sqlalchemy.orm import Session

from backend.app.models.analysis import Analysis
from backend.app.models.attachment import Attachment
from backend.app.models.audit_event import AuditEvent
from backend.app.models.email_metadata import EmailMetadata
from backend.app.models.finding import Finding
from backend.app.models.received_hop import ReceivedHop
from backend.app.models.timeline_event import TimelineEvent
from backend.app.models.url import URL

from backend.app.services.ingestion.eml_parser import parse_eml
from backend.app.services.analysis.rules.url_intelligence import enrich_urls
from backend.app.services.analysis.timeline_generator import (
    generate_timeline_events,
)
from backend.app.services.behavior.sender_profile_service import (
    evaluate_sender_behavior,
)
from backend.app.services.rules.rule_engine import run_rules
from backend.app.services.rules.rule_engine import RuleResult
from backend.app.services.rules.scoring import calculate_score, get_risk_band


from backend.app.services.rules.version import RULESET_VERSION as RULE_VERSION

logger = logging.getLogger(__name__)


def ingest_eml(
    db: Session,
    data: bytes,
    user_id: int,
) -> Analysis:
    parsed = parse_eml(data)

    existing = (
        db.query(Analysis)
        .filter(
            Analysis.user_id == user_id,
            Analysis.sha256 == parsed["sha256"],
        )
        .first()
    )

    if existing:
        return existing

    parsed["urls"] = enrich_urls(parsed["urls"])

    rule_results, rule_failures = run_rules(parsed)

    behavior_finding = None
    behavior_error: Exception | None = None
    try:
        # Each user maintains an independent sender profile; identical content
        # uploaded by different users must not share behavioral state.
        behavior_finding = evaluate_sender_behavior(
            db=db,
            user_id=user_id,
            sender_email=parsed["metadata"].get("from_addr"),
            body_text=parsed.get("body_text"),
        )
    except Exception as exc:
        behavior_error = exc
        logger.exception("Behavioral analysis failed during EML ingestion")

    if behavior_finding:
        rule_results.append(
            RuleResult(
                code=behavior_finding["code"],
                category=behavior_finding["category"],
                severity=behavior_finding["severity"],
                confidence=behavior_finding["confidence"],
                rule_weight=behavior_finding["rule_weight"],
                contribution=behavior_finding["contribution"],
                evidence_text=behavior_finding["evidence_text"],
            )
        )

    score = calculate_score(rule_results)
    risk_band = get_risk_band(score)

    analysis = Analysis(
        user_id=user_id,
        sha256=parsed["sha256"],
        score=score,
        risk_band=risk_band,
        rule_version=RULE_VERSION,
    )

    db.add(analysis)
    db.flush()

    for rule_result in rule_results:
        db.add(
            Finding(
                analysis_id=analysis.id,
                code=rule_result.code,
                category=rule_result.category,
                severity=rule_result.severity,
                confidence=rule_result.confidence,
                rule_weight=rule_result.rule_weight,
                contribution=rule_result.contribution,
                evidence_text=rule_result.evidence_text,
            )
        )

    for failure in rule_failures:
        db.add(
            AuditEvent(
                analysis_id=analysis.id,
                action="RULE_EXECUTION_FAILED",
                actor=f"rule:{failure.rule_name}",
                details=failure.error_text,
            )
        )

    if behavior_error is not None:
        db.add(
            AuditEvent(
                analysis_id=analysis.id,
                action="BEHAVIORAL_ANALYSIS_FAILED",
                actor="behavior:sender_profile",
                details=str(behavior_error),
            )
        )

    metadata = parsed["metadata"]

    db.add(
        EmailMetadata(
            analysis_id=analysis.id,
            from_addr=metadata["from_addr"],
            reply_to=metadata["reply_to"],
            return_path=metadata["return_path"],
            subject=metadata["subject"],
            date=metadata["date"],
            body_text=parsed.get("body_text"),
        )
    )

    for hop in parsed["received_hops"]:
        db.add(
            ReceivedHop(
                analysis_id=analysis.id,
                hop_index=hop["hop_index"],
                delay_seconds=hop["delay_seconds"],
                parsed_from=hop["parsed_from"],
                parsed_by=hop["parsed_by"],
                timestamp=hop["timestamp"],
            )
        )

    for url_data in parsed["urls"]:
        db.add(
            URL(
                analysis_id=analysis.id,
                url=url_data["url"],
                normalized_domain=url_data["normalized_domain"],
                is_obfuscated=url_data["is_obfuscated"],
                lookalike_score=url_data["lookalike_score"],
            )
        )

    for attachment_data in parsed["attachments"]:
        db.add(
            Attachment(
                analysis_id=analysis.id,
                filename=attachment_data["filename"],
                mime_type=attachment_data["mime_type"],
                sha256=attachment_data["sha256"],
                size_bytes=attachment_data["size_bytes"],
                is_active_content=attachment_data["is_active_content"],
                double_ext=attachment_data["double_ext"],
            )
        )

    timeline_events = generate_timeline_events(parsed, rule_results)

    for event in timeline_events:
        db.add(
            TimelineEvent(
                analysis_id=analysis.id,
                timestamp=event["timestamp"],
                title=event["title"],
                description=event["description"],
                category=event["category"],
            )
        )

    db.commit()
    db.refresh(analysis)

    return analysis