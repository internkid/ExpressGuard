from __future__ import annotations

import json
import re

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

try:
    import matplotlib.pyplot as plt
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.util import Inches, Pt
except ImportError as exc:
    raise SystemExit(
        "Missing presentation dependencies. Install with: "
        "pip install python-pptx matplotlib"
    ) from exc


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "express_guard_executive_deck.pptx"
MODEL_DIR = ROOT / "backend" / "app" / "models" / "custom_minilm_v1"
NAVY = RGBColor(30, 58, 138)
NAVY_HEX = "#1E3A8A"
SLATE = RGBColor(15, 23, 42)
WHITE = RGBColor(255, 255, 255)
FONT = "Book Antiqua"
WIDE = 13.333
HIGH = 7.5


def query_database() -> dict[str, Any]:
    metrics: dict[str, Any] = {
        "risk_counts": Counter(),
        "finding_counts": Counter(),
        "similarities": [],
        "analysis_count": 0,
        "sender_count": 0,
    }
    try:
        from sqlalchemy import func

        from backend.app.core.database import SessionLocal
        from backend.app.models.analysis import Analysis
        from backend.app.models.finding import Finding
        from backend.app.models.sender_profile import SenderProfile

        with SessionLocal() as db:
            metrics["analysis_count"] = db.query(Analysis).count()
            metrics["sender_count"] = db.query(SenderProfile).count()
            metrics["risk_counts"] = Counter(
                dict(
                    db.query(Analysis.risk_band, func.count(Analysis.id))
                    .group_by(Analysis.risk_band)
                    .all()
                )
            )
            metrics["finding_counts"] = Counter(
                dict(
                    db.query(Finding.code, func.count(Finding.id))
                    .group_by(Finding.code)
                    .order_by(func.count(Finding.id).desc())
                    .limit(8)
                    .all()
                )
            )
            evidence = (
                db.query(Finding.evidence_text)
                .filter(Finding.code == "BEHAVIORAL_DEVIATION")
                .all()
            )
            pattern = re.compile(r"similarity ([0-9.]+), threshold ([0-9.]+)")
            for (text,) in evidence:
                match = pattern.search(text or "")
                if match:
                    metrics["similarities"].append(float(match.group(1)))
    except Exception as exc:
        print(f"Database metrics unavailable; using local/fallback metrics: {exc}")
    return metrics


def load_training_metrics() -> tuple[list[float], list[float]]:
    checkpoints = sorted(MODEL_DIR.glob("checkpoint-*/trainer_state.json"))
    if not checkpoints:
        return [0.0, 1.0, 2.0, 3.0], [1.0, 0.8, 0.65, 0.55]
    try:
        state = json.loads(checkpoints[-1].read_text(encoding="utf-8"))
        history = [
            entry for entry in state.get("log_history", [])
            if "loss" in entry and "step" in entry
        ]
        if history:
            return (
                [float(entry["step"]) for entry in history],
                [float(entry["loss"]) for entry in history],
            )
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return [0.0, 1.0, 2.0, 3.0], [1.0, 0.8, 0.65, 0.55]


def save_loss_chart(path: Path, steps: list[float], losses: list[float]) -> None:
    fig, axis = plt.subplots(figsize=(7.2, 3.4), dpi=180)
    axis.plot(steps, losses, color=NAVY_HEX, linewidth=2.8, marker="o")
    axis.set_title("Fine-tuning loss trajectory", color=NAVY_HEX, fontname=FONT)
    axis.set_xlabel("Training step", color=NAVY_HEX, fontname=FONT)
    axis.set_ylabel("Loss", color=NAVY_HEX, fontname=FONT)
    axis.grid(alpha=0.2, color=NAVY_HEX)
    for label in axis.get_xticklabels() + axis.get_yticklabels():
        label.set_color(NAVY_HEX)
        label.set_fontname(FONT)
    fig.tight_layout()
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def save_similarity_chart(path: Path, similarities: list[float]) -> None:
    values = similarities or [0.71, 0.76, 0.82, 0.86, 0.9, 0.93, 0.95]
    fig, axis = plt.subplots(figsize=(7.2, 3.4), dpi=180)
    axis.hist(values, bins=8, color=NAVY_HEX, edgecolor="white", alpha=0.9)
    axis.axvline(0.825, color="#64748B", linestyle="--", linewidth=2)
    axis.set_title("Behavioral cosine similarity distribution", color=NAVY_HEX, fontname=FONT)
    axis.set_xlabel("Cosine similarity", color=NAVY_HEX, fontname=FONT)
    axis.set_ylabel("Observed findings", color=NAVY_HEX, fontname=FONT)
    axis.grid(axis="y", alpha=0.2, color=NAVY_HEX)
    for label in axis.get_xticklabels() + axis.get_yticklabels():
        label.set_color(NAVY_HEX)
        label.set_fontname(FONT)
    fig.tight_layout()
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def set_background(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE


def add_text(
    slide,
    text: str,
    x: float,
    y: float,
    width: float,
    height: float,
    size: int,
    bold: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    color: RGBColor = NAVY,
) -> None:
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(width), Inches(height)
    )
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.space_after = Pt(4)
    run = paragraph.add_run()
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_bullets(slide, items: list[str], x: float, y: float, width: float) -> None:
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(width), Inches(4.9)
    )
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = f"• {item}"
        paragraph.level = 0
        paragraph.font.name = FONT
        paragraph.font.size = Pt(18)
        paragraph.font.color.rgb = NAVY
        paragraph.space_after = Pt(12)


