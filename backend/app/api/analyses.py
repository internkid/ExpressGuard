from io import BytesIO
from typing import Literal
from xml.sax.saxutils import escape

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse, Response
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user_id
from backend.app.models.analysis import Analysis
from backend.app.models.attachment import Attachment
from backend.app.models.audit_event import AuditEvent
from backend.app.models.email_metadata import EmailMetadata
from backend.app.models.finding import Finding
from backend.app.models.received_hop import ReceivedHop
from backend.app.models.timeline_event import TimelineEvent
from backend.app.models.url import URL


router = APIRouter(
    prefix="/api/analyses",
    tags=["Analysis Results"],
)


def _report_data(analysis_id: int, user_id: int, db: Session):
    analysis = _get_owned_analysis(analysis_id, user_id, db)
    metadata = db.query(EmailMetadata).filter(
        EmailMetadata.analysis_id == analysis_id
    ).first()
    findings = db.query(Finding).filter(
        Finding.analysis_id == analysis_id
    ).order_by(Finding.id.asc()).all()
    urls = db.query(URL).filter(URL.analysis_id == analysis_id).all()
    attachments = db.query(Attachment).filter(
        Attachment.analysis_id == analysis_id
    ).all()
    return analysis, metadata, findings, urls, attachments


def _safe(value) -> str:
    return str(value) if value not in (None, "") else "Not present"


def _paragraph_text(value) -> str:
    return escape(_safe(value))


def _text_report(analysis, metadata, findings, urls, attachments) -> str:
    lines = [
        "EXPRESS-GUARD SECURITY ANALYSIS REPORT",
        "=" * 42,
        f"Analysis ID: {analysis.id}",
        f"Created: {_safe(analysis.created_at)}",
        f"Rule version: {_safe(analysis.rule_version)}",
        f"SHA-256: {analysis.sha256}",
        f"Risk score: {analysis.score}/100",
        f"Risk band: {analysis.risk_band}",
        "",
        "MESSAGE METADATA",
        "-" * 16,
        f"From: {_safe(metadata.from_addr if metadata else None)}",
        f"Reply-To: {_safe(metadata.reply_to if metadata else None)}",
        f"Return-Path: {_safe(metadata.return_path if metadata else None)}",
        f"Subject: {_safe(metadata.subject if metadata else None)}",
        f"Date: {_safe(metadata.date if metadata else None)}",
        "",
        "FINDINGS",
        "-" * 8,
    ]
    if findings:
        for finding in findings:
            lines.append(
                f"[{finding.code}] severity={finding.severity}/5 "
                f"confidence={finding.confidence:.0%} | {finding.evidence_text}"
            )
    else:
        lines.append("No findings.")
    lines.extend(["", "URL FORENSICS", "-" * 13])
    if urls:
        for url in urls:
            lines.append(
                f"{url.url} | domain={_safe(url.normalized_domain)} | "
                f"obfuscated={url.is_obfuscated} | lookalike={url.lookalike_score:.2f}"
            )
    else:
        lines.append("No URLs extracted.")
    lines.extend(["", "ATTACHMENT FORENSICS", "-" * 20])
    if attachments:
        for attachment in attachments:
            lines.append(
                f"{_safe(attachment.filename)} | type={_safe(attachment.mime_type)} | "
                f"size={_safe(attachment.size_bytes)} | sha256={_safe(attachment.sha256)} | "
                f"active_content={attachment.is_active_content} | double_extension={attachment.double_ext}"
            )
    else:
        lines.append("No attachments extracted.")
    return "\n".join(lines) + "\n"


