"""依根目錄 docs/contracts.md 契約 6，為 datasciocean.com 連結冪等附加標準 UTM。"""
from __future__ import annotations

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ALLOWED_HOSTS = {"datasciocean.com", "www.datasciocean.com"}
URL_RE = re.compile(r"https?://(?:www\.)?datasciocean\.com[A-Za-z0-9\-._~:/?#\[\]@!$&'()*+,;=%]*", re.IGNORECASE)
TRAILING_PUNCT = ".,;:!?)']\""


def _clean(value: str, max_len: int = 80) -> str:
    return re.sub(r"[^a-z0-9_-]", "", value.strip().lower())[:max_len]


def append_utm(
    url: str,
    *,
    source: str,
    medium: str,
    campaign: str,
    content: str | None = None,
) -> str:
    parts = urlsplit(url)
    if parts.netloc.lower() not in ALLOWED_HOSTS:
        return url
    existing = dict(parse_qsl(parts.query, keep_blank_values=True))
    if "utm_source" in existing:
        return url
    q = parse_qsl(parts.query, keep_blank_values=True)
    q.extend([
        ("utm_source", _clean(source, 48)),
        ("utm_medium", _clean(medium, 48)),
        ("utm_campaign", _clean(campaign, 80)),
    ])
    if content:
        q.append(("utm_content", _clean(content, 64)))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(q), parts.fragment))


def tag_text_urls(
    text: str,
    *,
    source: str,
    medium: str,
    campaign: str,
    content: str | None = None,
) -> str:
    if not text or "datasciocean.com" not in text.lower():
        return text

    def _repl(match: re.Match[str]) -> str:
        raw = match.group(0)
        suffix = ""
        while raw and raw[-1] in TRAILING_PUNCT:
            suffix = raw[-1] + suffix
            raw = raw[:-1]
        return append_utm(raw, source=source, medium=medium, campaign=campaign, content=content) + suffix

    return URL_RE.sub(_repl, text)