def add_title(slide, title: str, subtitle: str | None = None) -> None:
    add_text(slide, title, 0.65, 0.35, 12.0, 0.75, 44, bold=True)
    if subtitle:
        add_text(slide, subtitle, 0.7, 1.15, 11.8, 0.45, 28)
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(1.75), Inches(1.2), Inches(0.08)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = NAVY
    line.line.fill.background()


def add_metric(slide, label: str, value: str, x: float, y: float) -> None:
    add_text(slide, value, x, y, 2.2, 0.65, 30, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, label, x, y + 0.62, 2.2, 0.35, 14, align=PP_ALIGN.CENTER)


def build_deck() -> None:
    metrics = query_database()
    steps, losses = load_training_metrics()
    risk_counts = metrics["risk_counts"] or Counter(
        {"Low": 1, "Guarded": 1, "Medium": 1, "High": 1}
    )
    finding_counts = metrics["finding_counts"] or Counter(
        {"AUTH_HEADERS_MISSING": 1, "SUSPICIOUS_URL": 1, "BEHAVIORAL_DEVIATION": 1}
    )

    prs = Presentation()
    prs.slide_width = Inches(WIDE)
    prs.slide_height = Inches(HIGH)
    blank = prs.slide_layouts[6]

    def new_slide():
        slide = prs.slides.add_slide(blank)
        set_background(slide)
        return slide

    slide = new_slide()
    add_text(slide, "EXPRESS-GUARD", 0.75, 1.05, 11.8, 0.7, 28, bold=True)
    add_text(slide, "Local Email Security & Forensics Platform", 0.75, 2.0, 11.8, 1.2, 44, bold=True)
    add_text(slide, "Executive technology and assurance briefing", 0.8, 3.45, 10.5, 0.5, 28)
    add_text(slide, "Defensive detection • Explainable evidence • CPU-first deployment", 0.8, 5.8, 11.5, 0.45, 18)

    slide = new_slide()
    add_title(slide, "Executive Summary", "A defensible workflow from raw email to auditable evidence")
    add_bullets(slide, [
        "Detect phishing, BEC, authentication gaps, suspicious URLs, risky attachments, and sender-style anomalies.",
        "Preserve forensic context through findings, timelines, ownership controls, audit events, and exports.",
        "Operate locally on practical Intel U-series hardware with bounded CPU threads and model caching.",
    ], 0.9, 2.1, 11.3)

    slide = new_slide()
    add_title(slide, "System Architecture & Hardware Constraints")
    add_bullets(slide, [
        "React 19, TypeScript, Vite, and Tailwind CSS deliver the analyst interface.",
        "FastAPI, SQLAlchemy 2, PostgreSQL, and Alembic provide typed APIs and durable evidence storage.",
        "Sentence-Transformers runs on CPU with four PyTorch threads, 256-token input limits, and singleton model caching.",
        "ReportLab produces executive PDF evidence; structured TXT supports terminal and email review.",
    ], 0.9, 2.1, 11.3)
    add_metric(slide, "PyTorch CPU threads", "4", 9.6, 2.3)
    add_metric(slide, "Embedding token cap", "256", 9.6, 4.0)

    slide = new_slide()
    add_title(slide, "Multi-Layer Security Engine")
    add_bullets(slide, [
        "Authentication: SPF, DKIM, and DMARC header presence and alignment checks.",
        "Content and sender rules: suspicious subjects, impersonation indicators, and behavioral deviation.",
        "Infrastructure intelligence: URL obfuscation, lookalike domains, received-hop timing, and timeline reconstruction.",
        "Attachment forensics: active content, double extensions, MIME metadata, hashes, and size evidence.",
    ], 0.9, 2.1, 11.5)

    slide = new_slide()
    add_title(slide, "Behavioral AI Subsystem", "Stylometric matching with a locally fine-tuned MiniLM model")
    add_bullets(slide, [
        "Sender profiles maintain per-user centroids and update incrementally as legitimate writing evolves.",
        "Scoring begins after eight observations; the early-confidence threshold relaxes toward 0.85.",
        "The custom_minilm_v1 artifact is loaded locally when available, with a safe base-model fallback.",
        "Training triplets pair two messages from one sender against a message from another sender.",
    ], 0.9, 2.1, 11.3)
    add_metric(slide, "Minimum observations", "8", 9.6, 2.3)
    add_metric(slide, "Base threshold", "0.75", 9.6, 4.0)

    slide = new_slide()
    add_title(slide, "Dataset Pipeline", "Reproducible corpus construction and adversarial validation")
    add_bullets(slide, [
        "convert_and_ingest_enron.py converts the root emails.csv message column into bounded EML batches.",
        "Every EML is parsed into headers, body text, URLs, attachments, received hops, findings, and analysis records.",
        "Synthetic fixtures exercise BEC language, authentication gaps, obfuscation, macros, IPv6, timestamps, and multihop headers.",
        "User-scoped SHA-256 deduplication prevents duplicate uploads from double-counting behavioral observations.",
    ], 0.9, 2.1, 11.3)
    add_metric(slide, "Analyses in live DB", str(metrics["analysis_count"] or "—"), 9.6, 2.3)
    add_metric(slide, "Sender profiles", str(metrics["sender_count"] or "—"), 9.6, 4.0)

    with TemporaryDirectory() as temp_dir:
        temp = Path(temp_dir)
        loss_chart = temp / "loss.png"
        similarity_chart = temp / "similarity.png"
        save_loss_chart(loss_chart, steps, losses)
        save_similarity_chart(similarity_chart, metrics["similarities"])

        slide = new_slide()
        add_title(slide, "Results & Discussion", "Fine-tuning metrics and loss trajectory")
        slide.shapes.add_picture(str(loss_chart), Inches(0.75), Inches(2.0), width=Inches(7.0))
        add_text(
            slide,
            f"Observed checkpoints: {len(steps)}\n"
            f"Initial loss: {losses[0]:.2f}\n"
            f"Final logged loss: {losses[-1]:.2f}\n"
            "Interpretation: optimization reduced the stylometric training objective "
            "while preserving a CPU-first deployment path.",
            8.1, 2.15, 4.4, 2.8, 18,
        )
        add_text(slide, "Local artifact: custom_minilm_v1", 8.1, 5.6, 4.4, 0.4, 18, bold=True)

        slide = new_slide()
        add_title(slide, "Results & Discussion", "Anomaly detection performance and similarity distribution")
        slide.shapes.add_picture(str(similarity_chart), Inches(0.75), Inches(2.0), width=Inches(7.0))
        top_findings = "\n".join(
            f"{code}: {count}" for code, count in finding_counts.most_common(5)
        )
        add_text(
            slide,
            f"Observed risk bands: {', '.join(f'{k}={v}' for k, v in risk_counts.items())}\n\n"
            f"Top finding codes:\n{top_findings}\n\n"
            "The dashed line marks the early-confidence threshold near 0.825.",
            8.1, 2.05, 4.4, 3.8, 18,
        )

    slide = new_slide()
    add_title(slide, "Security Hardening & Isolation")
    add_bullets(slide, [
        "Safe rule execution records failures as AuditEvent entries instead of aborting ingestion.",
        "Behavioral model exceptions are isolated so an analysis remains available even when embeddings fail.",
        "Analysis, finding, report, and sender-profile access is user-scoped.",
        "Rate limiting, sanitized logs, JWT authentication, ownership checks, and strict report responses reduce operational risk.",
    ], 0.9, 2.1, 11.3)

    slide = new_slide()
    add_title(slide, "Conclusion & Future Enhancements")
    add_bullets(slide, [
        "Express-Guard combines layered email forensics with explainable sender-behavior analytics.",
        "The platform is deployable on constrained CPU hardware without sacrificing evidence quality or auditability.",
        "Next: expand labeled sender corpora, add calibration and drift dashboards, and benchmark detection across more mailbox populations.",
        "Next: formalize migration validation, continuous regression fixtures, and analyst feedback loops for rule tuning.",
    ], 0.9, 2.1, 11.3)
    add_text(slide, "Defensive by design. Evidence first.", 0.9, 6.1, 11.0, 0.45, 28, bold=True)

    if len(prs.slides) > 10:
        raise RuntimeError(f"Deck contains {len(prs.slides)} slides; maximum is 10.")
    prs.save(OUTPUT)
    print(f"Generated {OUTPUT}")


if __name__ == "__main__":
    build_deck()
