#!/usr/bin/env bash
set -euo pipefail

# Sync documentation from upstream service repositories into the knowledge base,
# automatically splitting Markdown files by language into CN/docs/<mirror>/ and
# EN/docs/<mirror>/ while placing non-Markdown assets under CN/docs/<mirror>/.
#
# Usage:
#   ./scripts/sync-service-docs.sh
#
# NOTE: This script deliberately does NOT generate or overwrite CN/docs/index.md
# or EN/docs/index.md; those index pages are curated directly in this repository.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
CN_DOCS_DIR="${REPO_ROOT}/CN/docs"
EN_DOCS_DIR="${REPO_ROOT}/EN/docs"
TMP_DIR="$(mktemp -d)"

trap 'rm -rf "${TMP_DIR}"' EXIT

mkdir -p "${CN_DOCS_DIR}" "${EN_DOCS_DIR}"

echo "==> Syncing service documentation into CN/docs/ and EN/docs/"

# Service entries in "<repo_url>|<target_dir>" format (POSIX/Bash 3.2 compatible)
SERVICES=(
    "https://github.com/cloud-neutral-toolkit/console.svc.plus.git|01-console"
    "https://github.com/cloud-neutral-toolkit/accounts.svc.plus.git|02-accounts"
    "https://github.com/cloud-neutral-toolkit/rag-server.svc.plus.git|03-rag-server"
    "https://github.com/cloud-neutral-toolkit/postgresql.svc.plus.git|04-postgresql"
)

split_service_docs() {
    local src_dir="$1"
    local target_dir="$2"
    local cn_target="${CN_DOCS_DIR}/${target_dir}"
    local en_target="${EN_DOCS_DIR}/${target_dir}"

    rm -rf "${cn_target}" "${en_target}"
    mkdir -p "${cn_target}" "${en_target}"

    python3 - "${src_dir}" "${cn_target}" "${en_target}" "${target_dir}" << 'PYEOF'
import os
import re
import shutil
import sys
from pathlib import Path

src_dir = Path(sys.argv[1])
cn_target = Path(sys.argv[2])
en_target = Path(sys.argv[3])
collection = sys.argv[4]

CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
FM_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
LANG_FM_RE = re.compile(r"^lang\s*:\s*['\"]?([a-zA-Z-]+)['\"]?\s*$", re.M)
CODE_RE = re.compile(r"```.*?```|`[^`\n]+`|https?://\S+", re.S)

SUFFIXES = (
    (".zh-CN.md", ".md", "zh"),
    (".zh.md", ".md", "zh"),
    ("-zh.md", ".md", "zh"),
    (".en.md", ".md", "en"),
    ("-en.md", ".md", "en"),
    (".zh-CN.mdx", ".mdx", "zh"),
    (".zh.mdx", ".mdx", "zh"),
    ("-zh.mdx", ".mdx", "zh"),
    (".en.mdx", ".mdx", "en"),
    ("-en.mdx", ".mdx", "en"),
)

def strip_lang_suffix(name: str):
    for old_suf, new_ext, lang in SUFFIXES:
        if name.endswith(old_suf):
            return name[: -len(old_suf)] + new_ext, lang
    return name, None

def classify_md(path: Path, rel_parts):
    # 1. Filename suffix
    _, suf_lang = strip_lang_suffix(path.name)
    if suf_lang:
        return suf_lang
    # 2. Directory segment hint (zh/ vs en/)
    lower_dirs = [part.lower() for part in rel_parts[:-1]]
    if "zh" in lower_dirs and "en" not in lower_dirs:
        return "zh"
    if "en" in lower_dirs and "zh" not in lower_dirs:
        return "en"
    # 3. YAML frontmatter lang field
    text = path.read_text(encoding="utf-8", errors="ignore")
    fm_match = FM_RE.match(text)
    body = text[fm_match.end():] if fm_match else text
    if fm_match:
        lang_match = LANG_FM_RE.search(fm_match.group(1))
        if lang_match:
            lv = lang_match.group(1).lower()
            if lv.startswith("zh"):
                return "zh"
            if lv.startswith("en"):
                return "en"
    # 4. CJK ratio fallback (ignoring frontmatter, code blocks, inline code, URLs)
    clean = CODE_RE.sub(" ", body)
    cjk_count = len(CJK_RE.findall(clean))
    total_chars = len(re.sub(r"\s+", "", clean))
    ratio = (cjk_count / total_chars) if total_chars else 0.0
    if ratio >= 0.05 or cjk_count >= 15:
        return "zh"
    return "en"

def ensure_collection_meta(file_path: Path):
    if file_path.name != "index.md" or not file_path.is_file():
        return
    text = file_path.read_text(encoding="utf-8", errors="ignore")
    if not text.startswith("---\n"):
        return
    if re.search(r"^collection\s*:", text, re.M):
        return
    label = collection[3:4].upper() + collection[4:] if len(collection) > 4 else collection
    replacement = f"---\ncollection: {collection}\ncollectionLabel: {label}\n"
    file_path.write_text(replacement + text[4:], encoding="utf-8")

# First pass: collect planned destinations to guard against filename collisions
entries = []
planned = {}
for path in sorted(src_dir.rglob("*")):
    if ".git" in path.relative_to(src_dir).parts:
        continue
    if not (path.is_file() or path.is_symlink()):
        continue
    rel = path.relative_to(src_dir)
    if path.suffix.lower() in (".md", ".mdx") and not path.is_symlink():
        lang = classify_md(path, rel.parts)
        stripped_name, _ = strip_lang_suffix(path.name)
        dest_root = cn_target if lang == "zh" else en_target
        dest_stripped = dest_root / rel.parent / stripped_name
        key = str(dest_stripped)
        planned.setdefault(key, []).append((path, rel, lang, dest_root, dest_stripped))
    else:
        entries.append(("asset", path, rel, "zh", cn_target / rel))

zh_count = 0
en_count = 0
asset_count = 0

for key, items in sorted(planned.items()):
    if len(items) == 1:
        path, rel, lang, dest_root, dest = items[0]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
        ensure_collection_meta(dest)
        if lang == "zh":
            zh_count += 1
        else:
            en_count += 1
    else:
        # Collision detected when stripping suffixes: preserve original filenames
        for path, rel, lang, dest_root, _ in items:
            dest = dest_root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
            ensure_collection_meta(dest)
            if lang == "zh":
                zh_count += 1
            else:
                en_count += 1

for kind, path, rel, lang, dest in entries:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        if dest.exists() or dest.is_symlink():
            dest.unlink()
        os.symlink(os.readlink(path), dest)
    else:
        shutil.copy2(path, dest)
    asset_count += 1

print(f"    ✓ Split {collection}: CN={zh_count} md, EN={en_count} md, shared assets={asset_count}")
PYEOF
}

