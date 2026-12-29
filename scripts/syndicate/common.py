"""Shared stdlib utilities for content syndication scripts.

Provides:
- Pure-stdlib YAML frontmatter + Markdown body parser
- Canonical URL resolution on https://xworktech.com with UTM rejection
- Human-gate status guard blocking draft/internal/planning documents
- Stdlib HTTP JSON client
- RFC 5849 OAuth 1.0a HMAC-SHA1 Authorization header signer
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
import hashlib
import hmac
import json
from pathlib import Path
import re
import secrets
import time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

CANONICAL_BASE_URL = "https://xworktech.com"

BLOCKED_STATUSES = frozenset(
    {
        "draft",
        "planning",
        "review-draft",
        "internal",
        "reconstructed-draft-original-transcript-pending",
    }
)

_PREFIX_ROUTE_MAP: dict[tuple[str, str], str] = {
    ("CN", "docs"): "/docs",
    ("EN", "docs"): "/docs/en",
    ("CN", "content"): "/blogs",
    ("EN", "content"): "/blogs/en",
}

_H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)


class DraftBlockedError(ValueError):
    """Raised when a document's status is blocked by the human-gate guard."""


class HttpRequestError(RuntimeError):
    """Raised when an HTTP request returns a non-2xx response."""

    def __init__(self, status: int, url: str, body: str) -> None:
        self.status = status
        self.url = url
        self.body = body
        snippet = body[:500] if body else ""
        super().__init__(f"HTTP {status} from {url}: {snippet}")


@dataclass(frozen=True)
class MarkdownDocument:
    """Parsed Markdown document with frontmatter and resolved metadata."""

    path: Path
    frontmatter: dict[str, Any]
    body: str
    title: str
    description: str
    canonical_url: str
    tags: list[str]
    status: str


