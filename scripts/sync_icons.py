#!/usr/bin/env python3
"""Sync the Fortinet Icon Library (https://icons.fortinet.com) into this repo.

Sources:
  * Fortinet-Icon-Library.zip  - every SVG in the library (primary download)
  * iconData.json              - metadata (name, category, tags, last modified),
                                 read from the copy embedded in the home page,
                                 with the standalone URL as a fallback
  * /icons/<file>              - single-file fallback for anything the zip lacks

Only new or changed files are written. Icons removed upstream are kept and
listed in manifest.json under "removed_upstream". Standard library only.
"""

import datetime as dt
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

BASE = "https://icons.fortinet.com"
ZIP_URL = f"{BASE}/Fortinet-Icon-Library.zip"
ROOT = Path(__file__).resolve().parent.parent
ICON_DIR = ROOT / "icons"
MANIFEST = ROOT / "manifest.json"
CATALOG = ROOT / "CATALOG.md"
CHANGELOG = ROOT / "CHANGELOG.md"
UA = "Mozilla/5.0 (fortinet-icons sync; +https://github.com/jclark1978/fortinet-icons)"


def fetch(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"GET {url} failed after {tries} tries: {last}")


def load_metadata():
    """Return (icon list, library version string or None)."""
    page = fetch(BASE + "/").decode("utf-8", "replace")
    m = re.search(r"Version:\s*(v[\d.]+)", page)
    version = m.group(1) if m else None
    m = re.search(
        r'<script[^>]*data-url="/iconData\.json"[^>]*>(.*?)</script>', page, re.S
    )
    if m:
        outer = json.loads(m.group(1))
        body = outer.get("body", outer)
        icons = json.loads(body) if isinstance(body, str) else body
    else:
        icons = json.loads(fetch(BASE + "/iconData.json"))
    if not isinstance(icons, list) or not icons:
        raise RuntimeError("Icon metadata not found or empty")
    return icons, version


def safe_name(name):
    p = Path(name)
    if p.is_absolute() or ".." in p.parts:
        raise RuntimeError(f"Unsafe path in source: {name!r}")
    return p


def write_if_changed(rel, data):
    """Write icons/<rel>. Returns 'added', 'updated', or None."""
    dest = ICON_DIR / safe_name(rel)
    if dest.exists():
        if dest.read_bytes() == data:
            return None
        status = "updated"
    else:
        status = "added"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return status


def main():
    icons, version = load_metadata()
    print(f"Metadata: {len(icons)} icons, library {version or 'version unknown'}")

    zdata = zipfile.ZipFile(io.BytesIO(fetch(ZIP_URL)))
    zfiles = {i.filename: i for i in zdata.infolist() if not i.is_dir()}
    print(f"Zip: {len(zfiles)} files")

    changes = {"added": [], "updated": []}

    # 1. Everything in the zip (includes the Colors/ swatches).
    for name, info in sorted(zfiles.items()):
        if not name.lower().endswith(".svg"):
            continue
        st = write_if_changed(name, zdata.read(info))
        if st:
            changes[st].append(name)

    # 2. Anything listed in the metadata but missing from the zip.
    for e in icons:
        for key in ("Path", "White Path"):
            name = e.get(key)
            if name and name not in zfiles:
                url = f"{BASE}/icons/{urllib.parse.quote(name)}"
                try:
                    st = write_if_changed(name, fetch(url))
                    if st:
                        changes[st].append(name)
                except RuntimeError as err:
                    print(f"WARN: {err}", file=sys.stderr)

    # 3. Manifest (keeps a record of icons Fortinet later removes).
    old = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    current_ids = {e["ID"] for e in icons}
    removed = {i["ID"]: i for i in old.get("removed_upstream", [])}
    for e in old.get("icons", []):
        if e["ID"] not in current_ids:
            removed[e["ID"]] = e
    for i in current_ids:
        removed.pop(i, None)

    icons_sorted = sorted(icons, key=lambda e: (e.get("Category", ""), e.get("Name", "")))
    today = dt.date.today().isoformat()
    any_change = bool(changes["added"] or changes["updated"]) or old.get("icons") != icons_sorted
    manifest = {
        "source": BASE,
        "library_version": version or old.get("library_version"),
        "last_changed": today if any_change else old.get("last_changed", today),
        "icon_count": len(icons),
        "icons": icons_sorted,
        "removed_upstream": sorted(removed.values(), key=lambda e: e["ID"]),
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")

    write_catalog(manifest)

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_index  # noqa: E402
    build_index.build(changes["added"] + changes["updated"])

    if not old:
        CHANGELOG.write_text(
            "# Changelog\n\nIcons added or updated by the weekly sync.\n\n"
            f"## {today}" + (f" (library {version})" if version else "")
            + f"\n\nInitial import: {len(changes['added'])} files.\n"
        )
    elif changes["added"] or changes["updated"]:
        log_changes(today, version, changes)

    summary = f"{len(changes['added'])} added, {len(changes['updated'])} updated"
    print("Result:", summary)
    for k in ("added", "updated"):
        for n in changes[k]:
            print(f"  {k}: {n}")
    # Commit message for the workflow.
    (ROOT / ".sync_summary").write_text(
        f"Icon sync {today}: {summary}" + (f" (library {version})" if version else "") + "\n"
    )


def write_catalog(m):
    lines = [
        "# Fortinet Icon Catalog",
        "",
        f"Mirrored from <{m['source']}>. Library {m['library_version'] or ''}, "
        f"{m['icon_count']} icons. Last changed {m['last_changed']}.",
        "",
        "Generated by `scripts/sync_icons.py`. Do not edit by hand.",
        "",
    ]
    by_cat = {}
    for e in m["icons"]:
        by_cat.setdefault(e.get("Category") or "Uncategorized", []).append(e)
    lines.append("## Categories\n")
    for cat in sorted(by_cat):
        anchor = re.sub(r"[^a-z0-9 -]", "", cat.lower()).replace(" ", "-")
        lines.append(f"- [{cat}](#{anchor}) ({len(by_cat[cat])})")
    lines.append("")
    for cat in sorted(by_cat):
        lines += [f"## {cat}", "", "| Icon | Name | Default | White | Tags |", "|---|---|---|---|---|"]
        for e in by_cat[cat]:
            p = urllib.parse.quote(e["Path"])
            w = urllib.parse.quote(e.get("White Path") or "")
            white = f"[svg](icons/{w})" if w else ""
            tags = (e.get("Tags") or "").replace("|", "/")
            lines.append(
                f'| <img src="icons/{p}" width="32" height="32"> | {e["Name"]} '
                f"| [svg](icons/{p}) | {white} | {tags} |"
            )
        lines.append("")
    CATALOG.write_text("\n".join(lines))


def log_changes(today, version, changes):
    head = "# Changelog\n\nIcons added or updated by the weekly sync.\n"
    body = CHANGELOG.read_text() if CHANGELOG.exists() else head
    if not body.startswith("# Changelog"):
        body = head + body
    entry = [f"\n## {today}" + (f" (library {version})" if version else "")]
    for k in ("added", "updated"):
        if changes[k]:
            entry.append(f"\n**{k.title()} ({len(changes[k])})**\n")
            entry += [f"- {n}" for n in changes[k]]
    # Newest entry goes right after the header.
    idx = body.find("\n## ")
    entry_txt = "\n".join(entry) + "\n"
    body = body.rstrip() + "\n" + entry_txt if idx == -1 else body[:idx] + entry_txt + body[idx:]
    CHANGELOG.write_text(body)


if __name__ == "__main__":
    main()
