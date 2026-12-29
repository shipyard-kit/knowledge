#!/usr/bin/env python3
"""Publish a Markdown document to Dev.to via the Forem REST API (stdlib only).

Defaults to draft mode (`published: false`) unless `--publish` is explicitly set.
Gracefully exits 0 with a JSON summary if `DEVTO_API_KEY` is unset.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from syndicate.common import MarkdownDocument, http_json_request, load_document
else:
    from .common import MarkdownDocument, http_json_request, load_document

DEVTO_ARTICLES_URL = "https://dev.to/api/articles"
MAX_DEVTO_TAGS = 4
MAX_DEVTO_TAG_LEN = 30


def sanitize_devto_tags(tags: list[str]) -> list[str]:
    """Sanitize tags for Dev.to: max 4, lowercase ASCII alphanumeric only."""
    cleaned: list[str] = []
    seen: set[str] = set()
    for raw in tags:
        token = re.sub(r"[^a-z0-9]", "", str(raw).lower())[:MAX_DEVTO_TAG_LEN]
        if token and token not in seen:
            seen.add(token)
            cleaned.append(token)
            if len(cleaned) >= MAX_DEVTO_TAGS:
                break
    return cleaned


def build_devto_payload(
    doc: MarkdownDocument,
    *,
    publish: bool = False,
    series: str | None = None,
    organization_id: int | None = None,
) -> dict[str, Any]:
    """Build the Forem `POST /api/articles` JSON payload."""
    article: dict[str, Any] = {
        "title": doc.title,
        "body_markdown": doc.body,
        "published": bool(publish),
        "canonical_url": doc.canonical_url,
        "tags": sanitize_devto_tags(doc.tags),
    }
    if doc.description:
        article["description"] = doc.description
    if series:
        article["series"] = series
    if organization_id is not None:
        article["organization_id"] = organization_id
    return {"article": article}


def publish_to_devto(
    file_path: str | Path,
    *,
    publish: bool = False,
    dry_run: bool = False,
    allow_draft: bool = False,
    series: str | None = None,
    organization_id: int | None = None,
    api_key: str | None = None,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Load a Markdown document and publish (or dry-run/no-op) to Dev.to."""
    doc = load_document(file_path, allow_draft=allow_draft, repo_root=repo_root)
    payload = build_devto_payload(
        doc,
        publish=publish,
        series=series,
        organization_id=organization_id,
    )

    if dry_run:
        return {
            "channel": "devto",
            "status": "dry_run",
            "published": bool(publish),
            "canonical_url": doc.canonical_url,
            "tags": payload["article"]["tags"],
            "endpoint": DEVTO_ARTICLES_URL,
            "payload": payload,
        }

    resolved_key = api_key if api_key is not None else os.environ.get("DEVTO_API_KEY", "").strip()
    if not resolved_key:
        return {
            "channel": "devto",
            "status": "skipped",
            "reason": "DEVTO_API_KEY is not set",
            "published": bool(publish),
            "canonical_url": doc.canonical_url,
        }

    status_code, response = http_json_request(
        "POST",
        DEVTO_ARTICLES_URL,
        headers={"api-key": resolved_key},
        payload=payload,
    )
    return {
        "channel": "devto",
        "status": "published" if publish else "draft_created",
        "http_status": status_code,
        "id": response.get("id") if isinstance(response, dict) else None,
        "url": response.get("url") if isinstance(response, dict) else None,
        "canonical_url": doc.canonical_url,
        "tags": payload["article"]["tags"],
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Syndicate a Markdown document to Dev.to via Forem REST API."
    )
    parser.add_argument("file", nargs="?", help="Path to the Markdown document.")
    parser.add_argument("--file", dest="file_flag", help="Path to the Markdown document.")
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Publish live immediately (default creates a draft with published: false).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate document and print payload summary without making network requests.",
    )
    parser.add_argument(
        "--allow-draft",
        action="store_true",
        help="Override the human-gate status guard for draft/planning/internal documents.",
    )
    parser.add_argument("--series", help="Optional Dev.to series name.")
    parser.add_argument("--organization-id", type=int, help="Optional Dev.to organization ID.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    target = args.file_flag or args.file
    if not target:
        parser.error("A Markdown file path is required (positional or --file).")

    result = publish_to_devto(
        target,
        publish=args.publish,
        dry_run=args.dry_run,
        allow_draft=args.allow_draft,
        series=args.series,
        organization_id=args.organization_id,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
