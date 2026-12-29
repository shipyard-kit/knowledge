#!/usr/bin/env python3
"""Sync GitHub repository metadata, Discussions, and Releases (stdlib only).

Subcommands:
- `topics`:     PUT /repos/{owner}/{repo}/topics
- `discussion`: GraphQL `createDiscussion` (looks up repo + category by name)
- `release`:    POST /repos/{owner}/{repo}/releases (with optional `--ebooks-catalog`
                to render a SHA-256 checksum table from `CN/ebooks/catalog.json`)

All subcommands support `--dry-run` and exit 0 with a JSON summary when
`GITHUB_TOKEN` is unset.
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
    from syndicate.common import http_json_request, load_document
else:
    from .common import http_json_request, load_document

GITHUB_API_BASE = "https://api.github.com"
GITHUB_GQL_URL = "https://api.github.com/graphql"
MAX_GITHUB_TOPICS = 20
MAX_GITHUB_TOPIC_LEN = 50

REPO_CATEGORIES_QUERY = """
query RepoDiscussionCategories($owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    id
    discussionCategories(first: 50) {
      nodes {
        id
        name
        slug
      }
    }
  }
}
""".strip()

CREATE_DISCUSSION_MUTATION = """
mutation CreateDiscussion($input: CreateDiscussionInput!) {
  createDiscussion(input: $input) {
    discussion {
      id
      number
      url
      title
    }
  }
}
""".strip()


def _parse_owner_repo(repo: str | None) -> tuple[str, str]:
    raw = (repo or os.environ.get("GITHUB_REPOSITORY", "")).strip()
    if not raw or "/" not in raw:
        raise ValueError(
            "Repository must be specified as 'owner/repo' via --repo or GITHUB_REPOSITORY."
        )
    owner, name = raw.split("/", 1)
    if not owner or not name or "/" in name:
        raise ValueError(f"Invalid repository identifier (expected owner/repo): {raw}")
    return owner, name


def _github_headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def sanitize_github_topics(topics: list[str]) -> list[str]:
    """Sanitize repository topics: lowercase `[a-z0-9-]`, max 50 chars, max 20 items."""
    cleaned: list[str] = []
    seen: set[str] = set()
    for raw in topics:
        token = re.sub(r"[^a-z0-9-]+", "-", str(raw).lower()).strip("-")
        token = re.sub(r"-{2,}", "-", token)[:MAX_GITHUB_TOPIC_LEN].strip("-")
        if token and token not in seen:
            seen.add(token)
            cleaned.append(token)
            if len(cleaned) >= MAX_GITHUB_TOPICS:
                break
    return cleaned


def render_ebooks_checksum_table(catalog_path: str | Path) -> str:
    """Render a Markdown SHA-256 checksum table from an ebooks `catalog.json`."""
    raw_data = json.loads(Path(catalog_path).read_text(encoding="utf-8"))
    books = raw_data.get("books", [])
    release_ver = (
        raw_data.get("release", {}).get("version")
        or raw_data.get("source", {}).get("release")
        or ""
    )
    heading = (
        f"## Ebooks SHA-256 Checksums ({release_ver})"
        if release_ver
        else "## Ebooks SHA-256 Checksums"
    )
    lines = [
        heading,
        "",
        "| Book | Version | Download | SHA-256 |",
        "| --- | --- | --- | --- |",
    ]
    for book in books:
        title = str(book.get("title", "")).replace("|", r"\|")
        slug = str(book.get("slug", ""))
        version = str(book.get("version", ""))
        download = str(book.get("download", ""))
        sha256 = str(book.get("sha256", ""))
        label = f"{title} (`{slug}`)" if slug else title
        dl_cell = f"[zip]({download})" if download else "-"
        lines.append(f"| {label} | `{version}` | {dl_cell} | `{sha256}` |")
    return "\n".join(lines)


def sync_topics(
    *,
    repo: str | None = None,
    topics: list[str] | None = None,
    file_path: str | Path | None = None,
    dry_run: bool = False,
    allow_draft: bool = False,
    token: str | None = None,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Sync GitHub repository topics via `PUT /repos/{owner}/{repo}/topics`."""
    owner, name = _parse_owner_repo(repo)
    raw_topics: list[str] = list(topics or [])
    if file_path is not None:
        doc = load_document(file_path, allow_draft=allow_draft, repo_root=repo_root)
        entity = doc.frontmatter.get("entity")
        if isinstance(entity, str) and entity.strip():
            raw_topics.append(entity.strip())
        raw_topics.extend(doc.tags)

    sanitized = sanitize_github_topics(raw_topics)
    if not sanitized:
        raise ValueError("No valid GitHub topics provided via --topics or --file.")

    endpoint = f"{GITHUB_API_BASE}/repos/{owner}/{name}/topics"
    payload = {"names": sanitized}

    if dry_run:
        return {
            "channel": "github_topics",
            "status": "dry_run",
            "repo": f"{owner}/{name}",
            "endpoint": endpoint,
            "payload": payload,
        }

    resolved_token = token if token is not None else os.environ.get("GITHUB_TOKEN", "").strip()
    if not resolved_token:
        return {
            "channel": "github_topics",
            "status": "skipped",
            "reason": "GITHUB_TOKEN is not set",
            "repo": f"{owner}/{name}",
            "topics": sanitized,
        }

    status_code, response = http_json_request(
        "PUT",
        endpoint,
        headers=_github_headers(resolved_token),
        payload=payload,
    )
    return {
        "channel": "github_topics",
        "status": "updated",
        "http_status": status_code,
        "repo": f"{owner}/{name}",
        "names": response.get("names", sanitized) if isinstance(response, dict) else sanitized,
    }


