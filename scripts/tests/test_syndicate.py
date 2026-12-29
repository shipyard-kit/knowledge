"""Comprehensive unittest suite for scripts/syndicate/* (pure stdlib)."""

from __future__ import annotations

import base64
import contextlib
import hashlib
import hmac
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
import urllib.error

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from syndicate import common, publish_devto, publish_hashnode, publish_x, sync_github_meta


class _FakeHTTPResponse:
    def __init__(self, status: int, body: dict | str) -> None:
        self.status = status
        self._raw = (
            json.dumps(body).encode("utf-8") if isinstance(body, dict) else body.encode("utf-8")
        )

    def read(self) -> bytes:
        return self._raw

    def getcode(self) -> int:
        return self.status

    def __enter__(self) -> "_FakeHTTPResponse":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


def _write_doc(root: Path, rel_path: str, content: str) -> Path:
    target = root / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target


class TestCommon(unittest.TestCase):
    def test_parse_markdown_frontmatter_variants(self) -> None:
        text = (
            "\ufeff---\n"
            'title: "Quoted \\"Title\\" Here"\n'
            "subtitle: 'Single''s quote'\n"
            "entity: xworkmate  # inline comment\n"
            "noindex: false\n"
            "order: 42\n"
            "tags:\n"
            "- xworkmate\n"
            "- deepseek-harness\n"
            "alt_tags: [alpha, \"beta, gamma\", 'delta']\n"
            "summary: >\n"
            "  First line\n"
            "  second line\n"
            "---\n\n"
            "# Heading\n\nBody paragraph.\n"
        )
        fm, body = common.parse_markdown_text(text)
        self.assertEqual(fm["title"], 'Quoted "Title" Here')
        self.assertEqual(fm["subtitle"], "Single's quote")
        self.assertEqual(fm["entity"], "xworkmate")
        self.assertIs(fm["noindex"], False)
        self.assertEqual(fm["order"], 42)
        self.assertEqual(fm["tags"], ["xworkmate", "deepseek-harness"])
        self.assertEqual(fm["alt_tags"], ["alpha", "beta, gamma", "delta"])
        self.assertEqual(fm["summary"], "First line second line")
        self.assertTrue(body.startswith("# Heading"))

    def test_parse_markdown_without_frontmatter(self) -> None:
        fm, body = common.parse_markdown_text("# Solo Title\n\nHello world.\n")
        self.assertEqual(fm, {})
        self.assertIn("# Solo Title", body)

    def test_canonical_url_mappings(self) -> None:
        cases = [
            ("CN/docs/xconnect-zero/overview.md", {}, "https://xworktech.com/docs/xconnect-zero/overview/"),
            ("EN/docs/xworkmate/agent-plugin-center.md", {}, "https://xworktech.com/docs/en/xworkmate/agent-plugin-center/"),
            ("CN/content/01-id-security/oidc.md", {}, "https://xworktech.com/blogs/01-id-security/oidc/"),
            ("EN/content/01-id-security/oidc.md", {}, "https://xworktech.com/blogs/en/01-id-security/oidc/"),
            ("CN/docs/xconnect-zero/README.md", {}, "https://xworktech.com/docs/xconnect-zero/"),
            (
                "CN/docs/xconnect-zero/01-arch.md",
                {"slug": "control-data-plane"},
                "https://xworktech.com/docs/xconnect-zero/control-data-plane/",
            ),
            (
                "EN/content/01-id-security/oidc.md",
                {"slug": "security/oidc-guide"},
                "https://xworktech.com/blogs/en/security/oidc-guide/",
            ),
            (
                "CN/docs/anything.md",
                {"canonical": "https://xworktech.com/custom/path/"},
                "https://xworktech.com/custom/path/",
            ),
        ]
        for rel, fm, expected in cases:
            with self.subTest(rel=rel, fm=fm):
                self.assertEqual(common.resolve_canonical_url(rel, fm), expected)

    def test_canonical_url_rejects_utm_and_invalid_schemes(self) -> None:
        for bad in (
            "https://xworktech.com/docs/test/?utm_source=x",
            "https://xworktech.com/docs/test/?foo=bar&UTM_MEDIUM=social",
            "https://xworktech.com/docs/test/?utm_campaign=launch",
            "ftp://xworktech.com/docs/test/",
            "/relative/path/",
            "",
        ):
            with self.subTest(url=bad):
                with self.assertRaises(ValueError):
                    common.validate_canonical_url(bad)

        with self.assertRaises(ValueError):
            common.resolve_canonical_url(
                "CN/docs/foo.md",
                {"canonical": "https://xworktech.com/docs/foo/?utm_source=devto"},
            )

    def test_human_gate_status_guard(self) -> None:
        for blocked in (
            "draft",
            "DRAFT",
            "planning",
            "review-draft",
            "internal",
            "reconstructed-draft-original-transcript-pending",
        ):
            with self.subTest(status=blocked):
                with self.assertRaises(common.DraftBlockedError):
                    common.check_publish_status({"status": blocked}, allow_draft=False)
                # Explicit override succeeds
                self.assertEqual(
                    common.check_publish_status({"status": blocked}, allow_draft=True),
                    blocked.lower(),
                )

        with self.assertRaises(common.DraftBlockedError):
            common.check_publish_status({"status": "published", "draft": True}, allow_draft=False)

        self.assertEqual(common.check_publish_status({"status": "published"}), "published")
        self.assertEqual(common.check_publish_status({"status": "review"}), "review")

    def test_oauth1_header_format_and_signature(self) -> None:
        # Verify deterministic RFC 5849 signature calculation
        header = common.build_oauth1_header(
            "POST",
            "https://api.x.com/2/tweets",
            api_key="ckey",
            api_secret="csec",
            access_token="tok",
            access_token_secret="tsec",
            nonce="fixednonce123",
            timestamp="1700000000",
        )
        self.assertTrue(header.startswith("OAuth "))
        for required_key in (
            'oauth_consumer_key="ckey"',
            'oauth_nonce="fixednonce123"',
            'oauth_signature_method="HMAC-SHA1"',
            'oauth_timestamp="1700000000"',
            'oauth_token="tok"',
            'oauth_version="1.0"',
            'oauth_signature="',
        ):
            self.assertIn(required_key, header)

        # Independently compute expected HMAC-SHA1 signature
        param_str = (
            "oauth_consumer_key=ckey&oauth_nonce=fixednonce123"
            "&oauth_signature_method=HMAC-SHA1&oauth_timestamp=1700000000"
            "&oauth_token=tok&oauth_version=1.0"
        )
        base_str = (
            "POST&https%3A%2F%2Fapi.x.com%2F2%2Ftweets&"
            + common._oauth_percent_encode(param_str)
        )
        expected_sig = base64.b64encode(
            hmac.new(b"csec&tsec", base_str.encode("utf-8"), hashlib.sha1).digest()
        ).decode("ascii")
        self.assertIn(
            f'oauth_signature="{common._oauth_percent_encode(expected_sig)}"',
            header,
        )

    def test_http_json_request_success_and_error(self) -> None:
        with mock.patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(201, {"id": 99})):
            status, data = common.http_json_request(
                "POST", "https://example.com/api", payload={"a": 1}
            )
        self.assertEqual(status, 201)
        self.assertEqual(data, {"id": 99})

        err = urllib.error.HTTPError(
            "https://example.com/api",
            422,
            "Unprocessable",
            hdrs=None,
            fp=io.BytesIO(b'{"error":"bad"}'),
        )
        try:
            with mock.patch("urllib.request.urlopen", side_effect=err):
                with self.assertRaises(common.HttpRequestError) as ctx:
                    common.http_json_request("POST", "https://example.com/api", payload={})
            self.assertEqual(ctx.exception.status, 422)
            self.assertIn("bad", ctx.exception.body)
        finally:
            err.close()


