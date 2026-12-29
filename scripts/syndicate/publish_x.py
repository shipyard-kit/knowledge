#!/usr/bin/env python3
"""Publish a factual post to X (Twitter) via X API v2 (stdlib only).

Supports:
- OAuth 2.0 User Context Bearer (`X_BEARER_USER_TOKEN`, or `X_ACCESS_TOKEN` without `X_API_KEY`)
- OAuth 1.0a HMAC-SHA1 (`X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_TOKEN_SECRET`)

Enforces <= 280 weighted characters with every HTTP(S) URL counted as 23 chars (`t.co`).
Gracefully exits 0 with a JSON summary if credentials are unset.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Mapping

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from syndicate.common import build_oauth1_header, http_json_request, load_document
else:
    from .common import build_oauth1_header, http_json_request, load_document

X_TWEETS_URL = "https://api.x.com/2/tweets"
MAX_X_CHARS = 280
TCO_URL_LENGTH = 23

_URL_RE = re.compile(r"https?://[^\s]+")
_MD_LINK_URL_RE = re.compile(r"\[([^\]]+)\]\(\s*https?://[^)\s]+\s*\)")
_PAREN_URL_RE = re.compile(r"\(\s*https?://[^)\s]+\s*\)|（\s*https?://[^）\s]+\s*）")
_BARE_URL_RE = re.compile(r"https?://[^\s)）,.;:!?]+")
_EMPTY_PAREN_RE = re.compile(r"\(\s*\)|（\s*）")


def _strip_inline_urls(text: str) -> str:
    """Remove inline URLs from prose without leaving dangling parentheses or spacing."""
    cleaned = _MD_LINK_URL_RE.sub(r"\1", text)
    cleaned = _PAREN_URL_RE.sub("", cleaned)
    cleaned = _BARE_URL_RE.sub("", cleaned)
    cleaned = _EMPTY_PAREN_RE.sub("", cleaned)
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def measure_x_length(text: str) -> int:
    """Calculate X character length counting each http(s) URL as 23 chars (t.co)."""
    total = 0
    pos = 0
    for match in _URL_RE.finditer(text):
        total += match.start() - pos
        total += TCO_URL_LENGTH
        pos = match.end()
    total += len(text) - pos
    return total


def _truncate_plain(text: str, max_len: int) -> str:
    """Truncate plain text cleanly to fit within `max_len` characters."""
    if max_len <= 0:
        return ""
    if len(text) <= max_len:
        return text
    if max_len == 1:
        return "…"
    cut = text[: max_len - 1].rstrip()
    # Avoid cutting in the middle of a word when whitespace is reasonably close
    if " " in cut and len(cut) > 20:
        last_space = cut.rfind(" ")
        if last_space >= max_len // 2:
            cut = cut[:last_space].rstrip(" ,;:-")
    return f"{cut}…"


def build_tweet_text(
    title: str,
    description: str,
    canonical_url: str,
    *,
    custom_text: str | None = None,
) -> str:
    """Build factual, non-promotional X post text within 280 t.co-weighted chars."""
    if custom_text is not None and custom_text.strip():
        text = custom_text.strip()
        weighted = measure_x_length(text)
        if weighted > MAX_X_CHARS:
            raise ValueError(
                f"Custom X text exceeds {MAX_X_CHARS} weighted characters ({weighted} chars)."
            )
        return text

    clean_title = re.sub(r"\s+", " ", title).strip()
    clean_desc = re.sub(r"\s+", " ", description).strip()

    # URL always counts as 23 chars plus "\n\n" separator (2 chars)
    url_block_len = 2 + TCO_URL_LENGTH
    budget_for_body = MAX_X_CHARS - url_block_len

    # Try title + description + URL
    if clean_desc and clean_desc.lower() != clean_title.lower():
        candidate_full = f"{clean_title}\n\n{clean_desc}\n\n{canonical_url}"
        if measure_x_length(candidate_full) <= MAX_X_CHARS:
            return candidate_full

        # If title fits with room for a meaningful description excerpt (>= 40 chars)
        title_len = measure_x_length(clean_title)
        remaining_for_desc = budget_for_body - title_len - 2
        if remaining_for_desc >= 40:
            # Strip embedded URLs from description before truncating so length is exact
            desc_no_urls = _strip_inline_urls(clean_desc)
            if desc_no_urls:
                short_desc = _truncate_plain(desc_no_urls, remaining_for_desc)
                candidate = f"{clean_title}\n\n{short_desc}\n\n{canonical_url}"
                if measure_x_length(candidate) <= MAX_X_CHARS:
                    return candidate

    # Fallback: title + URL (truncating title if necessary)
    if measure_x_length(clean_title) > budget_for_body:
        clean_title = _truncate_plain(clean_title, budget_for_body)
    return f"{clean_title}\n\n{canonical_url}"


def resolve_x_auth(env: Mapping[str, str] | None = None) -> dict[str, str] | None:
    """Resolve X API authentication mode from environment variables.

    Returns a dict with `mode`: `"oauth1"` or `"oauth2_bearer"`, or `None` if unset.
    """
    source = env if env is not None else os.environ
    api_key = source.get("X_API_KEY", "").strip()
    api_secret = source.get("X_API_SECRET", "").strip()
    access_token = source.get("X_ACCESS_TOKEN", "").strip()
    access_token_secret = source.get("X_ACCESS_TOKEN_SECRET", "").strip()
    bearer_user_token = source.get("X_BEARER_USER_TOKEN", "").strip()

    if api_key and api_secret and access_token and access_token_secret:
        return {
            "mode": "oauth1",
            "api_key": api_key,
            "api_secret": api_secret,
            "access_token": access_token,
            "access_token_secret": access_token_secret,
        }

    if bearer_user_token:
        return {
            "mode": "oauth2_bearer",
            "token": bearer_user_token,
        }

    if access_token and not api_key:
        return {
            "mode": "oauth2_bearer",
            "token": access_token,
        }

    return None


def build_x_auth_header(
    auth: dict[str, str],
    *,
    method: str = "POST",
    url: str = X_TWEETS_URL,
) -> str:
    """Construct the HTTP Authorization header for X API v2."""
    if auth["mode"] == "oauth2_bearer":
        return f"Bearer {auth['token']}"
    if auth["mode"] == "oauth1":
        return build_oauth1_header(
            method,
            url,
            api_key=auth["api_key"],
            api_secret=auth["api_secret"],
            access_token=auth["access_token"],
            access_token_secret=auth["access_token_secret"],
        )
    raise ValueError(f"Unsupported X auth mode: {auth.get('mode')}")


def publish_to_x(
    file_path: str | Path | None = None,
    *,
    custom_text: str | None = None,
    dry_run: bool = False,
    allow_draft: bool = False,
    env: Mapping[str, str] | None = None,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Build and publish (or dry-run/no-op) an X post."""
    canonical_url = ""
    if file_path is not None:
        doc = load_document(file_path, allow_draft=allow_draft, repo_root=repo_root)
        canonical_url = doc.canonical_url
        tweet_text = build_tweet_text(
            doc.title,
            doc.description,
            doc.canonical_url,
            custom_text=custom_text,
        )
    elif custom_text and custom_text.strip():
        tweet_text = build_tweet_text("", "", "", custom_text=custom_text)
    else:
        raise ValueError("Either a Markdown file path or --text must be provided.")

    weighted_len = measure_x_length(tweet_text)
    auth = resolve_x_auth(env)
    payload = {"text": tweet_text}

    if dry_run:
        return {
            "channel": "x",
            "status": "dry_run",
            "auth_mode": auth["mode"] if auth else "none",
            "weighted_length": weighted_len,
            "canonical_url": canonical_url,
            "endpoint": X_TWEETS_URL,
            "payload": payload,
        }

    if auth is None:
        return {
            "channel": "x",
            "status": "skipped",
            "reason": "X API credentials are not set",
            "weighted_length": weighted_len,
            "canonical_url": canonical_url,
        }

    auth_header = build_x_auth_header(auth, method="POST", url=X_TWEETS_URL)
    status_code, response = http_json_request(
        "POST",
        X_TWEETS_URL,
        headers={"Authorization": auth_header},
        payload=payload,
    )
    data = response.get("data", {}) if isinstance(response, dict) else {}
    tweet_id = data.get("id") if isinstance(data, dict) else None
    return {
        "channel": "x",
        "status": "published",
        "auth_mode": auth["mode"],
        "http_status": status_code,
        "id": tweet_id,
        "weighted_length": weighted_len,
        "canonical_url": canonical_url,
        "text": tweet_text,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Syndicate a factual summary to X via X API v2."
    )
    parser.add_argument("file", nargs="?", help="Path to the Markdown document.")
    parser.add_argument("--file", dest="file_flag", help="Path to the Markdown document.")
    parser.add_argument(
        "--text",
        dest="custom_text",
        help="Optional explicit post text override (must be <= 280 weighted chars).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate document and print tweet payload without making network requests.",
    )
    parser.add_argument(
        "--allow-draft",
        action="store_true",
        help="Override the human-gate status guard for draft/planning/internal documents.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    target = args.file_flag or args.file
    if not target and not args.custom_text:
        parser.error("Provide a Markdown file path (positional or --file) or --text.")

    result = publish_to_x(
        target,
        custom_text=args.custom_text,
        dry_run=args.dry_run,
        allow_draft=args.allow_draft,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
