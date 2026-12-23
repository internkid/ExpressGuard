from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from email import policy
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


MAX_EML_SIZE = 10 * 1024 * 1024
MAX_TEXT_SCAN_SIZE = 5 * 1024 * 1024

URL_PATTERN = re.compile(
    r"https?://[^\s<>'\"\\]+",
    re.IGNORECASE,
)

EMAIL_PATTERN = re.compile(
    r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
    re.IGNORECASE,
)


def calculate_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_email_date(value: str | None) -> datetime | None:
    """
    Parses an RFC 2822 date string and normalizes to naive UTC.

    Deterministic-output requirement: converting to the SERVER's
    local timezone (astimezone() with no argument) would make the
    same .eml file produce different stored timestamps depending on
    what timezone the host machine happens to be set to. Converting
    explicitly to UTC first means the result is identical regardless
    of where this code runs.
    """

    if not value:
        return None

    try:
        parsed = parsedate_to_datetime(value)

        if parsed.tzinfo is not None:
            parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)

        return parsed

    except (TypeError, ValueError, OverflowError):
        return None


def normalize_domain(url: str) -> str | None:
    try:
        parsed = urlparse(url)

        hostname = parsed.hostname

        if not hostname:
            return None

        return hostname.lower().rstrip(".")

    except ValueError:
        return None


def extract_urls(text: str) -> list[dict[str, Any]]:
    results = []
    seen = set()

    for match in URL_PATTERN.findall(text):
        url = match.rstrip(".,;:!?)]}")

        if url in seen:
            continue

        seen.add(url)

        domain = normalize_domain(url)

        results.append(
            {
                "url": url,
                "normalized_domain": domain,
                "is_obfuscated": False,
                "lookalike_score": 0.0,
            }
        )

    return results


def parse_received_header(header: str) -> dict[str, Any]:
    result = {
        "delay_seconds": None,
        "parsed_from": None,
        "parsed_by": None,
        "timestamp": None,
    }

    timestamp_match = re.search(
        r";\s*(.+)$",
        header,
        re.IGNORECASE | re.DOTALL,
    )

    if timestamp_match:
        timestamp_text = timestamp_match.group(1).strip()
        result["timestamp"] = parse_email_date(timestamp_text)

    from_match = re.search(
        r"\bfrom\s+(.+?)(?=\s+by\s+|\s+with\s+|\s+id\s+|;|$)",
        header,
        re.IGNORECASE | re.DOTALL,
    )

    if from_match:
        result["parsed_from"] = from_match.group(1).strip()

    by_match = re.search(
        r"\bby\s+(.+?)(?=\s+with\s+|\s+id\s+|\s+for\s+|;|$)",
        header,
        re.IGNORECASE | re.DOTALL,
    )

    if by_match:
        result["parsed_by"] = by_match.group(1).strip()

    return result


def _compute_hop_delays(
    received_hops: list[dict[str, Any]],
) -> None:
    for i in range(len(received_hops) - 1):
        current_ts = received_hops[i]["timestamp"]
        next_ts = received_hops[i + 1]["timestamp"]

        if current_ts and next_ts:
            received_hops[i]["delay_seconds"] = abs(
                (current_ts - next_ts).total_seconds()
            )


def extract_body_text(message) -> str:
    parts = []

    if message.is_multipart():
        for part in message.walk():
            if part.get_content_maintype() == "multipart":
                continue

            content_disposition = (
                part.get_content_disposition() or ""
            ).lower()

            if content_disposition == "attachment":
                continue

            content_type = part.get_content_type()

            if content_type not in {
                "text/plain",
                "text/html",
            }:
                continue

            try:
                content = part.get_content()

                if isinstance(content, str):
                    parts.append(content[:MAX_TEXT_SCAN_SIZE])

            except (LookupError, UnicodeError):
                continue

    else:
        try:
            content = message.get_content()

            if isinstance(content, str):
                parts.append(content[:MAX_TEXT_SCAN_SIZE])

        except (LookupError, UnicodeError):
            pass

    return "\n".join(parts)


def extract_attachments(message) -> list[dict[str, Any]]:
    attachments = []

    for part in message.walk():
        if part.is_multipart():
            continue

        filename = part.get_filename()
        content_disposition = (
            part.get_content_disposition() or ""
        ).lower()

        if not filename and content_disposition != "attachment":
            continue

        try:
            payload = part.get_payload(decode=True) or b""
        except (ValueError, TypeError):
            payload = b""

        filename = filename or "unnamed"

        suffixes = Path(filename).suffixes

        double_ext = len(suffixes) >= 2

        attachments.append(
            {
                "filename": filename,
                "mime_type": part.get_content_type(),
                "sha256": calculate_sha256(payload),
                "size_bytes": len(payload),
                "is_active_content": part.get_content_type()
                in {
                    "application/javascript",
                    "application/x-javascript",
                    "text/javascript",
                },
                "double_ext": double_ext,
            }
        )

    return attachments


def parse_eml(data: bytes) -> dict[str, Any]:
    if not data:
        raise ValueError("EML file is empty")

    if len(data) > MAX_EML_SIZE:
        raise ValueError(
            f"EML file exceeds maximum size of "
            f"{MAX_EML_SIZE // (1024 * 1024)} MB"
        )

    sha256 = calculate_sha256(data)

    message = BytesParser(policy=policy.default).parsebytes(data)

    from_addr = message.get("From")
    reply_to = message.get("Reply-To")
    return_path = message.get("Return-Path")
    subject = message.get("Subject")
    date_header = message.get("Date")

    body_text = extract_body_text(message)

    urls = extract_urls(body_text)

    auth_results_headers = message.get_all("Authentication-Results", [])

    received_headers = message.get_all("Received", [])

    received_hops = []

    for index, received in enumerate(received_headers):
        parsed = parse_received_header(received)

        parsed["hop_index"] = index

        received_hops.append(parsed)

    _compute_hop_delays(received_hops)

    attachments = extract_attachments(message)

    return {
        "sha256": sha256,
        "auth_results_headers": auth_results_headers,
        "metadata": {
            "from_addr": from_addr,
            "reply_to": reply_to,
            "return_path": return_path,
            "subject": subject,
            "date": parse_email_date(date_header),
        },
        "received_hops": received_hops,
        "urls": urls,
        "attachments": attachments,
        "body_text": body_text[:MAX_TEXT_SCAN_SIZE],
        "headers": {
            key: str(value)
            for key, value in message.items()
        },
    }