def _strip_inline_comment(value: str) -> str:
    """Strip an unquoted YAML inline `# comment` from a scalar string."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(value):
        if escaped:
            escaped = False
            continue
        if in_double and ch == "\\":
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or value[idx - 1].isspace():
                return value[:idx].rstrip()
    return value.rstrip()


def _parse_scalar(raw: str) -> Any:
    """Parse a single YAML scalar token using stdlib only."""
    cleaned = _strip_inline_comment(raw.strip())
    if cleaned == "" or cleaned.lower() in ("null", "~"):
        return None
    if len(cleaned) >= 2 and cleaned[0] == '"' and cleaned[-1] == '"':
        inner = cleaned[1:-1]
        # Handle common YAML double-quoted escapes
        inner = (
            inner.replace(r"\\", "\x00")
            .replace(r"\"", '"')
            .replace(r"\n", "\n")
            .replace(r"\t", "\t")
            .replace(r"\r", "\r")
            .replace("\x00", "\\")
        )
        return inner
    if len(cleaned) >= 2 and cleaned[0] == "'" and cleaned[-1] == "'":
        return cleaned[1:-1].replace("''", "'")
    lower = cleaned.lower()
    if lower == "true":
        return True
    if lower == "false":
        return False
    if re.fullmatch(r"-?[0-9]+", cleaned):
        return int(cleaned)
    return cleaned


def _parse_flow_list(raw: str) -> list[Any]:
    """Parse an inline YAML flow sequence such as `[a, "b, c", 'd']`."""
    inner = raw.strip()[1:-1].strip()
    if not inner:
        return []
    items: list[str] = []
    buf: list[str] = []
    in_single = False
    in_double = False
    escaped = False
    for ch in inner:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if in_double and ch == "\\":
            buf.append(ch)
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
            buf.append(ch)
        elif ch == '"' and not in_single:
            in_double = not in_double
            buf.append(ch)
        elif ch == "," and not in_single and not in_double:
            items.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    if buf:
        items.append("".join(buf))
    return [_parse_scalar(item) for item in items if item.strip()]


def parse_simple_yaml(yaml_text: str) -> dict[str, Any]:
    """Parse flat/list YAML frontmatter into a dict using Python stdlib only."""
    result: dict[str, Any] = {}
    lines = yaml_text.splitlines()
    idx = 0
    total = len(lines)

    while idx < total:
        line = lines[idx]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue

        # Key-value pair at top level (no leading whitespace)
        match = re.match(r"^([A-Za-z0-9_.-]+)\s*:(.*)$", line)
        if not match:
            idx += 1
            continue

        key = match.group(1)
        rest = match.group(2).strip()

        # Block scalar (`|` or `>`)
        if rest in ("|", ">", "|-", ">-", "|+", ">+"):
            style = rest[0]
            block_lines: list[str] = []
            idx += 1
            base_indent: int | None = None
            while idx < total:
                bline = lines[idx]
                if bline.strip() == "":
                    block_lines.append("")
                    idx += 1
                    continue
                indent = len(bline) - len(bline.lstrip(" "))
                if indent == 0:
                    break
                if base_indent is None:
                    base_indent = indent
                block_lines.append(bline[min(indent, base_indent) :])
                idx += 1
            if style == "|":
                text = "\n".join(block_lines).rstrip("\n")
            else:
                text = " ".join(part.strip() for part in block_lines if part.strip())
            result[key] = text
            continue

        # Inline flow list `[a, b]`
        if rest.startswith("[") and rest.endswith("]"):
            result[key] = _parse_flow_list(rest)
            idx += 1
            continue

        # Empty value: may precede a block list (`- item` with 0 or more indent)
        if rest == "" or rest.startswith("#"):
            items: list[Any] = []
            look = idx + 1
            while look < total:
                nline = lines[look]
                nstripped = nline.strip()
                if not nstripped or nstripped.startswith("#"):
                    look += 1
                    continue
                list_match = re.match(r"^\s*-\s+(.*)$", nline)
                if list_match:
                    items.append(_parse_scalar(list_match.group(1)))
                    look += 1
                    continue
                # Stop when next top-level key starts
                break
            if items:
                result[key] = items
                idx = look
            else:
                result[key] = None
                idx += 1
            continue

        result[key] = _parse_scalar(rest)
        idx += 1

    return result


def parse_markdown_text(text: str) -> tuple[dict[str, Any], str]:
    """Split a Markdown document into `(frontmatter_dict, body_markdown)`."""
    content = text.lstrip("\ufeff")
    lines = content.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return {}, content

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            end_idx = idx
            break

    if end_idx is None:
        return {}, content

    yaml_text = "".join(lines[1:end_idx])
    body = "".join(lines[end_idx + 1 :]).lstrip("\r\n")
    return parse_simple_yaml(yaml_text), body


def validate_canonical_url(url: str) -> str:
    """Validate that a canonical URL is absolute http(s) and free of UTM params."""
    cleaned = url.strip()
    if not cleaned:
        raise ValueError("Canonical URL must not be empty")
    parsed = urllib.parse.urlsplit(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Canonical URL must be an absolute http(s) URL: {cleaned}")

    for param_key, _ in urllib.parse.parse_qsl(parsed.query, keep_blank_values=True):
        if param_key.lower().startswith("utm_"):
            raise ValueError(
                f"Canonical URL must not contain UTM query parameters ({param_key}): {cleaned}"
            )
    return cleaned


def _find_repo_relative_parts(file_path: Path, repo_root: Path | None = None) -> tuple[str, ...]:
    """Return path parts relative to repo root (or anchored at CN/ or EN/)."""
    resolved = file_path.resolve() if file_path.exists() else file_path
    if repo_root is not None:
        root_resolved = repo_root.resolve() if repo_root.exists() else repo_root
        try:
            return resolved.relative_to(root_resolved).parts
        except ValueError:
            pass

    parts = resolved.parts
    for idx in range(len(parts) - 1):
        if (parts[idx], parts[idx + 1]) in _PREFIX_ROUTE_MAP:
            return parts[idx:]
    return parts


def resolve_canonical_url(
    file_path: str | Path,
    frontmatter: dict[str, Any],
    *,
    repo_root: str | Path | None = None,
    base_url: str = CANONICAL_BASE_URL,
) -> str:
    """Resolve and validate the canonical URL on https://xworktech.com.

    Mapping:
    - `CN/docs/...`    -> `/docs/.../`
    - `EN/docs/...`    -> `/docs/en/.../`
    - `CN/content/...` -> `/blogs/.../`
    - `EN/content/...` -> `/blogs/en/.../`

    Honors explicit `canonical` frontmatter (validated against UTM params)
    and `slug` frontmatter overrides.
    """
    explicit = frontmatter.get("canonical")
    if isinstance(explicit, str) and explicit.strip():
        return validate_canonical_url(explicit)

    path_obj = Path(file_path)
    root_obj = Path(repo_root) if repo_root is not None else None
    parts = _find_repo_relative_parts(path_obj, root_obj)

    if len(parts) < 3 or (parts[0], parts[1]) not in _PREFIX_ROUTE_MAP:
        raise ValueError(
            f"Cannot resolve canonical URL for path outside CN/EN docs/content: {file_path}"
        )

    route_prefix = _PREFIX_ROUTE_MAP[(parts[0], parts[1])]
    rel_parts = list(parts[2:])
    filename = rel_parts[-1]
    parent_dirs = rel_parts[:-1]
    stem = Path(filename).stem

    raw_slug = frontmatter.get("slug")
    if isinstance(raw_slug, str) and raw_slug.strip():
        cleaned_slug = raw_slug.strip().strip("/")
        if "/" in cleaned_slug:
            segments = [seg for seg in cleaned_slug.split("/") if seg]
        else:
            segments = [*parent_dirs, cleaned_slug]
    else:
        if stem.lower() in ("index", "readme"):
            segments = list(parent_dirs)
        else:
            segments = [*parent_dirs, stem]

    base = base_url.rstrip("/")
    if segments:
        url = f"{base}{route_prefix}/{'/'.join(segments)}/"
    else:
        url = f"{base}{route_prefix}/"
    return validate_canonical_url(url)


def check_publish_status(frontmatter: dict[str, Any], *, allow_draft: bool = False) -> str:
    """Enforce the human-gate status guard on frontmatter `status` / `draft`."""
    raw_status = frontmatter.get("status")
    status = str(raw_status).strip().lower() if raw_status is not None else ""
    is_draft_flag = frontmatter.get("draft") is True

    if not allow_draft:
        if status in BLOCKED_STATUSES:
            raise DraftBlockedError(
                f"Document status '{status}' is blocked by the human-gate guard. "
                "Pass --allow-draft to override explicitly."
            )
        if is_draft_flag:
            raise DraftBlockedError(
                "Document has 'draft: true' and is blocked by the human-gate guard. "
                "Pass --allow-draft to override explicitly."
            )
    return status


def _extract_fallback_title(body: str, file_path: Path) -> str:
    match = _H1_RE.search(body)
    if match:
        return match.group(1).strip()
    return file_path.stem.replace("-", " ").title()


def _extract_fallback_description(body: str) -> str:
    for block in re.split(r"\n\s*\n", body.strip()):
        cleaned = block.strip()
        if not cleaned or cleaned.startswith(("#", ">", "|", "```", "-", "*")):
            continue
        return re.sub(r"\s+", " ", cleaned)[:240]
    return ""


def _normalize_tags(raw_tags: Any) -> list[str]:
    if raw_tags is None:
        return []
    if isinstance(raw_tags, list):
        return [str(t).strip() for t in raw_tags if t is not None and str(t).strip()]
    if isinstance(raw_tags, str):
        return [t.strip() for t in raw_tags.split(",") if t.strip()]
    return [str(raw_tags).strip()]


def load_document(
    file_path: str | Path,
    *,
    allow_draft: bool = False,
    repo_root: str | Path | None = None,
    base_url: str = CANONICAL_BASE_URL,
) -> MarkdownDocument:
    """Read, parse, guard, and resolve a Markdown document."""
    path_obj = Path(file_path)
    text = path_obj.read_text(encoding="utf-8")
    frontmatter, body = parse_markdown_text(text)
    status = check_publish_status(frontmatter, allow_draft=allow_draft)
    canonical_url = resolve_canonical_url(
        path_obj,
        frontmatter,
        repo_root=repo_root,
        base_url=base_url,
    )
    raw_title = frontmatter.get("title")
    title = str(raw_title).strip() if raw_title else _extract_fallback_title(body, path_obj)
    raw_desc = frontmatter.get("description")
    description = (
        str(raw_desc).strip() if raw_desc else _extract_fallback_description(body)
    )
    tags = _normalize_tags(frontmatter.get("tags"))
    return MarkdownDocument(
        path=path_obj,
        frontmatter=frontmatter,
        body=body,
        title=title,
        description=description,
        canonical_url=canonical_url,
        tags=tags,
        status=status,
    )


def http_json_request(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    payload: Any | None = None,
    timeout: int = 30,
) -> tuple[int, Any]:
    """Perform an HTTP JSON request using Python's stdlib urllib."""
    req_headers: dict[str, str] = {
        "User-Agent": "xworktech-syndicate/1.0",
        "Accept": "application/json",
    }
    if headers:
        req_headers.update(headers)

    data: bytes | None = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json; charset=utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers=req_headers,
        method=method.upper(),
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = getattr(response, "status", response.getcode())
            raw_body = response.read().decode("utf-8", errors="replace")
            if not raw_body.strip():
                return status, {}
            try:
                return status, json.loads(raw_body)
            except json.JSONDecodeError:
                return status, {"raw": raw_body}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace") if exc.fp else str(exc)
        raise HttpRequestError(exc.code, url, err_body) from exc