def _pdf_report(analysis, metadata, findings, urls, attachments) -> bytes:
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            HRFlowable,
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )
    except ModuleNotFoundError as exc:
        if exc.name != "reportlab":
            raise
        raise HTTPException(
            status_code=503,
            detail=(
                "PDF export is unavailable because the reportlab dependency "
                "is not installed. Install backend/requirements.txt."
            ),
        ) from exc

    output = BytesIO()
    document = SimpleDocTemplate(
        output,
        pagesize=letter,
        rightMargin=56,
        leftMargin=56,
        topMargin=42,
        bottomMargin=42,
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="Brand", parent=styles["Normal"], fontName="Helvetica-Bold",
        fontSize=20, leading=24, textColor=colors.white,
    ))
    styles.add(ParagraphStyle(
        name="Subtitle", parent=styles["Normal"], fontName="Helvetica",
        fontSize=9, leading=11, textColor=colors.HexColor("#dbeafe"),
    ))
    styles.add(ParagraphStyle(
        name="Meta", parent=styles["Normal"], fontName="Helvetica",
        fontSize=8, leading=10, textColor=colors.HexColor("#475569"),
    ))
    styles.add(ParagraphStyle(
        name="Section", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=12, leading=15, textColor=colors.HexColor("#0f172a"),
        spaceBefore=14, spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="Cell", parent=styles["Normal"], fontName="Helvetica",
        fontSize=7.5, leading=9, textColor=colors.HexColor("#1e293b"),
    ))
    styles.add(ParagraphStyle(
        name="CellBold", parent=styles["Cell"], fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        name="HeaderCell", parent=styles["CellBold"], textColor=colors.white,
    ))
    styles.add(ParagraphStyle(
        name="Badge", parent=styles["CellBold"], alignment=TA_CENTER,
        fontSize=11, leading=14, textColor=colors.white,
    ))

    def cell(value, style="Cell"):
        return Paragraph(_paragraph_text(value), styles[style])

    def table(rows, widths):
        result = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
        result.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#e2e8f0")),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white, colors.HexColor("#f8fafc")
            ]),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        return result

    risk_colors = {
        "Low": "#16a34a", "Guarded": "#2563eb", "Medium": "#ca8a04",
        "High": "#ea580c", "Critical": "#dc2626",
    }
    risk_color = risk_colors.get(analysis.risk_band, "#475569")
    story = [
        Table([[
            Paragraph("EXPRESS-GUARD", styles["Brand"]),
            Paragraph(
                "FORENSIC ANALYSIS REPORT<br/>"
                f"Analysis #{analysis.id} | {_paragraph_text(analysis.created_at)}",
                styles["Subtitle"],
            ),
        ]], colWidths=[280, 200], style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#0f2f52")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 14),
            ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ])),
        Spacer(1, 8),
        Paragraph(
            f"SHA-256: {_paragraph_text(analysis.sha256)}<br/>"
            f"Rule version: {_paragraph_text(analysis.rule_version)}",
            styles["Meta"],
        ),
        Spacer(1, 8),
        Table([[
            Paragraph(f"RISK SCORE<br/>{analysis.score}/100", styles["Badge"]),
            Paragraph(f"RISK BAND<br/>{_paragraph_text(analysis.risk_band)}", styles["Badge"]),
        ]], colWidths=[240, 240], style=TableStyle([
            ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#e2e8f0")),
            ("BACKGROUND", (1, 0), (1, 0), colors.HexColor(risk_color)),
            ("TEXTCOLOR", (0, 0), (0, 0), colors.HexColor("#0f172a")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ])),
        HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#cbd5e1")),
        Paragraph("Findings", styles["Section"]),
    ]

    finding_rows = [[
        cell("Code", "HeaderCell"), cell("Severity", "HeaderCell"),
        cell("Confidence", "HeaderCell"), cell("Evidence", "HeaderCell"),
    ]]
    finding_rows += [[
        cell(f.code, "CellBold"), cell(f"{f.severity}/5"),
        cell(f"{f.confidence:.0%}"), cell(f.evidence_text),
    ] for f in findings] or [[cell("-"), cell("-"), cell("-"), cell("No findings.")]]
    story.append(table(finding_rows, [130, 50, 60, 240]))

    story.extend([
        Paragraph("URL Forensics", styles["Section"]),
    ])
    url_rows = [[
        cell("URL", "HeaderCell"), cell("Domain", "HeaderCell"),
        cell("Obfuscated", "HeaderCell"), cell("Lookalike", "HeaderCell"),
    ]]
    url_rows += [[
        cell(u.url), cell(u.normalized_domain), cell(u.is_obfuscated),
        cell(f"{u.lookalike_score:.2f}"),
    ] for u in urls] or [[cell("-"), cell("No URLs extracted"), cell("-"), cell("-")]]
    story.append(table(url_rows, [200, 140, 70, 70]))

    story.append(Paragraph("Attachment Forensics", styles["Section"]))
    attachment_rows = [[
        cell("Filename", "HeaderCell"), cell("Type", "HeaderCell"),
        cell("Size", "HeaderCell"), cell("SHA-256", "HeaderCell"),
        cell("Active", "HeaderCell"), cell("Double ext.", "HeaderCell"),
    ]]
    attachment_rows += [[
        cell(a.filename), cell(a.mime_type), cell(a.size_bytes),
        cell(a.sha256), cell(a.is_active_content), cell(a.double_ext),
    ] for a in attachments] or [[
        cell("-"), cell("No attachments extracted"), cell("-"),
        cell("-"), cell("-"), cell("-"),
    ]]
    story.append(table(attachment_rows, [120, 100, 60, 120, 40, 40]))
    document.build(story)
    return output.getvalue()