def create_discussion(
    *,
    repo: str | None = None,
    file_path: str | Path | None = None,
    category: str = "Show and tell",
    title: str | None = None,
    body: str | None = None,
    dry_run: bool = False,
    allow_draft: bool = False,
    token: str | None = None,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Create a GitHub Discussion via GraphQL looking up repo and category by name."""
    owner, name = _parse_owner_repo(repo)
    canonical_url = ""
    if file_path is not None:
        doc = load_document(file_path, allow_draft=allow_draft, repo_root=repo_root)
        canonical_url = doc.canonical_url
        resolved_title = title or doc.title
        resolved_body = body or (
            f"Canonical: {doc.canonical_url}\n\n{doc.body}"
        )
    else:
        if not title or not body:
            raise ValueError("Provide --file or both --title and --body for discussion.")
        resolved_title = title
        resolved_body = body

    if dry_run:
        return {
            "channel": "github_discussion",
            "status": "dry_run",
            "repo": f"{owner}/{name}",
            "category": category,
            "canonical_url": canonical_url,
            "endpoint": GITHUB_GQL_URL,
            "payload": {
                "title": resolved_title,
                "category": category,
                "body": resolved_body,
            },
        }

    resolved_token = token if token is not None else os.environ.get("GITHUB_TOKEN", "").strip()
    if not resolved_token:
        return {
            "channel": "github_discussion",
            "status": "skipped",
            "reason": "GITHUB_TOKEN is not set",
            "repo": f"{owner}/{name}",
            "category": category,
            "canonical_url": canonical_url,
        }

    headers = _github_headers(resolved_token)
    _, lookup_resp = http_json_request(
        "POST",
        GITHUB_GQL_URL,
        headers=headers,
        payload={
            "query": REPO_CATEGORIES_QUERY,
            "variables": {"owner": owner, "name": name},
        },
    )
    if isinstance(lookup_resp, dict) and lookup_resp.get("errors"):
        raise RuntimeError(
            f"GitHub GraphQL lookup error: {json.dumps(lookup_resp['errors'])}"
        )

    repo_node = (lookup_resp.get("data") or {}).get("repository") or {}
    repo_id = repo_node.get("id")
    categories = (repo_node.get("discussionCategories") or {}).get("nodes") or []
    if not repo_id:
        raise RuntimeError(f"Repository {owner}/{name} not found via GraphQL.")

    target_lower = category.strip().lower()
    matched_cat = next(
        (
            cat
            for cat in categories
            if str(cat.get("name", "")).strip().lower() == target_lower
            or str(cat.get("slug", "")).strip().lower() == target_lower
        ),
        None,
    )
    if matched_cat is None:
        available = [cat.get("name", "") for cat in categories]
        raise ValueError(
            f"Discussion category '{category}' not found in {owner}/{name}. "
            f"Available: {', '.join(available)}"
        )

    status_code, create_resp = http_json_request(
        "POST",
        GITHUB_GQL_URL,
        headers=headers,
        payload={
            "query": CREATE_DISCUSSION_MUTATION,
            "variables": {
                "input": {
                    "repositoryId": repo_id,
                    "categoryId": matched_cat["id"],
                    "title": resolved_title,
                    "body": resolved_body,
                }
            },
        },
    )
    if isinstance(create_resp, dict) and create_resp.get("errors"):
        raise RuntimeError(
            f"GitHub GraphQL createDiscussion error: {json.dumps(create_resp['errors'])}"
        )

    discussion = (
        ((create_resp.get("data") or {}).get("createDiscussion") or {}).get("discussion") or {}
    )
    return {
        "channel": "github_discussion",
        "status": "created",
        "http_status": status_code,
        "repo": f"{owner}/{name}",
        "category": matched_cat.get("name"),
        "id": discussion.get("id"),
        "number": discussion.get("number"),
        "url": discussion.get("url"),
        "canonical_url": canonical_url,
    }


def create_release(
    *,
    tag: str,
    repo: str | None = None,
    name: str | None = None,
    file_path: str | Path | None = None,
    ebooks_catalog: str | Path | None = None,
    draft: bool = False,
    prerelease: bool = False,
    target_commitish: str | None = None,
    dry_run: bool = False,
    allow_draft: bool = False,
    token: str | None = None,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    """Create a GitHub Release via `POST /repos/{owner}/{repo}/releases`."""
    owner, repo_name = _parse_owner_repo(repo)
    clean_tag = tag.strip()
    if not clean_tag:
        raise ValueError("--tag must be a non-empty string.")

    body_parts: list[str] = []
    canonical_url = ""
    doc_title: str | None = None

    if file_path is not None:
        doc = load_document(file_path, allow_draft=allow_draft, repo_root=repo_root)
        canonical_url = doc.canonical_url
        doc_title = doc.title
        body_parts.append(f"Canonical: {doc.canonical_url}\n\n{doc.body}")

    if ebooks_catalog is not None:
        body_parts.append(render_ebooks_checksum_table(ebooks_catalog))

    release_body = "\n\n".join(part for part in body_parts if part.strip())
    release_name = name.strip() if name and name.strip() else (doc_title or clean_tag)

    payload: dict[str, Any] = {
        "tag_name": clean_tag,
        "name": release_name,
        "body": release_body,
        "draft": bool(draft),
        "prerelease": bool(prerelease),
    }
    if target_commitish:
        payload["target_commitish"] = target_commitish

    endpoint = f"{GITHUB_API_BASE}/repos/{owner}/{repo_name}/releases"

    if dry_run:
        return {
            "channel": "github_release",
            "status": "dry_run",
            "repo": f"{owner}/{repo_name}",
            "tag": clean_tag,
            "canonical_url": canonical_url,
            "endpoint": endpoint,
            "payload": payload,
        }

    resolved_token = token if token is not None else os.environ.get("GITHUB_TOKEN", "").strip()
    if not resolved_token:
        return {
            "channel": "github_release",
            "status": "skipped",
            "reason": "GITHUB_TOKEN is not set",
            "repo": f"{owner}/{repo_name}",
            "tag": clean_tag,
            "canonical_url": canonical_url,
        }

    status_code, response = http_json_request(
        "POST",
        endpoint,
        headers=_github_headers(resolved_token),
        payload=payload,
    )
    return {
        "channel": "github_release",
        "status": "draft_created" if draft else "published",
        "http_status": status_code,
        "repo": f"{owner}/{repo_name}",
        "tag": clean_tag,
        "id": response.get("id") if isinstance(response, dict) else None,
        "url": response.get("html_url") if isinstance(response, dict) else None,
        "canonical_url": canonical_url,
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Sync GitHub repository topics, discussions, and releases."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # topics
    p_topics = subparsers.add_parser("topics", help="Update repository topics.")
    p_topics.add_argument("--repo", help="Target repository in owner/repo format.")
    p_topics.add_argument("--topics", help="Comma-separated list of topics.")
    p_topics.add_argument("--file", help="Optional Markdown file to extract tags/entity from.")
    p_topics.add_argument("--dry-run", action="store_true")
    p_topics.add_argument("--allow-draft", action="store_true")

    # discussion
    p_disc = subparsers.add_parser("discussion", help="Create a GitHub Discussion.")
    p_disc.add_argument("file", nargs="?", help="Path to Markdown document.")
    p_disc.add_argument("--file", dest="file_flag", help="Path to Markdown document.")
    p_disc.add_argument("--repo", help="Target repository in owner/repo format.")
    p_disc.add_argument(
        "--category",
        default="Show and tell",
        help="Discussion category name or slug (default: 'Show and tell').",
    )
    p_disc.add_argument("--title", help="Optional title override.")
    p_disc.add_argument("--body", help="Optional body override.")
    p_disc.add_argument("--dry-run", action="store_true")
    p_disc.add_argument("--allow-draft", action="store_true")

    # release
    p_rel = subparsers.add_parser("release", help="Create a GitHub Release.")
    p_rel.add_argument("--repo", help="Target repository in owner/repo format.")
    p_rel.add_argument("--tag", required=True, help="Release tag name (e.g. v2026.12.29).")
    p_rel.add_argument("--name", help="Optional release title.")
    p_rel.add_argument("--file", help="Optional Markdown file for release notes.")
    p_rel.add_argument(
        "--ebooks-catalog",
        help="Optional path to ebooks catalog.json to append a SHA-256 checksum table.",
    )
    p_rel.add_argument("--draft", action="store_true", help="Create as draft release.")
    p_rel.add_argument("--prerelease", action="store_true", help="Mark as prerelease.")
    p_rel.add_argument("--target-commitish", help="Optional commit/branch for the tag.")
    p_rel.add_argument("--dry-run", action="store_true")
    p_rel.add_argument("--allow-draft", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "topics":
        topics_list = (
            [t.strip() for t in args.topics.split(",") if t.strip()]
            if args.topics
            else []
        )
        result = sync_topics(
            repo=args.repo,
            topics=topics_list,
            file_path=args.file,
            dry_run=args.dry_run,
            allow_draft=args.allow_draft,
        )
    elif args.command == "discussion":
        target = args.file_flag or args.file
        result = create_discussion(
            repo=args.repo,
            file_path=target,
            category=args.category,
            title=args.title,
            body=args.body,
            dry_run=args.dry_run,
            allow_draft=args.allow_draft,
        )
    elif args.command == "release":
        result = create_release(
            tag=args.tag,
            repo=args.repo,
            name=args.name,
            file_path=args.file,
            ebooks_catalog=args.ebooks_catalog,
            draft=args.draft,
            prerelease=args.prerelease,
            target_commitish=args.target_commitish,
            dry_run=args.dry_run,
            allow_draft=args.allow_draft,
        )
    else:
        parser.error(f"Unknown command: {args.command}")

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