def _oauth_percent_encode(value: str) -> str:
    """RFC 5849 Section 3.6 percent-encoding."""
    return urllib.parse.quote(str(value), safe="-._~")


def build_oauth1_header(
    method: str,
    url: str,
    *,
    api_key: str,
    api_secret: str,
    access_token: str,
    access_token_secret: str,
    extra_params: dict[str, str] | None = None,
    nonce: str | None = None,
    timestamp: str | None = None,
) -> str:
    """Build an RFC 5849 OAuth 1.0a HMAC-SHA1 Authorization header."""
    parsed = urllib.parse.urlsplit(url)
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    if (scheme == "http" and netloc.endswith(":80")) or (
        scheme == "https" and netloc.endswith(":443")
    ):
        netloc = netloc.rsplit(":", 1)[0]
    base_url = f"{scheme}://{netloc}{parsed.path}"

    oauth_params: dict[str, str] = {
        "oauth_consumer_key": api_key,
        "oauth_nonce": nonce if nonce is not None else secrets.token_hex(16),
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": timestamp if timestamp is not None else str(int(time.time())),
        "oauth_token": access_token,
        "oauth_version": "1.0",
    }

    sig_pairs: list[tuple[str, str]] = []
    for k, v in urllib.parse.parse_qsl(parsed.query, keep_blank_values=True):
        sig_pairs.append((_oauth_percent_encode(k), _oauth_percent_encode(v)))
    if extra_params:
        for k, v in extra_params.items():
            sig_pairs.append((_oauth_percent_encode(k), _oauth_percent_encode(v)))
    for k, v in oauth_params.items():
        sig_pairs.append((_oauth_percent_encode(k), _oauth_percent_encode(v)))

    sig_pairs.sort()
    param_string = "&".join(f"{k}={v}" for k, v in sig_pairs)
    base_string = (
        f"{method.upper()}&{_oauth_percent_encode(base_url)}"
        f"&{_oauth_percent_encode(param_string)}"
    )
    signing_key = (
        f"{_oauth_percent_encode(api_secret)}&{_oauth_percent_encode(access_token_secret)}"
    )
    digest = hmac.new(
        signing_key.encode("utf-8"),
        base_string.encode("utf-8"),
        hashlib.sha1,
    ).digest()
    oauth_params["oauth_signature"] = base64.b64encode(digest).decode("ascii")

    header_parts = [
        f'{_oauth_percent_encode(k)}="{_oauth_percent_encode(oauth_params[k])}"'
        for k in sorted(oauth_params)
    ]
    return "OAuth " + ", ".join(header_parts)