@router.get("/{analysis_id}/report")
def export_analysis_report(
    analysis_id: int,
    format: Literal["pdf", "txt"] = Query("pdf"),
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    data = _report_data(analysis_id, user_id, db)
    analysis, metadata, findings, urls, attachments = data
    filename = f"express-guard-analysis-{analysis.id}.{format}"
    if format == "txt":
        return PlainTextResponse(
            _text_report(*data),
            media_type="text/plain",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    return Response(
        content=_pdf_report(*data),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _get_owned_analysis(
    analysis_id: int,
    user_id: int,
    db: Session,
) -> Analysis:
    """
    Fetches an Analysis by id AND verifies ownership in the same
    query. Every sub-resource endpoint below must go through this -
    filtering only the child table (e.g. Finding.analysis_id) without
    re-checking Analysis.user_id is an IDOR vulnerability: it would
    let any authenticated user read another user's data by guessing
    sequential analysis IDs.
    """

    analysis = (
        db.query(Analysis)
        .filter(
            Analysis.id == analysis_id,
            Analysis.user_id == user_id,
        )
        .first()
    )

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found",
        )

    return analysis


def _display_number(analysis: Analysis, user_id: int, db: Session) -> int:
    preceding = (
        db.query(Analysis.id)
        .filter(
            Analysis.user_id == user_id,
            or_(
                Analysis.created_at > analysis.created_at,
                and_(
                    Analysis.created_at == analysis.created_at,
                    Analysis.id > analysis.id,
                ),
            ),
        )
        .count()
    )
    return preceding + 1


@router.get("")
def list_analyses(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    analyses = (
        db.query(Analysis)
        .filter(Analysis.user_id == user_id)
        .order_by(Analysis.created_at.desc())
        .all()
    )

    return {
        "analyses": [
            {
                "id": analysis.id,
                "display_number": index + 1,
                "sha256": analysis.sha256,
                "score": analysis.score,
                "risk_band": analysis.risk_band,
                "rule_version": analysis.rule_version,
                "created_at": analysis.created_at,
            }
            for index, analysis in enumerate(analyses)
        ],
        "requested_by": user_id,
    }


@router.get("/{analysis_id}")
def get_analysis(
    analysis_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    analysis = _get_owned_analysis(analysis_id, user_id, db)

    metadata = (
        db.query(EmailMetadata)
        .filter(EmailMetadata.analysis_id == analysis_id)
        .first()
    )

    findings = (
        db.query(Finding)
        .filter(Finding.analysis_id == analysis_id)
        .all()
    )

    urls = (
        db.query(URL)
        .filter(URL.analysis_id == analysis_id)
        .all()
    )

    attachments = (
        db.query(Attachment)
        .filter(Attachment.analysis_id == analysis_id)
        .all()
    )

    received_hops = (
        db.query(ReceivedHop)
        .filter(ReceivedHop.analysis_id == analysis_id)
        .order_by(ReceivedHop.hop_index.asc())
        .all()
    )

    timeline = (
        db.query(TimelineEvent)
        .filter(TimelineEvent.analysis_id == analysis_id)
        .order_by(TimelineEvent.timestamp.asc(), TimelineEvent.id.asc())
        .all()
    )

    return {
        "id": analysis.id,
        "display_number": _display_number(analysis, user_id, db),
        "user_id": analysis.user_id,
        "sha256": analysis.sha256,
        "score": analysis.score,
        "risk_band": analysis.risk_band,
        "rule_version": analysis.rule_version,
        "created_at": analysis.created_at,
        "metadata": (
            {
                "from_addr": metadata.from_addr,
                "reply_to": metadata.reply_to,
                "return_path": metadata.return_path,
                "subject": metadata.subject,
                "date": metadata.date,
            }
            if metadata
            else None
        ),
        "findings": [
            {
                "id": finding.id,
                "code": finding.code,
                "category": finding.category,
                "severity": finding.severity,
                "confidence": finding.confidence,
                "rule_weight": finding.rule_weight,
                "contribution": finding.contribution,
                "evidence_text": finding.evidence_text,
            }
            for finding in findings
        ],
        "urls": [
            {
                "id": url.id,
                "original_url": url.url,
                "normalized_domain": url.normalized_domain,
                "is_obfuscated": url.is_obfuscated,
                "lookalike_score": url.lookalike_score,
            }
            for url in urls
        ],
        "attachments": [
            {
                "id": attachment.id,
                "filename": attachment.filename,
                "content_type": attachment.mime_type,
                "size": attachment.size_bytes,
                "sha256": attachment.sha256,
                "is_active_content": attachment.is_active_content,
                "double_ext": attachment.double_ext,
            }
            for attachment in attachments
        ],
        "received_hops": [
            {
                "id": hop.id,
                "hop_index": hop.hop_index,
                "delay_seconds": hop.delay_seconds,
                "parsed_from": hop.parsed_from,
                "parsed_by": hop.parsed_by,
                "timestamp": hop.timestamp,
            }
            for hop in received_hops
        ],
        "timeline": [
            {
                "id": event.id,
                "event_type": event.category,
                "title": event.title,
                "timestamp": event.timestamp,
                "description": event.description,
            }
            for event in timeline
        ],
        "requested_by": user_id,
    }


@router.get("/{analysis_id}/findings")
def get_analysis_findings(
    analysis_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    _get_owned_analysis(analysis_id, user_id, db)

    findings = (
        db.query(Finding)
        .filter(Finding.analysis_id == analysis_id)
        .order_by(Finding.id.asc())
        .all()
    )

    return {
        "analysis_id": analysis_id,
        "findings": [
            {
                "id": finding.id,
                "code": finding.code,
                "category": finding.category,
                "severity": finding.severity,
                "confidence": finding.confidence,
                "rule_weight": finding.rule_weight,
                "contribution": finding.contribution,
                "evidence_text": finding.evidence_text,
            }
            for finding in findings
        ],
    }


@router.get("/{analysis_id}/timeline")
def get_analysis_timeline(
    analysis_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    _get_owned_analysis(analysis_id, user_id, db)

    timeline = (
        db.query(TimelineEvent)
        .filter(TimelineEvent.analysis_id == analysis_id)
        .order_by(TimelineEvent.timestamp.asc(), TimelineEvent.id.asc())
        .all()
    )

    return {
        "analysis_id": analysis_id,
        "timeline": [
            {
                "id": event.id,
                "event_type": event.category,
                "title": event.title,
                "timestamp": event.timestamp,
                "description": event.description,
            }
            for event in timeline
        ],
    }


@router.get("/{analysis_id}/urls")
def get_analysis_urls(
    analysis_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    _get_owned_analysis(analysis_id, user_id, db)

    urls = (
        db.query(URL)
        .filter(URL.analysis_id == analysis_id)
        .all()
    )

    return {
        "analysis_id": analysis_id,
        "urls": [
            {
                "id": url.id,
                "original_url": url.url,
                "normalized_domain": url.normalized_domain,
                "is_obfuscated": url.is_obfuscated,
                "lookalike_score": url.lookalike_score,
            }
            for url in urls
        ],
    }

@router.get("/{analysis_id}/audit")
def get_analysis_audit(
    analysis_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    _get_owned_analysis(analysis_id, user_id, db)

    events = (
        db.query(AuditEvent)
        .filter(AuditEvent.analysis_id == analysis_id)
        .order_by(AuditEvent.created_at.asc())
        .all()
    )

    return {
        "analysis_id": analysis_id,
        "audit_events": [
            {
                "id": event.id,
                "action": event.action,
                "actor": event.actor,
                "details": event.details,
                "created_at": event.created_at,
            }
            for event in events
        ],
    }


@router.get("/{analysis_id}/attachments")
def get_analysis_attachments(
    analysis_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    _get_owned_analysis(analysis_id, user_id, db)

    attachments = (
        db.query(Attachment)
        .filter(Attachment.analysis_id == analysis_id)
        .all()
    )

    return {
        "analysis_id": analysis_id,
        "attachments": [
            {
                "id": attachment.id,
                "filename": attachment.filename,
                "content_type": attachment.mime_type,
                "size": attachment.size_bytes,
                "sha256": attachment.sha256,
                "is_active_content": attachment.is_active_content,
                "double_ext": attachment.double_ext,
            }
            for attachment in attachments
        ],
    }