class TestPublishDevto(unittest.TestCase):
    def test_tag_sanitization(self) -> None:
        raw = [
            "GitHub Actions",
            "xworkmate",
            "DeepSeek-Harness!",
            "零信任",
            "xworkmate",
            "cloud_native",
            "extra-fifth-tag",
        ]
        self.assertEqual(
            publish_devto.sanitize_devto_tags(raw),
            ["githubactions", "xworkmate", "deepseekharness", "cloudnative"],
        )

    def test_dry_run_default_draft_and_publish(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = _write_doc(
                root,
                "EN/docs/xworkmate/demo.md",
                "---\ntitle: Demo Guide\ndescription: Short summary\nstatus: published\ntags:\n  - Go-Lang\n  - DevOps\n---\n\n# Demo Guide\n\nBody.\n",
            )
            res_draft = publish_devto.publish_to_devto(doc, dry_run=True, repo_root=root)
            self.assertEqual(res_draft["status"], "dry_run")
            self.assertFalse(res_draft["payload"]["article"]["published"])
            self.assertEqual(
                res_draft["canonical_url"], "https://xworktech.com/docs/en/xworkmate/demo/"
            )
            self.assertEqual(res_draft["tags"], ["golang", "devops"])

            res_live = publish_devto.publish_to_devto(
                doc, publish=True, dry_run=True, repo_root=root
            )
            self.assertTrue(res_live["payload"]["article"]["published"])

    def test_noop_without_api_key_and_live_mock(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = _write_doc(
                root,
                "CN/content/01-id-security/test.md",
                "---\ntitle: Test Post\nstatus: published\n---\n\nBody.\n",
            )
            with mock.patch.dict(os.environ, {}, clear=True):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = publish_devto.main([str(doc)])
                self.assertEqual(rc, 0)
                parsed = json.loads(buf.getvalue())
                self.assertEqual(parsed["status"], "skipped")
                self.assertEqual(parsed["channel"], "devto")

            with mock.patch(
                "syndicate.publish_devto.http_json_request",
                return_value=(201, {"id": 123, "url": "https://dev.to/u/test"}),
            ) as mocked_http:
                res = publish_devto.publish_to_devto(
                    doc, api_key="secret-devto-key", repo_root=root
                )
            self.assertEqual(res["status"], "draft_created")
            self.assertEqual(res["id"], 123)
            self.assertEqual(mocked_http.call_args.kwargs["headers"]["api-key"], "secret-devto-key")

    def test_draft_blocked_unless_allow_draft(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = _write_doc(
                root,
                "EN/docs/xworkmate/wip.md",
                "---\ntitle: WIP\nstatus: review-draft\n---\n\nBody.\n",
            )
            with self.assertRaises(common.DraftBlockedError):
                publish_devto.publish_to_devto(doc, dry_run=True, repo_root=root)
            res = publish_devto.publish_to_devto(
                doc, dry_run=True, allow_draft=True, repo_root=root
            )
            self.assertEqual(res["status"], "dry_run")


class TestPublishHashnode(unittest.TestCase):
    def test_default_create_draft_vs_publish_post(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = _write_doc(
                root,
                "EN/docs/xworkmate/hn.md",
                "---\ntitle: Hashnode Post\ndescription: Sub\nstatus: published\ntags: [MCP, AI Agent]\n---\n\nBody.\n",
            )
            res_draft = publish_hashnode.publish_to_hashnode(doc, dry_run=True, repo_root=root)
            self.assertEqual(res_draft["mutation"], "createDraft")
            self.assertIn("createDraft", res_draft["payload"]["query"])
            self.assertEqual(
                res_draft["payload"]["variables"]["input"]["originalArticleURL"],
                "https://xworktech.com/docs/en/xworkmate/hn/",
            )

            res_live = publish_hashnode.publish_to_hashnode(
                doc, publish=True, dry_run=True, repo_root=root
            )
            self.assertEqual(res_live["mutation"], "publishPost")
            self.assertIn("publishPost", res_live["payload"]["query"])

    def test_noop_without_creds_and_live_mock(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = _write_doc(
                root,
                "EN/docs/xworkmate/hn.md",
                "---\ntitle: Hashnode Post\nstatus: published\n---\n\nBody.\n",
            )
            with mock.patch.dict(os.environ, {}, clear=True):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = publish_hashnode.main(["--file", str(doc)])
                self.assertEqual(rc, 0)
                parsed = json.loads(buf.getvalue())
                self.assertEqual(parsed["status"], "skipped")
                self.assertIn("HASHNODE_TOKEN", parsed["reason"])

            gql_reply = {
                "data": {
                    "createDraft": {
                        "draft": {
                            "id": "d1",
                            "slug": "hn",
                            "title": "Hashnode Post",
                            "canonicalUrl": "https://xworktech.com/docs/en/xworkmate/hn/",
                        }
                    }
                }
            }
            with mock.patch(
                "syndicate.publish_hashnode.http_json_request",
                return_value=(200, gql_reply),
            ) as mocked_http:
                res = publish_hashnode.publish_to_hashnode(
                    doc, token="hn-tok", publication_id="pub-1", repo_root=root
                )
            self.assertEqual(res["status"], "draft_created")
            self.assertEqual(res["id"], "d1")
            self.assertEqual(
                mocked_http.call_args.kwargs["headers"]["Authorization"], "Bearer hn-tok"
            )

            with mock.patch(
                "syndicate.publish_hashnode.http_json_request",
                return_value=(200, {"errors": [{"message": "Unauthorized"}]}),
            ):
                with self.assertRaises(RuntimeError):
                    publish_hashnode.publish_to_hashnode(
                        doc, token="hn-tok", publication_id="pub-1", repo_root=root
                    )


class TestPublishX(unittest.TestCase):
    def test_tco_length_math(self) -> None:
        long_url = "https://xworktech.com/docs/en/xworkmate/" + "a" * 100 + "/"
        self.assertEqual(publish_x.measure_x_length(long_url), 23)
        short_url = "http://x.co"
        self.assertEqual(publish_x.measure_x_length(short_url), 23)
        self.assertEqual(publish_x.measure_x_length(f"Read: {long_url}"), 6 + 23)

    def test_build_tweet_text_respects_280_limit(self) -> None:
        url = "https://xworktech.com/docs/en/xworkmate/very-long-article-slug-for-testing-tco/"
        long_title = "Architecture Guide: " + "component " * 35
        long_desc = "Detailed technical breakdown " + "section " * 50
        tweet = publish_x.build_tweet_text(long_title, long_desc, url)
        self.assertLessEqual(publish_x.measure_x_length(tweet), 280)
        self.assertTrue(tweet.endswith(url))

        # Custom text within 280 succeeds even with long URL
        custom = ("A" * 255) + " " + url  # 255 + 1 + 23 = 279
        self.assertEqual(publish_x.build_tweet_text("", "", url, custom_text=custom), custom)

        # Custom text exceeding 280 raises ValueError
        too_long = ("A" * 257) + " " + url  # 257 + 1 + 23 = 281
        with self.assertRaises(ValueError):
            publish_x.build_tweet_text("", "", url, custom_text=too_long)

    def test_strip_inline_urls_leaves_no_dangling_parens(self) -> None:
        desc = (
            "Introduces the Download Center (https://xworktech.com/download) and "
            "the Plugin Center (https://xworktech.com/download?product=plugins), "
            "plus [Docs](https://xworktech.com/docs) " + "details " * 40
        )
        url = "https://xworktech.com/docs/en/xworkmate/agent-plugin-center/"
        tweet = publish_x.build_tweet_text("Agent Plugin Center", desc, url)
        self.assertLessEqual(publish_x.measure_x_length(tweet), 280)
        self.assertNotIn("(", tweet)
        self.assertNotIn(")", tweet)
        self.assertIn("Download Center and the Plugin Center, plus Docs", tweet)

    def test_auth_resolution_and_publish(self) -> None:
        self.assertIsNone(publish_x.resolve_x_auth({}))
        self.assertEqual(
            publish_x.resolve_x_auth({"X_BEARER_USER_TOKEN": "b1"}),
            {"mode": "oauth2_bearer", "token": "b1"},
        )
        self.assertEqual(
            publish_x.resolve_x_auth({"X_ACCESS_TOKEN": "a1"}),
            {"mode": "oauth2_bearer", "token": "a1"},
        )
        # If X_API_KEY is set without full OAuth 1.0a tuple, don't treat X_ACCESS_TOKEN as OAuth2
        self.assertIsNone(
            publish_x.resolve_x_auth({"X_API_KEY": "k", "X_ACCESS_TOKEN": "a1"})
        )
        oauth1 = publish_x.resolve_x_auth(
            {
                "X_API_KEY": "k",
                "X_API_SECRET": "s",
                "X_ACCESS_TOKEN": "t",
                "X_ACCESS_TOKEN_SECRET": "ts",
            }
        )
        self.assertIsNotNone(oauth1)
        self.assertEqual(oauth1["mode"], "oauth1")
        header = publish_x.build_x_auth_header(oauth1)
        self.assertTrue(header.startswith("OAuth "))

    def test_noop_and_live_mock(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = _write_doc(
                root,
                "EN/docs/xworkmate/post.md",
                "---\ntitle: XWorkmate Release\ndescription: Factual notes.\nstatus: published\n---\n\nBody.\n",
            )
            with mock.patch.dict(os.environ, {}, clear=True):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = publish_x.main([str(doc)])
                self.assertEqual(rc, 0)
                self.assertEqual(json.loads(buf.getvalue())["status"], "skipped")

            with mock.patch(
                "syndicate.publish_x.http_json_request",
                return_value=(201, {"data": {"id": "987654"}}),
            ) as mocked_http:
                res = publish_x.publish_to_x(
                    doc,
                    env={"X_BEARER_USER_TOKEN": "tok-x"},
                    repo_root=root,
                )
            self.assertEqual(res["status"], "published")
            self.assertEqual(res["id"], "987654")
            self.assertEqual(
                mocked_http.call_args.kwargs["headers"]["Authorization"], "Bearer tok-x"
            )


class TestSyncGitHubMeta(unittest.TestCase):
    def test_topics_sanitization_dry_run_and_noop(self) -> None:
        self.assertEqual(
            sync_github_meta.sanitize_github_topics(
                ["AI Agents", "xworkmate", "MCP_Server", "xworkmate", "零信任"]
            ),
            ["ai-agents", "xworkmate", "mcp-server"],
        )
        res = sync_github_meta.sync_topics(
            repo="shipyard-kit/knowledge",
            topics=["MCP", "AI-Agents"],
            dry_run=True,
        )
        self.assertEqual(res["status"], "dry_run")
        self.assertEqual(res["payload"]["names"], ["mcp", "ai-agents"])

        with mock.patch.dict(os.environ, {}, clear=True):
            skipped = sync_github_meta.sync_topics(
                repo="shipyard-kit/knowledge", topics=["mcp"]
            )
        self.assertEqual(skipped["status"], "skipped")

        with mock.patch(
            "syndicate.sync_github_meta.http_json_request",
            return_value=(200, {"names": ["mcp"]}),
        ):
            updated = sync_github_meta.sync_topics(
                repo="shipyard-kit/knowledge", topics=["mcp"], token="ghp_test"
            )
        self.assertEqual(updated["status"], "updated")

    def test_discussion_lookup_and_create(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = _write_doc(
                root,
                "EN/docs/xworkmate/disc.md",
                "---\ntitle: Discussion Title\nstatus: published\n---\n\nDetails.\n",
            )
            dry = sync_github_meta.create_discussion(
                repo="shipyard-kit/knowledge",
                file_path=doc,
                category="Show and tell",
                dry_run=True,
                repo_root=root,
            )
            self.assertEqual(dry["status"], "dry_run")
            self.assertIn("https://xworktech.com/docs/en/xworkmate/disc/", dry["payload"]["body"])

            with mock.patch.dict(os.environ, {}, clear=True):
                skipped = sync_github_meta.create_discussion(
                    repo="shipyard-kit/knowledge",
                    file_path=doc,
                    repo_root=root,
                )
            self.assertEqual(skipped["status"], "skipped")

            lookup_resp = (
                200,
                {
                    "data": {
                        "repository": {
                            "id": "R_123",
                            "discussionCategories": {
                                "nodes": [
                                    {"id": "C_1", "name": "Show and tell", "slug": "show-and-tell"}
                                ]
                            },
                        }
                    }
                },
            )
            create_resp = (
                200,
                {
                    "data": {
                        "createDiscussion": {
                            "discussion": {
                                "id": "D_9",
                                "number": 42,
                                "url": "https://github.com/shipyard-kit/knowledge/discussions/42",
                                "title": "Discussion Title",
                            }
                        }
                    }
                },
            )
            with mock.patch(
                "syndicate.sync_github_meta.http_json_request",
                side_effect=[lookup_resp, create_resp],
            ):
                created = sync_github_meta.create_discussion(
                    repo="shipyard-kit/knowledge",
                    file_path=doc,
                    category="show-and-tell",
                    token="ghp_test",
                    repo_root=root,
                )
            self.assertEqual(created["status"], "created")
            self.assertEqual(created["number"], 42)

            with mock.patch(
                "syndicate.sync_github_meta.http_json_request",
                return_value=lookup_resp,
            ):
                with self.assertRaises(ValueError):
                    sync_github_meta.create_discussion(
                        repo="shipyard-kit/knowledge",
                        file_path=doc,
                        category="Nonexistent",
                        token="ghp_test",
                        repo_root=root,
                    )

    def test_release_with_real_ebooks_catalog(self) -> None:
        catalog = REPO_ROOT / "CN" / "ebooks" / "catalog.json"
        self.assertTrue(catalog.exists())
        table = sync_github_meta.render_ebooks_checksum_table(catalog)
        self.assertIn("Ebooks SHA-256 Checksums", table)
        self.assertIn("it-history", table)
        self.assertIn("187aa7442774bdb8d8973df35f22f5a9d0c84fb826c1ba5e7407820d272dd042", table)

        res = sync_github_meta.create_release(
            repo="shipyard-kit/knowledge",
            tag="v2026.12.29",
            ebooks_catalog=catalog,
            dry_run=True,
        )
        self.assertEqual(res["status"], "dry_run")
        self.assertEqual(res["payload"]["tag_name"], "v2026.12.29")
        self.assertIn("it-history", res["payload"]["body"])

        with mock.patch.dict(os.environ, {}, clear=True):
            skipped = sync_github_meta.create_release(
                repo="shipyard-kit/knowledge",
                tag="v2026.12.29",
                ebooks_catalog=catalog,
            )
        self.assertEqual(skipped["status"], "skipped")

        with mock.patch(
            "syndicate.sync_github_meta.http_json_request",
            return_value=(201, {"id": 55, "html_url": "https://github.com/shipyard-kit/knowledge/releases/tag/v2026.12.29"}),
        ):
            published = sync_github_meta.create_release(
                repo="shipyard-kit/knowledge",
                tag="v2026.12.29",
                ebooks_catalog=catalog,
                token="ghp_test",
            )
        self.assertEqual(published["status"], "published")
        self.assertEqual(published["id"], 55)


class TestRealRepoDocumentIntegration(unittest.TestCase):
    def test_real_agent_plugin_center_dry_runs(self) -> None:
        doc_path = REPO_ROOT / "EN" / "docs" / "xworkmate" / "agent-plugin-center.md"
        self.assertTrue(doc_path.exists())

        devto_res = publish_devto.publish_to_devto(doc_path, dry_run=True, repo_root=REPO_ROOT)
        self.assertEqual(
            devto_res["canonical_url"],
            "https://xworktech.com/docs/en/xworkmate/agent-plugin-center/",
        )
        self.assertEqual(len(devto_res["tags"]), 4)

        hn_res = publish_hashnode.publish_to_hashnode(doc_path, dry_run=True, repo_root=REPO_ROOT)
        self.assertEqual(
            hn_res["payload"]["variables"]["input"]["originalArticleURL"],
            "https://xworktech.com/docs/en/xworkmate/agent-plugin-center/",
        )

        x_res = publish_x.publish_to_x(doc_path, dry_run=True, repo_root=REPO_ROOT)
        self.assertLessEqual(x_res["weighted_length"], 280)
        self.assertIn(
            "https://xworktech.com/docs/en/xworkmate/agent-plugin-center/",
            x_res["payload"]["text"],
        )
        self.assertNotIn("(", x_res["payload"]["text"])
        self.assertNotIn("()", x_res["payload"]["text"])


if __name__ == "__main__":
    unittest.main()
