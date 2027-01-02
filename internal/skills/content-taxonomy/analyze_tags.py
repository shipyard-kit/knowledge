#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xworktech.com docs / blogs 文章标签递归汇总分析脚本（只读，不修改任何线上内容）。

1. 从 https://xworktech.com/docs/ 与 https://xworktech.com/blogs/ 出发递归跟随站内链接，
   覆盖中英文首页、栏目页、系列 README 落地页、文章页、分页、标签页与分类页。
2. 逐页记录 URL、语言、页面类型、页面实际渲染的标签与分类、article:tag meta、meta keywords、
   JSON-LD keywords/about、robots、canonical。
3. 读取 shipyard-kit/knowledge 的 frontmatter 标签：优先用 content-service 的 content-sync 生成发布视图
   （应用 IGNORE.md 过滤，带线上 URL 与 translationKey，便于中英配对）；不可用时直接扫描 CN/ EN/。
4. 对照线上标签页、offline-search-index、sitemap、llms.txt，列出与文章页 HTML 不一致之处。
5. 输出逐页清单 CSV/JSON、汇总 JSON 与中文汇总 Markdown。

依赖：Python 3.9+ 标准库、PyYAML。
"""
import argparse
import collections
import concurrent.futures
import csv
import datetime as dt
import difflib
import html as htmlmod
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

UA = "Mozilla/5.0 (compatible; xworktech-tag-analysis/1.0; read-only)"
SKIP_EXT = (".md", ".xml", ".json", ".css", ".js", ".png", ".jpg", ".jpeg", ".webp", ".gif",
            ".svg", ".pdf", ".txt", ".ico", ".woff", ".woff2", ".zip", ".webmanifest")
SKIP_PATH_PARTS = ("/_print/", "/media/", "/css/", "/js/", "/assets/", "/fonts/", "/cdn-cgi/")
CONTENT_TYPES = ("article", "section", "series-readme")


class Fetcher:
    def __init__(self, timeout=30, retries=2):
        self.timeout = timeout
        self.retries = retries
        self.lock = threading.Lock()
        self.count = 0

    def get(self, url):
        last = None
        for attempt in range(self.retries + 1):
            try:
                req = urllib.request.Request(url, headers={
                    "User-Agent": UA, "Cache-Control": "no-cache", "Pragma": "no-cache",
                    "Accept": "text/html,application/xhtml+xml,application/xml,application/json,text/plain;q=0.9,*/*;q=0.8",
                })
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    body = r.read()
                    with self.lock:
                        self.count += 1
                    return {"status": r.status, "final_url": r.geturl(),
                            "headers": {k.lower(): v for k, v in r.headers.items()},
                            "body": body.decode("utf-8", "replace")}
            except urllib.error.HTTPError as e:
                try:
                    body = e.read()
                except Exception:
                    body = b""
                if e.code in (429, 500, 502, 503, 504) and attempt < self.retries:
                    time.sleep(1.5 * (attempt + 1))
                    last = e
                    continue
                with self.lock:
                    self.count += 1
                return {"status": e.code, "final_url": url,
                        "headers": {k.lower(): v for k, v in (e.headers or {}).items()},
                        "body": body.decode("utf-8", "replace")}
            except Exception as e:
                last = e
                time.sleep(1.0 * (attempt + 1))
        return {"status": "error: %s" % last, "final_url": url, "headers": {}, "body": ""}


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)


def norm_url(base, href):
    if not href:
        return None
    href = href.strip()
    if href.startswith(("mailto:", "tel:", "javascript:", "#", "data:")):
        return None
    u = urllib.parse.urljoin(base, href)
    p = urllib.parse.urlsplit(u)
    if p.scheme not in ("http", "https"):
        return None
    return urllib.parse.urlunsplit(("https", p.netloc.lower(), p.path or "/", "", ""))


def in_scope(url, host):
    p = urllib.parse.urlsplit(url)
    if p.netloc.lower() != host:
        return False
    path = p.path
    if not (path in ("/docs", "/blogs") or path.startswith("/docs/") or path.startswith("/blogs/")):
        return False
    if any(part in path for part in SKIP_PATH_PARTS):
        return False
    last = path.rsplit("/", 1)[-1]
    if "." in last and last.lower().endswith(SKIP_EXT):
        return False
    return True


def site_of(url):
    path = urllib.parse.urlsplit(url).path
    return "docs" if path.startswith("/docs") else ("blogs" if path.startswith("/blogs") else "other")


def key_url(u):
    return (u or "").split("?")[0].split("#")[0].rstrip("/") + "/"


def extract_terms(block_html, tax):
    out = []
    for m in re.finditer(r'href=["\']?([^"\' >]+)', block_html):
        href = urllib.parse.unquote(htmlmod.unescape(m.group(1)))
        mm = re.search(r"/%s/([^/]+)/?$" % tax, urllib.parse.urlsplit(href).path)
        if mm and mm.group(1) not in out:
            out.append(mm.group(1))
    return out


def taxonomy_block(h, cls):
    m = re.search(r'<div class="taxonomy[^"]*\b%s\b[^"]*"[^>]*>(.*?)</div>' % re.escape(cls), h, re.S)
    return m.group(1) if m else None


def walk_json(o, fn):
    if isinstance(o, dict):
        fn(o)
        for v in o.values():
            walk_json(v, fn)
    elif isinstance(o, list):
        for v in o:
            walk_json(v, fn)


def analyze_page(url, resp):
    h = resp["body"]
    rec = {"url": url, "status": resp["status"], "final_url": resp["final_url"], "site": site_of(url)}
    lang_m = re.search(r'<html[^>]*\blang=["\']?([a-zA-Z-]+)', h)
    lang = (lang_m.group(1) if lang_m else "").lower()
    rec["lang"] = "en" if lang.startswith("en") else ("zh" if lang.startswith("zh") else lang)
    body_m = re.search(r'<body[^>]*class=["\']?([^"\'>]*)', h)
    body_cls = body_m.group(1) if body_m else ""
    rec["body_class"] = body_cls
    path = urllib.parse.urlsplit(url).path
    classes = body_cls.split()
    first = classes[0] if classes else ""
    if resp["status"] != 200:
        ptype = "error"
    elif re.search(r"/page/\d+/?$", path):
        ptype = "pagination"
    elif first == "td-home":
        ptype = "home"
    elif first == "td-taxonomy":
        ptype = "taxonomy"
    elif first == "td-term":
        ptype = "term"
    elif first == "td-section":
        ptype = "section"
    elif "td-page" in classes or first == "td-blog":
        ptype = "article"
    else:
        ptype = first or "unknown"
    if ptype in ("article", "section") and re.search(r"/README(\.(zh|en))?/?$", path):
        ptype = "series-readme"
    rec["page_type"] = ptype
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    rec["title"] = htmlmod.unescape(t.group(1).strip()) if t else ""
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    rec["h1"] = re.sub(r"\s+", " ", htmlmod.unescape(re.sub("<[^>]+>", "", h1.group(1)))).strip() if h1 else ""
    tb = taxonomy_block(h, "taxo-tags")
    rec["displayed_tags"] = extract_terms(tb, "tags") if tb else []
    cb = taxonomy_block(h, "taxo-categories")
    rec["displayed_categories"] = extract_terms(cb, "categories") if cb else []
    rec["meta_article_tag"] = [htmlmod.unescape(x) for x in re.findall(r'<meta property="article:tag" content="([^"]*)"', h)]
    rec["meta_keywords"] = re.findall(r'<meta name=["\']?keywords["\']? content="([^"]*)"', h)
    robots = re.findall(r'<meta name=["\']?robots["\']? content=["\']?([^"\'>]*)', h)
    if resp["headers"].get("x-robots-tag"):
        robots.append("x-robots-tag: " + resp["headers"]["x-robots-tag"])
    rec["robots"] = robots
    can = re.search(r'<link rel=["\']?canonical["\']? href=["\']?([^"\' >]+)', h)
    rec["canonical"] = can.group(1) if can else ""
    ld_kw, ld_about, ld_types = [], [], []

    def visit(o):
        if "@type" in o:
            tt = o["@type"]
            ld_types.extend(tt if isinstance(tt, list) else [tt])
        if "keywords" in o:
            k = o["keywords"]
            if isinstance(k, str):
                ld_kw.extend([s.strip() for s in k.split(",") if s.strip()])
            elif isinstance(k, list):
                ld_kw.extend([str(s) for s in k])
        if "about" in o:
            a = o["about"]
            for item in (a if isinstance(a, list) else [a]):
                ld_about.append((item.get("name") or item.get("@type") or "") if isinstance(item, dict) else str(item))
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S):
        try:
            walk_json(json.loads(m.group(1).strip()), visit)
        except Exception:
            ld_types.append("parse-error")
    rec["jsonld_types"] = sorted(set(ld_types))
    rec["jsonld_keywords"] = ld_kw
    rec["jsonld_about"] = ld_about
    rec["last_modified"] = resp["headers"].get("last-modified", "")
    alts = {}
    for m in re.finditer(r'<link[^>]*hreflang=["\']?([a-zA-Z-]+)["\']?[^>]*>', h):
        href = re.search(r'href=["\']?([^"\' >]+)', m.group(0))
        if href:
            alts[m.group(1)] = href.group(1)
    rec["hreflang"] = alts
    lp = LinkParser()
    try:
        lp.feed(h)
    except Exception:
        pass
    rec["_links"] = lp.links
    return rec


def crawl(seeds, host, workers, max_pages, fetcher, log):
    seen = set()
    queue = collections.deque()
    for s in seeds:
        n = norm_url(s, s)
        if n not in seen:
            seen.add(n)
            queue.append((n, 0, ""))
    results = {}
    with concurrent.futures.ThreadPoolExecutor(workers) as ex:
        while queue:
            batch = []
            while queue and len(batch) < workers * 4:
                batch.append(queue.popleft())
            futs = {ex.submit(fetcher.get, u): (u, d, p) for u, d, p in batch}
            for fut in concurrent.futures.as_completed(futs):
                u, d, p = futs[fut]
                resp = fut.result()
                rec = analyze_page(u, resp)
                rec["depth"] = d
                rec["discovered_from"] = p
                links = rec.pop("_links")
                results[u] = rec
                if resp["status"] == 200:
                    base = resp["final_url"] or u
                    for href in links:
                        n = norm_url(base, htmlmod.unescape(href))
                        if n and n not in seen and in_scope(n, host):
                            if max_pages and len(seen) >= max_pages:
                                break
                            seen.add(n)
                            queue.append((n, d + 1, u))
            log("已抓取 %d / 已发现 %d" % (len(results), len(seen)))
    return results


def parse_frontmatter(text):
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    if yaml is None:
        raise SystemExit("需要 PyYAML：pip install pyyaml")
    try:
        fm = yaml.safe_load(text[3:end])
    except Exception:
        return {"_yaml_error": True}
    return fm if isinstance(fm, dict) else {}


def as_list(v):
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x) for x in v]
    if isinstance(v, str):
        return [s.strip() for s in v.split(",") if s.strip()]
    return [str(v)]


def load_generated(gen_dir):
    pages = []
    for site in ("docs", "blogs"):
        root = os.path.join(gen_dir, site, "content")
        if not os.path.isdir(root):
            continue
        for dp, dn, fn in os.walk(root):
            for f in fn:
                if not f.endswith(".md"):
                    continue
                p = os.path.join(dp, f)
                fm = parse_frontmatter(open(p, encoding="utf-8").read()) or {}
                m = re.search(r"\.([a-z]{2})\.md$", f)
                rel_url = fm.get("url") or ""
                full = "/%s%s" % (site, rel_url if rel_url.startswith("/") else "/" + rel_url) if rel_url else ""
                pages.append({
                    "site": site, "lang": m.group(1) if m else "",
                    "generated_file": os.path.relpath(p, gen_dir),
                    "is_index": f.startswith("_index"),
                    "is_redirect_stub": bool(fm.get("manual_link")),
                    "url": ("https://xworktech.com" + full) if full else "",
                    "translationKey": fm.get("translationKey") or "",
                    "title": fm.get("title") or "",
                    "tags": as_list(fm.get("tags")),
                    "categories": as_list(fm.get("categories")),
                    "doc_type": fm.get("doc_type") or "",
                    "entity": fm.get("entity") or "",
                    "noindex": bool(fm.get("noindex")),
                })
    return pages


def load_raw_source(knowledge):
    pages = []
    for lang_dir, lang in (("CN", "zh"), ("EN", "en")):
        for sub, site in (("docs", "docs"), ("content", "blogs")):
            base = os.path.join(knowledge, lang_dir, sub)
            for dp, dn, fn in os.walk(base):
                for f in fn:
                    if not f.endswith(".md"):
                        continue
                    p = os.path.join(dp, f)
                    fm = parse_frontmatter(open(p, encoding="utf-8").read()) or {}
                    rel = os.path.relpath(p, base)
                    parts = rel.split("/")
                    if len(parts) > 1 and parts[1] == lang:
                        parts.pop(1)
                    pages.append({
                        "site": site, "lang": lang, "generated_file": os.path.relpath(p, knowledge),
                        "is_index": False, "is_redirect_stub": False, "url": "",
                        "translationKey": "/".join(parts), "title": fm.get("title") or "",
                        "tags": as_list(fm.get("tags")), "categories": as_list(fm.get("categories")),
                        "doc_type": fm.get("doc_type") or "", "entity": fm.get("entity") or "", "noindex": False,
                    })
    return pages


def tag_stats(pages, key="tags"):
    freq = collections.Counter()
    dist = collections.Counter()
    for p in pages:
        tg = p.get(key) or []
        dist[len(tg)] += 1
        freq.update(tg)
    tagged = [len(p.get(key) or []) for p in pages if p.get(key)]
    return {
        "pages": len(pages), "tagged_pages": len(tagged), "untagged_pages": len(pages) - len(tagged),
        "distinct_tags": len(freq), "assignments": sum(freq.values()),
        "avg_tags_per_tagged_page": round(sum(tagged) / len(tagged), 2) if tagged else 0,
        "pages_with_6plus_tags": sum(1 for n in tagged if n >= 6),
        "distribution": {str(k): v for k, v in sorted(dist.items())},
        "frequency": dict(freq.most_common()),
        "singleton_tags": sorted(t for t, c in freq.items() if c == 1),
        "rare_tags_le2": sorted(t for t, c in freq.items() if c <= 2),
    }


def near_duplicates(tags):
    out = []
    for a, b in itertools.combinations(sorted(tags), 2):
        na = re.sub(r"[^a-z0-9]", "", a.lower())
        nb = re.sub(r"[^a-z0-9]", "", b.lower())
        r = difflib.SequenceMatcher(None, na, nb).ratio()
        reason = None
        if na == nb:
            reason = "仅大小写/分隔符不同"
        elif na + "s" == nb or nb + "s" == na:
            reason = "单复数"
        elif len(na) >= 4 and len(nb) >= 4 and (na in nb or nb in na):
            reason = "包含关系"
        elif r >= 0.8:
            reason = "拼写相近"
        if reason:
            out.append({"a": a, "b": b, "similarity": round(r, 2), "reason": reason})
    return out


def cooccurrence(pages, min_count=3, min_ratio=0.6):
    freq = collections.Counter()
    co = collections.Counter()
    for p in pages:
        tg = sorted(set(p.get("tags") or []))
        freq.update(tg)
        for a, b in itertools.combinations(tg, 2):
            co[(a, b)] += 1
    out = []
    for (a, b), c in co.items():
        if c >= min_count and (c / freq[a] >= min_ratio or c / freq[b] >= min_ratio):
            out.append({"a": a, "b": b, "together": c, "a_total": freq[a], "b_total": freq[b]})
    return sorted(out, key=lambda x: -x["together"])


def pair_mismatches(pages):
    by = collections.defaultdict(dict)
    for p in pages:
        if p["translationKey"]:
            by[(p["site"], p["translationKey"])][p["lang"]] = p
    res = {}
    for site in ("docs", "blogs"):
        pairs = [v for (s, k), v in by.items() if s == site and "zh" in v and "en" in v]
        mm = []
        for v in pairs:
            a, b = sorted(set(v["zh"]["tags"])), sorted(set(v["en"]["tags"]))
            if a != b:
                mm.append({"translationKey": v["zh"]["translationKey"], "zh_url": v["zh"]["url"], "en_url": v["en"]["url"],
                           "zh_tags": a, "en_tags": b})
        res[site] = {"pairs": len(pairs), "mismatched_pairs": len(mm), "mismatches": mm,
                     "zh_only_pages": sum(1 for (s, k), v in by.items() if s == site and "zh" in v and "en" not in v),
                     "en_only_pages": sum(1 for (s, k), v in by.items() if s == site and "en" in v and "zh" not in v)}
    return res


def parse_tag_index(h):
    cnt = re.search(r'td-taxonomy-head__count>(\d+)<', h)
    cards = re.findall(r'<a class="td-content-card td-taxonomy-card" href=["\']?([^"\' >]+)>.*?td-taxonomy-card__title>([^<]*)<.*?td-taxonomy-card__count>(\d+)', h, re.S)
    tags = {}
    for href, title, c in cards:
        m = re.search(r"/tags/([^/]+)/?$", urllib.parse.urlsplit(urllib.parse.unquote(href)).path)
        if m:
            tags[m.group(1)] = int(c)
    return {"declared_count": int(cnt.group(1)) if cnt else None, "tags": tags,
            "robots": re.findall(r'<meta name=["\']?robots["\']? content=["\']?([^"\'>]*)', h)}


def sitemap_urls(fetcher, site, lang):
    root = "https://xworktech.com/%s/sitemap.xml" % site
    r = fetcher.get(root)
    locs = re.findall(r"<loc>([^<]*)</loc>", r["body"])
    if "<sitemapindex" in r["body"]:
        target = [l for l in locs if "/%s/" % lang in l]
        urls = []
        for t in target:
            urls.extend(re.findall(r"<loc>([^<]*)</loc>", fetcher.get(t)["body"]))
        return target, urls
    return [root], locs


def redact(text):
    """输出中不暴露内部域名。"""
    return re.sub(r"svc\.plus", "svc-plus", text)


def redact_outputs(out):
    for name in os.listdir(out):
        p = os.path.join(out, name)
        if os.path.isfile(p) and name.endswith((".csv", ".json", ".md", ".log")):
            t = open(p, encoding="utf-8-sig" if name.endswith(".csv") else "utf-8").read()
            n = redact(t)
            if n != t:
                open(p, "w", encoding="utf-8-sig" if name.endswith(".csv") else "utf-8").write(n)


def main():
    ap = argparse.ArgumentParser(description="递归汇总分析 xworktech docs/blogs 标签（只读）")
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--knowledge", default=os.path.join(here, "knowledge"), help="shipyard-kit/knowledge 本地克隆")
    ap.add_argument("--content-service", default=os.path.join(here, "content-service"), help="content-service 本地克隆（content-sync 生成发布视图）")
    ap.add_argument("--generated", default="", help="已有的 content-sync 输出目录（可选）")
    ap.add_argument("--out", default=os.path.join(here, "output"), help="输出目录")
    ap.add_argument("--base", default="https://xworktech.com")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-pages", type=int, default=0, help="最多抓取页面数，0 为不限")
    ap.add_argument("--no-live", action="store_true", help="跳过线上抓取，只分析源仓库")
    ap.add_argument("--reuse-crawl", action="store_true", help="复用 output/crawl_pages.json，不重新抓取")
    args = ap.parse_args()

    out = args.out
    os.makedirs(out, exist_ok=True)
    logf = open(os.path.join(out, "run.log"), "w", encoding="utf-8")

    def log(msg):
        line = "[%s] %s" % (dt.datetime.now().strftime("%H:%M:%S"), msg)
        print(line, file=sys.stderr)
        logf.write(line + "\n")
        logf.flush()

    summary = {"generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    try:
        summary["knowledge_revision"] = subprocess.check_output(["git", "-C", args.knowledge, "rev-parse", "--short", "HEAD"], text=True).strip()
        summary["knowledge_revision_time"] = subprocess.check_output(["git", "-C", args.knowledge, "log", "-1", "--format=%ci"], text=True).strip()
    except Exception:
        summary["knowledge_revision"] = ""

    gen_dir = args.generated
    source_mode = ""
    if not gen_dir and os.path.isdir(args.content_service) and shutil.which("go"):
        tmp = tempfile.mkdtemp(prefix="tag-analysis-sync-")
        gen_dir = os.path.join(tmp, "gen")
        try:
            subprocess.check_call(["go", "run", "./cmd/content-sync", "-mode", "all", "-repo", os.path.abspath(args.knowledge),
                                   "-out", gen_dir, "-base-url", args.base], cwd=args.content_service,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            source_mode = "content-sync 发布视图（已应用 IGNORE.md 过滤）"
        except Exception as e:
            log("content-sync 失败，改为直接扫描源目录: %s" % e)
            gen_dir = ""
    if gen_dir:
        src_pages = load_generated(gen_dir)
        source_mode = source_mode or "content-sync 发布视图（已应用 IGNORE.md 过滤）"
    else:
        src_pages = load_raw_source(args.knowledge)
        source_mode = "直接扫描 CN/ EN/（未应用 IGNORE.md 发布过滤）"
    summary["source_mode"] = source_mode
    log("源数据：%s，记录 %d" % (source_mode, len(src_pages)))

    src_articles = [p for p in src_pages if not p["is_index"] and not p["is_redirect_stub"]]
    summary["source"] = {}
    for site in ("docs", "blogs"):
        for lang in ("zh", "en"):
            summary["source"]["%s_%s" % (site, lang)] = tag_stats([p for p in src_articles if p["site"] == site and p["lang"] == lang])
    summary["source_pairs"] = pair_mismatches(src_articles)
    src_sets = {site: set(t for p in src_articles if p["site"] == site for t in p["tags"]) for site in ("docs", "blogs")}
    summary["source_overlap"] = {
        "docs_and_blogs": sorted(src_sets["docs"] & src_sets["blogs"]),
        "docs_only": sorted(src_sets["docs"] - src_sets["blogs"]),
        "blogs_only": sorted(src_sets["blogs"] - src_sets["docs"]),
        "union": len(src_sets["docs"] | src_sets["blogs"]),
    }
    summary["source_near_duplicates"] = near_duplicates(src_sets["docs"] | src_sets["blogs"])
    summary["source_cooccurrence"] = {site: cooccurrence([p for p in src_articles if p["site"] == site and p["lang"] == "zh"]) for site in ("docs", "blogs")}
    summary["source_non_ascii_tags"] = sorted(t for t in (src_sets["docs"] | src_sets["blogs"]) if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", t))

    with open(os.path.join(out, "source_pages.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["site", "lang", "url", "translationKey", "generated_file", "is_index", "is_redirect_stub", "title", "tags", "categories", "doc_type", "entity", "noindex"])
        for p in sorted(src_pages, key=lambda x: (x["site"], x["lang"], x["generated_file"])):
            w.writerow([p["site"], p["lang"], p["url"], p["translationKey"], p["generated_file"], p["is_index"], p["is_redirect_stub"],
                        p["title"], ";".join(p["tags"]), ";".join(p["categories"]), p["doc_type"], p["entity"], p["noindex"]])

    if args.no_live:
        json.dump(summary, open(os.path.join(out, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        write_markdown(summary, os.path.join(out, "summary.md"))
        redact_outputs(out)
        log("完成（仅源仓库）")
        return

    fetcher = Fetcher()
    host = urllib.parse.urlsplit(args.base).netloc.lower()
    crawl_path = os.path.join(out, "crawl_pages.json")
    if args.reuse_crawl and os.path.exists(crawl_path):
        results = json.load(open(crawl_path, encoding="utf-8"))
        log("复用上次抓取：%d 页" % len(results))
    else:
        seeds = [args.base + p for p in ("/docs/", "/blogs/", "/docs/en/", "/blogs/en/")]
        results = crawl(seeds, host, args.workers, args.max_pages, fetcher, log)
        json.dump(results, open(crawl_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("抓取页面 %d" % len(results))

    src_by_url = {key_url(p["url"]): p for p in src_pages if p["url"]}
    rows = []
    for u, rec in results.items():
        sp = src_by_url.get(key_url(u)) or src_by_url.get(key_url(rec.get("final_url")))
        rec["source_file"] = sp["generated_file"] if sp else ""
        rec["source_tags"] = sp["tags"] if sp else None
        rec["source_categories"] = sp["categories"] if sp else None
        rec["translationKey"] = sp["translationKey"] if sp else ""
        rows.append(rec)
    rows.sort(key=lambda r: (r["site"], r["lang"], r["url"]))
    # 同一 canonical 的重复 URL（如 /docs 与 /docs/、不带 .zh 的旧博客地址、/reference/index/）只统计一次，优先保留 canonical 本身。
    groups = collections.OrderedDict()
    for r in rows:
        c = key_url(r["canonical"]) if (r["status"] == 200 and r["canonical"]) else key_url(r["url"])
        r["canonical_key"] = c
        groups.setdefault(c, []).append(r)
    for c, g in groups.items():
        primary = next((x for x in g if key_url(x["url"]) == c), g[0])
        for x in g:
            x["duplicate_of"] = "" if x is primary else primary["url"]
    alias_rows = [r for r in rows if r["duplicate_of"]]

    with open(os.path.join(out, "live_pages_tags.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["site", "lang", "page_type", "status", "url", "depth", "title", "displayed_tags", "displayed_tag_count",
                    "displayed_categories", "meta_article_tag", "meta_keywords", "jsonld_keywords", "jsonld_about", "jsonld_types",
                    "source_tags", "source_file", "robots", "canonical", "discovered_from", "duplicate_of"])
        for r in rows:
            w.writerow([r["site"], r["lang"], r["page_type"], r["status"], r["url"], r.get("depth"), r["h1"] or r["title"],
                        ";".join(r["displayed_tags"]), len(r["displayed_tags"]), ";".join(r["displayed_categories"]),
                        ";".join(r["meta_article_tag"]), ";".join(r["meta_keywords"]), ";".join(r["jsonld_keywords"]),
                        ";".join(r["jsonld_about"]), ";".join(r["jsonld_types"]),
                        "" if r["source_tags"] is None else ";".join(r["source_tags"]), r["source_file"],
                        ";".join(r["robots"]), r["canonical"], r.get("discovered_from", ""), r["duplicate_of"]])
    json.dump(rows, open(os.path.join(out, "live_pages_tags.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    all_rows = rows
    rows = [r for r in all_rows if not r["duplicate_of"]]
    live = {"pages_total": len(all_rows), "unique_pages": len(rows),
            "alias_pages": [{"url": r["url"], "canonical": r["duplicate_of"], "status": r["status"]} for r in alias_rows], "status_counts": dict(collections.Counter(str(r["status"]) for r in rows))}
    bt = collections.Counter("%s_%s_%s" % (r["site"], r["lang"], r["page_type"]) for r in rows)
    live["by_type"] = dict(sorted(bt.items()))
    live_stats, live_sets = {}, {}
    for site in ("docs", "blogs"):
        for lang in ("zh", "en"):
            sub = [{"tags": r["displayed_tags"]} for r in rows if r["site"] == site and r["lang"] == lang and r["page_type"] in CONTENT_TYPES and r["status"] == 200]
            live_stats["%s_%s" % (site, lang)] = tag_stats(sub)
            live_sets[(site, lang)] = set(t for s in sub for t in s["tags"])
    live["content_pages"] = live_stats
    live["overlap"] = {}
    for lang in ("zh", "en"):
        d, b = live_sets[("docs", lang)], live_sets[("blogs", lang)]
        live["overlap"][lang] = {"docs_and_blogs": sorted(d & b), "docs_only": sorted(d - b), "blogs_only": sorted(b - d), "union": len(d | b)}
    live["non_content_pages_with_tags"] = [r["url"] for r in rows if r["page_type"] not in CONTENT_TYPES and r["displayed_tags"]]
    live["untagged_by_type"] = dict(collections.Counter("%s_%s_%s" % (r["site"], r["lang"], r["page_type"]) for r in rows if r["page_type"] in CONTENT_TYPES and r["status"] == 200 and not r["displayed_tags"]))
    summary["live"] = live

    by_url = {key_url(r["url"]): r for r in rows}
    live_pairs = {}
    for site in ("docs", "blogs"):
        mm, n = [], 0
        for r in rows:
            if r["site"] != site or r["lang"] != "zh" or r["page_type"] not in CONTENT_TYPES or r["status"] != 200:
                continue
            en = r["hreflang"].get("en-US") or r["hreflang"].get("en")
            er = by_url.get(key_url(en)) if en else None
            if not er or er["lang"] != "en" or er["status"] != 200:
                continue
            n += 1
            if sorted(set(r["displayed_tags"])) != sorted(set(er["displayed_tags"])):
                mm.append({"zh_url": r["url"], "en_url": er["url"], "zh_tags": r["displayed_tags"], "en_tags": er["displayed_tags"]})
        live_pairs[site] = {"pairs_checked": n, "mismatched_pairs": len(mm), "mismatches": mm}
    summary["live_pairs"] = live_pairs

    diffs, matched, unmatched_live = [], 0, []
    for r in rows:
        if r["status"] != 200:
            continue
        if r["source_tags"] is None:
            if r["page_type"] in CONTENT_TYPES:
                unmatched_live.append(r["url"])
            continue
        matched += 1
        if sorted(set(r["displayed_tags"])) != sorted(set(r["source_tags"])):
            diffs.append({"url": r["url"], "displayed": r["displayed_tags"], "source": r["source_tags"]})
    summary["displayed_vs_source"] = {"matched_pages": matched, "different": len(diffs), "diffs": diffs,
                                      "live_content_pages_without_source_match": unmatched_live}

    meta_diff, cap = [], 0
    for r in rows:
        if r["page_type"] not in CONTENT_TYPES or r["status"] != 200:
            continue
        if [m.lower() for m in r["meta_article_tag"]] != [d.lower() for d in r["displayed_tags"]]:
            meta_diff.append({"url": r["url"], "displayed": r["displayed_tags"], "meta_article_tag": r["meta_article_tag"]})
        cap += sum(1 for m in r["meta_article_tag"] if m != m.lower())
    summary["meta_article_tag_vs_displayed"] = {"different": len(meta_diff), "diffs": meta_diff, "capitalized_values": cap}
    ok_rows = [r for r in rows if r["status"] == 200]
    summary["meta_keywords_pages"] = sum(1 for r in ok_rows if r["meta_keywords"])
    summary["jsonld_keywords_pages"] = sum(1 for r in ok_rows if r["jsonld_keywords"])
    summary["jsonld_about_pages"] = sum(1 for r in ok_rows if r["jsonld_about"])
    summary["jsonld_about_values"] = dict(collections.Counter(a for r in ok_rows for a in r["jsonld_about"]).most_common())

    tag_index = {}
    for site in ("docs", "blogs"):
        for lang in ("zh", "en"):
            u = "%s/%s/%stags/" % (args.base, site, "en/" if lang == "en" else "")
            resp = fetcher.get(u)
            ti = parse_tag_index(resp["body"])
            cs = live_sets[(site, lang)]
            tag_index["%s_%s" % (site, lang)] = {
                "url": u, "status": resp["status"], "declared_count": ti["declared_count"], "listed": len(ti["tags"]),
                "robots": ti["robots"], "tags": ti["tags"],
                "in_index_not_on_pages": sorted(set(ti["tags"]) - cs), "on_pages_not_in_index": sorted(cs - set(ti["tags"])),
            }
    summary["live_tag_index"] = tag_index

    search = {}
    for site in ("docs", "blogs"):
        for lang in ("zh", "en"):
            home = "%s/%s/%s" % (args.base, site, "en/" if lang == "en" else "")
            hh = fetcher.get(home)
            names = sorted(set(re.findall(r"offline-search-index\.%s\.[a-f0-9]+\.json" % lang, hh["body"])))
            entry = {"home": home, "index_file": names[0] if names else ""}
            if names:
                iu = "%s/%s/%s" % (args.base, site, names[0])
                ir = fetcher.get(iu)
                entry.update({"url": iu, "cache_control": ir["headers"].get("cache-control", ""),
                              "last_modified": ir["headers"].get("last-modified", ""),
                              "cf_cache_status": ir["headers"].get("cf-cache-status", "")})
                try:
                    data = json.loads(ir["body"])
                except Exception:
                    data = []
                idx_tags = collections.Counter(t for x in data for t in (x.get("tags") or []))
                entry.update({"entries": len(data), "distinct_tags": len(idx_tags), "tags": dict(idx_tags.most_common()),
                              "tags_not_on_live_pages": sorted(set(idx_tags) - live_sets[(site, lang)])})
                per_page_diff = []
                for x in data:
                    ref = x.get("ref") or ""
                    full = key_url(args.base + ref if ref.startswith("/") else ref)
                    lr = by_url.get(full)
                    if lr and lr["status"] == 200 and lr["page_type"] in CONTENT_TYPES and sorted(set(x.get("tags") or [])) != sorted(set(lr["displayed_tags"])):
                        per_page_diff.append({"url": full, "search_index_tags": x.get("tags") or [], "displayed": lr["displayed_tags"]})
                entry["per_page_differences"] = len(per_page_diff)
                entry["per_page_difference_examples"] = per_page_diff[:20]
            search["%s_%s" % (site, lang)] = entry
    summary["search_index"] = search

    sm = {}
    crawled_all = set(key_url(r["url"]) for r in rows)
    for site in ("docs", "blogs"):
        for lang in ("zh", "en"):
            files, urls = sitemap_urls(fetcher, site, lang)
            us = set(key_url(u) for u in urls)
            content_crawled = set(key_url(r["url"]) for r in rows if r["site"] == site and r["lang"] == lang and r["status"] == 200 and r["page_type"] in CONTENT_TYPES + ("home",))
            sm["%s_%s" % (site, lang)] = {
                "sitemap_files": files, "urls": len(us),
                "sitemap_urls_not_reached_by_crawl": sorted(us - crawled_all),
                "crawled_content_pages_not_in_sitemap": sorted(content_crawled - us),
                "tag_urls_in_sitemap": sorted(u for u in us if "/tags/" in u or "/categories/" in u),
            }
    summary["sitemap"] = sm

    llms = {}
    for site in ("docs", "blogs"):
        for lang in ("zh", "en"):
            u = "%s/%s/%sllms.txt" % (args.base, site, "en/" if lang == "en" else "")
            r = fetcher.get(u)
            links = [urllib.parse.urljoin(u, l) for l in re.findall(r"\]\((https?://[^)\s]+|/[^)\s]+)\)", r["body"])]
            llms["%s_%s" % (site, lang)] = {"url": u, "status": r["status"], "links": len(links),
                                            "md_links": sum(1 for l in links if l.endswith(".md")),
                                            "tag_links": sum(1 for l in links if "/tags/" in l),
                                            "mentions_tag_heading": bool(re.search(r"(?im)^#+\s*(tags|标签)", r["body"]))}
    summary["llms_txt"] = llms

    summary["crawl_errors"] = [{"url": r["url"], "status": r["status"], "from": r.get("discovered_from", ""),
                               "kind": "文件型相对链接" if "." in r["url"].rstrip("/").rsplit("/", 1)[-1] else "页面链接"} for r in all_rows if r["status"] != 200]
    summary["http_requests"] = fetcher.count
    summary["finished_at"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    json.dump(summary, open(os.path.join(out, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_markdown(summary, os.path.join(out, "summary.md"))
    log("完成 -> %s" % out)
    redact_outputs(out)


def write_markdown(s, path):
    L = ["# docs / blogs 标签汇总统计（脚本自动生成）\n"]
    L.append("- 生成时间：%s" % s.get("generated_at"))
    L.append("- knowledge 版本：%s（%s）" % (s.get("knowledge_revision"), s.get("knowledge_revision_time", "")))
    L.append("- 源数据读取方式：%s\n" % s.get("source_mode"))
    L.append("## 一、源仓库 frontmatter（发布视图）\n")
    L.append("| 站点/语言 | 页面 | 有标签 | 无标签 | 不同标签数 | 有标签页平均标签数 | ≥6 个标签的页面 | 仅出现 1 次 |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for k, v in s["source"].items():
        L.append("| %s | %d | %d | %d | %d | %s | %d | %d |" % (k, v["pages"], v["tagged_pages"], v["untagged_pages"], v["distinct_tags"], v["avg_tags_per_tagged_page"], v["pages_with_6plus_tags"], len(v["singleton_tags"])))
    L.append("")
    for site, v in s["source_pairs"].items():
        L.append("- %s 中英配对 %d 对，标签不一致 %d 对；仅中文 %d 页，仅英文 %d 页" % (site, v["pairs"], v["mismatched_pairs"], v["zh_only_pages"], v["en_only_pages"]))
    ov = s["source_overlap"]
    L.append("- docs 与 blogs 标签并集 %d 个，交集 %d 个：%s" % (ov["union"], len(ov["docs_and_blogs"]), ", ".join(ov["docs_and_blogs"])))
    L.append("- 仅 docs：%s" % ", ".join(ov["docs_only"]))
    L.append("- 仅 blogs：%s\n" % ", ".join(ov["blogs_only"]))
    if "live" in s:
        lv = s["live"]
        L.append("## 二、线上递归抓取（以文章页 HTML 实际渲染的标签为准）\n")
        L.append("- 抓取 URL 总数：%d（按 canonical 去重后 %d，重复别名 %d）；状态分布：%s" % (lv["pages_total"], lv["unique_pages"], len(lv["alias_pages"]), json.dumps(lv["status_counts"], ensure_ascii=False)))
        L.append("- 按类型：" + "，".join("%s=%d" % kv for kv in sorted(lv["by_type"].items())) + "\n")
        L.append("| 站点/语言 | 内容页 | 有标签 | 无标签 | 不同标签数 | 有标签页平均标签数 | ≥6 个标签的页面 | 仅出现 1 次 |")
        L.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        for k, v in lv["content_pages"].items():
            L.append("| %s | %d | %d | %d | %d | %s | %d | %d |" % (k, v["pages"], v["tagged_pages"], v["untagged_pages"], v["distinct_tags"], v["avg_tags_per_tagged_page"], v["pages_with_6plus_tags"], len(v["singleton_tags"])))
        L.append("\n内容页 = 文章页 + 栏目/章节落地页 + 系列 README 落地页。\n")
        for site, v in s["live_pairs"].items():
            L.append("- 线上 %s 中英配对 %d 对，显示标签不一致 %d 对" % (site, v["pairs_checked"], v["mismatched_pairs"]))
        dv = s["displayed_vs_source"]
        L.append("- 页面显示标签与源 frontmatter 可比对 %d 页，不一致 %d 页；线上内容页未能对应到源文件 %d 页\n" % (dv["matched_pages"], dv["different"], len(dv["live_content_pages_without_source_match"])))
        L.append("## 三、标签页 / 搜索索引 / sitemap / llms.txt 对照\n")
        for k, v in s["live_tag_index"].items():
            L.append("- 标签页 %s：声明 %s 个，列出 %d 个，robots=%s；索引有而页面无：%s；页面有而索引无：%s" % (
                k, v["declared_count"], v["listed"], ",".join(v["robots"]), ", ".join(v["in_index_not_on_pages"]) or "无", ", ".join(v["on_pages_not_in_index"]) or "无"))
        L.append("")
        for k, v in s["search_index"].items():
            if not v.get("index_file"):
                L.append("- 搜索索引 %s：未找到" % k)
                continue
            L.append("- 搜索索引 %s：%s，%d 条，不同标签 %d 个，缓存头 `%s`，Last-Modified %s；含线上页面已不使用的标签 %d 个：%s；逐页与文章页不一致 %d 页" % (
                k, v["index_file"], v["entries"], v["distinct_tags"], v.get("cache_control", ""), v.get("last_modified", ""),
                len(v["tags_not_on_live_pages"]), ", ".join(v["tags_not_on_live_pages"]) or "无", v["per_page_differences"]))
        L.append("")
        for k, v in s["sitemap"].items():
            L.append("- sitemap %s：%d 个 URL；sitemap 有但爬虫未到达 %d；抓到的内容页不在 sitemap %d；sitemap 中的标签/分类 URL %d" % (
                k, v["urls"], len(v["sitemap_urls_not_reached_by_crawl"]), len(v["crawled_content_pages_not_in_sitemap"]), len(v["tag_urls_in_sitemap"])))
        L.append("")
        for k, v in s["llms_txt"].items():
            L.append("- llms.txt %s：HTTP %s，链接 %d，其中 .md %d，标签链接 %d" % (k, v["status"], v["links"], v["md_links"], v["tag_links"]))
        L.append("")
        L.append("- meta article:tag 与页面显示标签不一致的内容页：%d" % s["meta_article_tag_vs_displayed"]["different"])
        L.append("- 含 meta keywords 的页面：%d；JSON-LD 含 keywords 的页面：%d；JSON-LD 含 about 的页面：%d" % (s["meta_keywords_pages"], s["jsonld_keywords_pages"], s["jsonld_about_pages"]))
        ce = s["crawl_errors"]
        L.append("- 抓取中非 200 的 URL：%d（页面链接 %d，文件型相对链接 %d）\n" % (len(ce), sum(1 for e in ce if e["kind"] == "页面链接"), sum(1 for e in ce if e["kind"] != "页面链接")))
    L.append("## 四、频率明细\n")
    for k, v in (s.get("live", {}).get("content_pages") or s["source"]).items():
        L.append("- %s：%s" % (k, "，".join("%s %d" % kv for kv in v["frequency"].items())))
    L.append("\n## 五、每页标签数分布\n")
    for k, v in (s.get("live", {}).get("content_pages") or s["source"]).items():
        L.append("- %s：%s" % (k, "，".join("%s 个标签: %s 页" % kv for kv in v["distribution"].items())))
    open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
