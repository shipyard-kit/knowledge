#!/usr/bin/env python3
"""检查本次改动是否符合 docs / blogs / ebooks 的目录、双语和标签约束。

只读。默认比较 --base 与当前工作区（含未提交改动）。
"""

import argparse
import os
import subprocess
import sys

try:
    import yaml
except ImportError:
    print("需要 PyYAML：python3 -m pip install pyyaml", file=sys.stderr)
    sys.exit(2)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VOCAB_PATH = os.path.join(ROOT, "internal", "skills", "content-taxonomy", "vocabulary.yaml")


def load_vocab():
    with open(VOCAB_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def git(args):
    return subprocess.check_output(["git", "-C", ROOT, *args], text=True, stderr=subprocess.DEVNULL)


def changed_files(base):
    names = set()
    for args in (
        ["diff", "--name-only", "--diff-filter=ACMR", base],
        ["diff", "--name-only", "--diff-filter=ACMR", "--cached", base],
        ["ls-files", "--others", "--exclude-standard"],
    ):
        try:
            out = git(args)
        except subprocess.CalledProcessError:
            continue
        names.update(line.strip() for line in out.splitlines() if line.strip())
    return sorted(names)


def file_at(base, path):
    try:
        return git(["show", f"{base}:{path}"])
    except subprocess.CalledProcessError:
        return None


def read_worktree(path):
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        return None
    with open(full, encoding="utf-8") as f:
        return f.read()


def parse_frontmatter(text):
    if text is None or not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    try:
        data = yaml.safe_load(text[3:end]) or {}
    except yaml.YAMLError:
        return None
    return data if isinstance(data, dict) else None


def as_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [str(x) for x in value]
    return [str(value)]


def classify(path):
    parts = path.split("/")
    if len(parts) < 3 or parts[0] not in ("CN", "EN"):
        return None
    lang_dir, site = parts[0], parts[1]
    if site not in ("docs", "content", "ebooks"):
        return None
    if not path.endswith(".md"):
        return None
    return lang_dir, site, parts[2] if len(parts) > 3 else ""


def counterpart(path):
    if path.startswith("CN/"):
        return "EN/" + path[3:]
    if path.startswith("EN/"):
        return "CN/" + path[3:]
    return None


def main():
    parser = argparse.ArgumentParser(description="检查内容分类约束")
    parser.add_argument("--base", default="origin/main")
    args = parser.parse_args()
    vocab = load_vocab()

    allowed = set(vocab["products"]) | set(vocab["technical_domains"]) | set(vocab["content_forms"])
    legacy = set(vocab["legacy_tags"])
    products = set(vocab["products"])
    forms = set(vocab["content_forms"])
    docs_top = set(vocab["docs_top_level"])
    mirrors = set(vocab["readonly_mirrors"])
    blog_dirs = {c["dir"] for c in vocab["blog_columns"]}
    blog_col_names = {
        "CN": {c["dir"]: {c["zh"]} for c in vocab["blog_columns"]},
        "EN": {c["dir"]: {c["en"]} for c in vocab["blog_columns"]},
    }
    blog_col_names["EN"].setdefault("06-workshops", set()).add("Workshop")
    categories = {
        "CN": set(vocab["blog_categories"]["zh"]),
        "EN": set(vocab["blog_categories"]["en"]),
    }
    rec_min = int(vocab["tag_count"]["recommended_min"])
    rec_max = int(vocab["tag_count"]["recommended_max"])
    hard_max = int(vocab["tag_count"]["hard_max"])

    errors = []
    warnings = []
    checked = 0

    files = changed_files(args.base)
    for path in files:
        if path in ("CN/ebooks/catalog.json", "EN/ebooks/catalog.json"):
            continue
        info = classify(path)
        if not info:
            continue
        lang_dir, site, top = info
        if site == "docs" and top in mirrors:
            warnings.append(f"{path}: 只读镜像目录，跳过标签检查")
            continue
        if site == "ebooks":
            continue

        text = read_worktree(path)
        fm = parse_frontmatter(text)
        base_text = file_at(args.base, path)
        base_fm = parse_frontmatter(base_text) if base_text is not None else None
        is_new = base_text is None
        checked += 1

        if site == "docs" and top and top not in docs_top and not top.endswith(".md"):
            errors.append(f"{path}: docs 一级目录 `{top}` 不在允许列表中")
        if site == "content" and top and top not in blog_dirs and not top.endswith(".md"):
            errors.append(f"{path}: 博客目录 `{top}` 不是现有专栏")

        if fm is None:
            if is_new:
                errors.append(f"{path}: 新文件缺少可解析的 frontmatter")
            else:
                warnings.append(f"{path}: 没有可解析的 frontmatter")
            continue

        expected_lang = "zh" if lang_dir == "CN" else "en"
        lang = fm.get("lang")
        if lang and str(lang) != expected_lang:
            errors.append(f"{path}: lang 为 `{lang}`，但目录 {lang_dir} 要求 `{expected_lang}`")
        elif is_new and not lang:
            errors.append(f"{path}: 新文件缺少 lang")

        tags = as_list(fm.get("tags"))
        base_tags = set(as_list(base_fm.get("tags"))) if base_fm else set()
        if len(tags) != len(set(tags)):
            errors.append(f"{path}: tags 有重复")

        for tag in tags:
            if tag in allowed:
                continue
            if tag in legacy and tag in base_tags:
                warnings.append(f"{path}: 保留历史标签 `{tag}`")
                continue
            if tag in legacy:
                errors.append(f"{path}: 不要新写入历史标签 `{tag}`")
                continue
            errors.append(f"{path}: 标签 `{tag}` 不在词表中")

        if is_new and site in ("docs", "content") and not tags:
            errors.append(f"{path}: 新的公开文章需要 {rec_min} 到 {rec_max} 个标签")
        elif tags and len(tags) > hard_max and (is_new or len(tags) > len(base_tags) or set(tags) != base_tags):
            if is_new or set(tags) != base_tags:
                errors.append(f"{path}: 标签 {len(tags)} 个，超过上限 {hard_max}")
        elif tags and not (rec_min <= len(tags) <= rec_max):
            warnings.append(f"{path}: 标签 {len(tags)} 个，建议 {rec_min} 到 {rec_max} 个")

        if tags:
            if not (set(tags) & products) and is_new:
                warnings.append(f"{path}: 建议至少包含 1 个产品或服务标签")
            if len(set(tags) & forms) > 1:
                errors.append(f"{path}: 内容形态标签最多 1 个")

        if "categories" in fm:
            cats = as_list(fm.get("categories"))
            if len(cats) > 1:
                errors.append(f"{path}: 每篇文章只属于一个分类，categories 不能超过 1 个")
            if site == "content":
                allowed_for_dir = blog_col_names[lang_dir].get(top, set())
                for cat in cats:
                    if cat not in categories[lang_dir]:
                        errors.append(f"{path}: categories `{cat}` 不是 {lang_dir} 的现有专栏名")
                    elif allowed_for_dir and cat not in allowed_for_dir:
                        errors.append(f"{path}: categories `{cat}` 与目录 `{top}` 所属专栏不一致，不得跨专栏重复归类")

        other = counterpart(path)
        if other and os.path.isfile(os.path.join(ROOT, other)):
            other_fm = parse_frontmatter(read_worktree(other))
            if other_fm is not None:
                other_tags = as_list(other_fm.get("tags"))
                if sorted(tags) != sorted(other_tags):
                    errors.append(f"{path}: 与 {other} 的 tags 不一致")

    # 电子书目录：中英文 slug 必须一致。只在 catalog 有改动时检查。
    if any(p in files for p in ("CN/ebooks/catalog.json", "EN/ebooks/catalog.json")):
        import json
        slugs = {}
        for lang in ("CN", "EN"):
            p = os.path.join(ROOT, lang, "ebooks", "catalog.json")
            data = json.load(open(p, encoding="utf-8"))
            slugs[lang] = [b.get("slug") for b in data.get("books", [])]
        if slugs["CN"] != slugs["EN"]:
            errors.append("CN/ebooks/catalog.json 与 EN/ebooks/catalog.json 的 slug 不一致")

    print(f"检查文件 {checked} 个，错误 {len(errors)} 个，提示 {len(warnings)} 个")
    for item in warnings:
        print(f"提示: {item}")
    for item in errors:
        print(f"错误: {item}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
