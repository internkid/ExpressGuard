import re
import unicodedata


DANGEROUS_EXTENSIONS = {
    ".exe",
    ".bat",
    ".cmd",
    ".scr",
    ".ps1",
    ".vbs",
    ".js",
    ".jar",
    ".msi",
}

MACRO_ENABLED_EXTENSIONS = {
    ".docm",
    ".xlsm",
    ".pptm",
    ".dotm",
    ".xltm",
    ".potm",
    ".sldm",
    ".xlsb",
}

# Strips zero-width and other invisible/formatting Unicode characters
# that can be used to evade naive endswith() extension checks.
_INVISIBLE_CHAR_PATTERN = re.compile(
    r"[\u200b\u200c\u200d\u2060\ufeff\u00a0]"
)


def _normalize_filename(filename: str) -> str:
    """
    Normalizes a filename for extension matching: strips leading and
    trailing whitespace, removes invisible/zero-width characters that
    can hide a trailing space or character after the real extension,
    and applies Unicode NFKC normalization to collapse visually
    similar characters to a canonical form.
    """

    normalized = unicodedata.normalize("NFKC", filename)
    normalized = _INVISIBLE_CHAR_PATTERN.sub("", normalized)

    return normalized.strip().lower()


def analyze_attachments(
    attachments: list[dict] | None
) -> list[dict]:

    findings = []

    if not attachments:
        return findings

    for attachment in attachments:

        filename = attachment.get("filename") or ""

        filename_normalized = _normalize_filename(filename)

        for extension in DANGEROUS_EXTENSIONS:

            if filename_normalized.endswith(extension):

                findings.append(
                    {
                        "code": "DANGEROUS_ATTACHMENT",
                        "category": "attachment",
                        "severity": 5,
                        "confidence": 0.95,
                        "rule_weight": 30.0,
                        "contribution": 30.0,
                        "evidence_text": (
                            f"Dangerous attachment extension detected: "
                            f"{filename}"
                        ),
                    }
                )

                break

        for extension in MACRO_ENABLED_EXTENSIONS:

            if filename_normalized.endswith(extension):

                findings.append(
                    {
                        "code": "MACRO_ENABLED_ATTACHMENT",
                        "category": "attachment",
                        "severity": 4,
                        "confidence": 0.85,
                        "rule_weight": 22.0,
                        "contribution": 22.0,
                        "evidence_text": (
                            f"Macro-enabled Office document detected: "
                            f"{filename}"
                        ),
                    }
                )

                break

        if attachment.get("double_ext"):

            findings.append(
                {
                    "code": "DOUBLE_EXTENSION",
                    "category": "attachment",
                    "severity": 4,
                    "confidence": 0.90,
                    "rule_weight": 20.0,
                    "contribution": 20.0,
                    "evidence_text": (
                        f"Double extension detected: {filename}"
                    ),
                }
            )

        if attachment.get("is_active_content"):

            findings.append(
                {
                    "code": "ACTIVE_CONTENT",
                    "category": "attachment",
                    "severity": 4,
                    "confidence": 0.90,
                    "rule_weight": 25.0,
                    "contribution": 25.0,
                    "evidence_text": (
                        f"Active content detected in attachment: "
                        f"{filename}"
                    ),
                }
            )

    return findings