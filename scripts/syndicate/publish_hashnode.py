#!/usr/bin/env python3
"""Publish a Markdown document to Hashnode via GraphQL API (stdlib only).

Defaults to `createDraft` mutation unless `--publish` (`publishPost`) is passed.
Sets `originalArticleURL` to the clean canonical URL.
Gracefully exits 0 with a JSON summary if credentials are unset.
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

HASHNODE_GQL_URL = "https://gql.hashnode.com"
MAX_HASHNODE_TAGS = 5

CREATE_DRAFT_MUTATION = """
mutation CreateDraft($input: CreateDraftInput!) {
  createDraft(input: $input) {
    draft {
      id
      slug
      title
      canonicalUrl
    }
  }
}
""".strip()

PUBLISH_POST_MUTATION = """
mutation PublishPost($input: PublishPostInput!) {
  publishPost(input: $input) {
    post {
      id
      slug
      title
      url
    }
  }
}
""".strip()


def sanitize_hashnode_tags(tags: list[str]) -> list[dict[str, str]]:
    """Build Hashnode `{slug, name}` tag objects (max 5)."""
    result: list[dict[str, str]] = []
    seen: set[str] = set()
    for raw in tags:
        name = str(raw).strip()
        slug = re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-")
        if slug and slug not in seen:
            seen.add(slug)
            result.append({"slug": slug, "name": name})
            if len(result) >= MAX_HASHNODE_TAGS:
                break
    return result


def build_hashnode_payload(
    doc: MarkdownDocument,
    *,
    publication_id: str,
    publish: bool = False,
) -> dict[str, Any]:
    """Build the Hashnode GraphQL request payload."""
    input_obj: dict[str, Any] = {
        "publicationId": publication_id,
        "title": doc.title,
        "contentMarkdown": doc.body,
        "originalArticleURL": doc.canonical_url,
    }
    if doc.description:
        input_obj["subtitle"] = doc.description[:250]
    tags = sanitize_hashnode_tags(doc.tags)
    if tags:
        input_obj["tags"] = tags

    query = PUBLISH_POST_MUTATION if publish else CREATE_DRAFT_MUTATION
    return {
        "query": query,
        "variables": {"input": input_obj},
    }


def publish_to_hashnode(
    file_path: str | Path,
    *,
    publish: bool = False,
    dry_run: bool = False,
    allow_draft: bool = False,
    token: str | None = None,
    publication_id: str | None = None,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Load a Markdown document and publish (or dry-run/no-op) to Hashnode."""
    doc = load_document(file_path, allow_draft=allow_draft, repo_root=repo_root)
    resolved_token = (
        token if token is not None else os.environ.get("HASHNODE_TOKEN", "").strip()
    )
    resolved_pub_id = (
        publication_id
        if publication_id is not None
        else os.environ.get("HASHNODE_PUBLICATION_ID", "").strip()
    )
    mutation_name = "publishPost" if publish else "createDraft"

    if dry_run:
        payload = build_hashnode_payload(
            doc,
            publication_id=resolved_pub_id or "<HASHNODE_PUBLICATION_ID>",
            publish=publish,
        )
        return {
            "channel": "hashnode",
            "status": "dry_run",
            "mutation": mutation_name,
            "canonical_url": doc.canonical_url,
            "endpoint": HASHNODE_GQL_URL,
            "payload": payload,
        }

    missing: list[str] = []
    if not resolved_token:
        missing.append("HASHNODE_TOKEN")
    if not resolved_pub_id:
        missing.append("HASHNODE_PUBLICATION_ID")
    if missing:
        return {
            "channel": "hashnode",
            "status": "skipped",
            "reason": f"{', '.join(missing)} not set",
            "mutation": mutation_name,
            "canonical_url": doc.canonical_url,
        }

    payload = build_hashnode_payload(
        doc,
        publication_id=resolved_pub_id,
        publish=publish,
    )
    status_code, response = http_json_request(
        "POST",
        HASHNODE_GQL_URL,
        headers={"Authorization": f"Bearer {resolved_token}"},
        payload=payload,
    )
    if isinstance(response, dict) and response.get("errors"):
        raise RuntimeError(f"Hashnode GraphQL error: {json.dumps(response['errors'])}")

    data = response.get("data", {}) if isinstance(response, dict) else {}
    node_key = "post" if publish else "draft"
    node = data.get(mutation_name, {}).get(node_key, {}) if isinstance(data, dict) else {}
    return {
        "channel": "hashnode",
        "status": "published" if publish else "draft_created",
        "mutation": mutation_name,
        "http_status": status_code,
        "id": node.get("id"),
        "slug": node.get("slug"),
        "url": node.get("url") or node.get("canonicalUrl"),
        "canonical_url": doc.canonical_url,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Syndicate a Markdown document to Hashnode via GraphQL API."
    )
    parser.add_argument("file", nargs="?", help="Path to the Markdown document.")
    parser.add_argument("--file", dest="file_flag", help="Path to the Markdown document.")
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Publish live via publishPost (default uses createDraft).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate document and print GraphQL payload without making network requests.",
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
    if not target:
        parser.error("A Markdown file path is required (positional or --file).")

    result = publish_to_hashnode(
        target,
        publish=args.publish,
        dry_run=args.dry_run,
        allow_draft=args.allow_draft,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
