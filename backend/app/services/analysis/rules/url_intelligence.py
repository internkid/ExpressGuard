import ipaddress
import re
from email.utils import parseaddr
from urllib.parse import urlparse

_IPV4_PATTERN = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def _is_ip_literal(domain: str) -> bool:
    """
    Detects both IPv4 and IPv6 literal hosts. urlparse().hostname on
    a bracketed IPv6 URL (http://[2001:db8::1]/) returns the address
    without brackets, so it's checked directly via ipaddress rather
    than a regex - IPv6's variable, compressible format (::,
    zone IDs, embedded IPv4) is not practical to match reliably with
    a hand-written pattern.
    """

    if _IPV4_PATTERN.match(domain):
        return True

    try:
        ipaddress.IPv6Address(domain)
        return True
    except ValueError:
        return False

_BRANDS = [
    "paypal", "google", "microsoft", "apple", "amazon", "netflix",
    "facebook", "instagram", "outlook", "office365", "chase",
    "bankofamerica", "wellsfargo", "dropbox", "linkedin",
]

_LOOKALIKE_THRESHOLD = 0.7


def _levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)

    previous = list(range(len(b) + 1))

    for i, char_a in enumerate(a, start=1):
        current = [i] + [0] * len(b)
        for j, char_b in enumerate(b, start=1):
            cost = 0 if char_a == char_b else 1
            current[j] = min(
                current[j - 1] + 1,
                previous[j] + 1,
                previous[j - 1] + cost,
            )
        previous = current

    return previous[-1]


def _check_obfuscation(url_entry: dict) -> tuple[bool, list[str]]:
    reasons = []
    raw_url = url_entry.get("url", "")
    domain = url_entry.get("normalized_domain") or ""

    if _is_ip_literal(domain):
        reasons.append("IP-literal host instead of domain name")

    if "xn--" in domain:
        reasons.append("punycode-encoded domain")

    parsed = urlparse(raw_url)
    if "@" in (parsed.netloc or ""):
        reasons.append("userinfo '@' redirect trick in URL")

    if domain.count(".") >= 4:
        reasons.append("excessive subdomain nesting")

    if raw_url.count("%") >= 3:
        reasons.append("heavy percent-encoding obfuscation")

    return (len(reasons) > 0, reasons)


def _label_score(label: str, brand: str) -> float:
    if not label:
        return 0.0

    if label == brand:
        return 1.0

    if brand in label:
        return 0.85

    distance = _levenshtein(label, brand)
    return max(0.0, 1 - (distance / max(len(brand), 1)))


def _lookalike_score(domain: str) -> tuple[float, str | None]:
    """
    Scores every dot-separated label in the domain against the
    brand list, not just the first label. Catches subdomain-stuffing
    patterns like 'paypal.com.evil.com' (brand as a non-registrable
    subdomain label) and 'www.paypal-secure.tk' (brand not in the
    first label). An exact label match against a brand is itself
    the signal when the full domain is not the brand's real domain
    (i.e. TLD-stripped root differs) - it is not skipped.
    """

    if not domain:
        return (0.0, None)

    labels = [label.lower() for label in domain.split(".") if label]

    if not labels:
        return (0.0, None)

    root_domain = ".".join(labels[-2:]) if len(labels) >= 2 else domain

    best_score = 0.0
    best_brand = None

    for brand in _BRANDS:
        # Skip only if this domain IS the brand's actual apex domain
        # (e.g. "paypal.com" itself, not "paypal.com.evil.com").
        if root_domain in (f"{brand}.com", f"{brand}.net", f"{brand}.org"):
            continue

        for label in labels:
            score = _label_score(label, brand)

            if score > best_score:
                best_score = score
                best_brand = brand

    return (round(best_score, 2), best_brand)


def _extract_domain(address: str | None) -> str | None:
    if not address:
        return None

    _, email_addr = parseaddr(address)

    if "@" not in email_addr:
        return None

    return email_addr.rsplit("@", 1)[-1].lower().strip()


def enrich_urls(urls: list[dict]) -> list[dict]:
    for url_entry in urls:
        is_obfuscated, reasons = _check_obfuscation(url_entry)
        lookalike_score, brand = _lookalike_score(
            url_entry.get("normalized_domain") or ""
        )

        url_entry["is_obfuscated"] = is_obfuscated
        url_entry["lookalike_score"] = lookalike_score
        url_entry["_obfuscation_reasons"] = reasons
        url_entry["_lookalike_brand"] = brand

    return urls


def analyze_url_intelligence(urls: list[dict] | None) -> list[dict]:
    findings = []

    if not urls:
        return findings

    for url_entry in urls:
        if url_entry.get("is_obfuscated"):
            reasons = url_entry.get("_obfuscation_reasons", [])
            findings.append(
                {
                    "code": "OBFUSCATED_URL",
                    "category": "url",
                    "severity": 3,
                    "confidence": 0.8,
                    "rule_weight": 15.0,
                    "contribution": 15.0,
                    "evidence_text": (
                        f"Obfuscated URL detected ({'; '.join(reasons)}): "
                        f"{url_entry.get('url')}"
                    ),
                }
            )

        lookalike_score = url_entry.get("lookalike_score", 0.0)

        if lookalike_score >= _LOOKALIKE_THRESHOLD:
            brand = url_entry.get("_lookalike_brand")
            findings.append(
                {
                    "code": "LOOKALIKE_DOMAIN",
                    "category": "url",
                    "severity": 4,
                    "confidence": round(min(lookalike_score, 0.95), 2),
                    "rule_weight": 25.0,
                    "contribution": round(25.0 * lookalike_score, 2),
                    "evidence_text": (
                        f"Domain '{url_entry.get('normalized_domain')}' "
                        f"resembles brand '{brand}' "
                        f"(similarity {lookalike_score})."
                    ),
                }
            )

    return findings


def analyze_sender_domain_lookalike(metadata: dict | None) -> list[dict]:
    """
    Checks From / Reply-To / Return-Path domains against known brands.
    A lookalike SENDER domain is a stronger phishing signal than a
    lookalike body URL, since the attacker directly controls it.
    """

    findings = []

    if not metadata:
        return findings

    header_fields = (
        ("from_addr", "From"),
        ("reply_to", "Reply-To"),
        ("return_path", "Return-Path"),
    )

    seen_domains = set()

    for field_key, field_label in header_fields:
        domain = _extract_domain(metadata.get(field_key))

        if not domain or domain in seen_domains:
            continue

        seen_domains.add(domain)

        lookalike_score, brand = _lookalike_score(domain)

        if lookalike_score >= _LOOKALIKE_THRESHOLD:
            findings.append(
                {
                    "code": "SENDER_LOOKALIKE_DOMAIN",
                    "category": "sender",
                    "severity": 5,
                    "confidence": round(min(lookalike_score, 0.95), 2),
                    "rule_weight": 30.0,
                    "contribution": round(30.0 * lookalike_score, 2),
                    "evidence_text": (
                        f"{field_label} domain '{domain}' resembles "
                        f"brand '{brand}' (similarity {lookalike_score})."
                    ),
                }
            )

    return findings