for entry in "${SERVICES[@]}"; do
    repo_url="${entry%%|*}"
    target_dir="${entry##*|}"
    service_name="$(basename "${repo_url}" .git)"

    echo ""
    echo "==> Processing ${service_name} -> {CN,EN}/docs/${target_dir}"

    clone_dir="${TMP_DIR}/${service_name}"
    echo "    Cloning ${repo_url}..."
    git clone --depth=1 --single-branch --branch main "${repo_url}" "${clone_dir}" 2>/dev/null || {
        echo "    Warning: Failed to clone ${repo_url}, skipping..."
        continue
    }

    if [ ! -d "${clone_dir}/docs" ]; then
        echo "    Warning: No docs/ directory found in ${service_name}, skipping..."
        continue
    fi

    split_service_docs "${clone_dir}/docs" "${target_dir}"
done

echo ""
echo "==> Documentation sync complete!"
echo "    Updated directories:"
for entry in "${SERVICES[@]}"; do
    target_dir="${entry##*|}"
    cn_count=0
    en_count=0
    if [ -d "${CN_DOCS_DIR}/${target_dir}" ]; then
        cn_count="$(find "${CN_DOCS_DIR}/${target_dir}" -type f \( -name "*.md" -o -name "*.mdx" \) | wc -l | tr -d ' ')"
    fi
    if [ -d "${EN_DOCS_DIR}/${target_dir}" ]; then
        en_count="$(find "${EN_DOCS_DIR}/${target_dir}" -type f \( -name "*.md" -o -name "*.mdx" \) | wc -l | tr -d ' ')"
    fi
    echo "    - ${target_dir}: CN=${cn_count} files, EN=${en_count} files"
done
