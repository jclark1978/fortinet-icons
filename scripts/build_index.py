#!/usr/bin/env python3
"""Build the AI-facing files from manifest.json and icons/.

Outputs:
  png/<name>.png                 512px-wide transparent PNG of every SVG
  index/icons.csv                one compact row per icon
  index/categories/<slug>.csv    same rows, split by category
  index/products.json            Forti* product -> primary icon + variants

Run on its own to rebuild everything, or import and call build(changed)
from sync_icons.py so only changed SVGs are re-rendered.
"""

import csv
import io
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICON_DIR = ROOT / "icons"
PNG_DIR = ROOT / "png"
INDEX_DIR = ROOT / "index"
OVERRIDES = ROOT / "index" / "product-overrides.json"
RAW = "https://raw.githubusercontent.com/jclark1978/fortinet-icons/main/"
PNG_WIDTH = 512
FIELDS = ["name", "category", "file", "has_white", "keywords"]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def enc(name):
    return urllib.parse.quote(name)


def stem(name):
    return name[:-4] if name.lower().endswith(".svg") else name


# ---------------------------------------------------------------- PNGs
def render_pngs(changed=None):
    """Render PNGs for changed SVGs and for any SVG that has no PNG yet."""
    tool = shutil.which("rsvg-convert")
    if not tool:
        print("WARN: rsvg-convert not found, PNGs not rendered", file=sys.stderr)
        return 0
    changed = set(changed or [])
    n = 0
    for svg in sorted(ICON_DIR.rglob("*.svg")):
        rel = svg.relative_to(ICON_DIR).as_posix()
        png = PNG_DIR / (stem(rel) + ".png")
        if png.exists() and rel not in changed:
            continue
        png.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(
            [tool, "-w", str(PNG_WIDTH), "-f", "png", "-o", str(png), str(svg)],
            capture_output=True, text=True,
        )
        if r.returncode:
            print(f"WARN: render failed for {rel}: {r.stderr.strip()}", file=sys.stderr)
            continue
        n += 1
    return n


# ---------------------------------------------------------------- index
def clean_keywords(e):
    seen, out = set(), []
    drop = {e.get("Category", "").lower(), e.get("Name", "").lower()}
    for t in (e.get("Tags") or "").split(","):
        t = t.strip()
        k = t.lower()
        if not t or k in seen or k in drop:
            continue
        seen.add(k)
        out.append(k)
    return "; ".join(out)


def row(e):
    return {
        "name": e["Name"],
        "category": e.get("Category", ""),
        "file": enc(stem(e["Path"])),
        "has_white": "y" if e.get("White Path") else "n",
        "keywords": clean_keywords(e),
    }


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    path.write_text(buf.getvalue())


def urls(e):
    s = enc(stem(e["Path"]))
    out = {"svg": f"{RAW}icons/{s}.svg", "png": f"{RAW}png/{s}.png"}
    if e.get("White Path"):
        w = enc(stem(e["White Path"]))
        out["svg_white"] = f"{RAW}icons/{w}.svg"
        out["png_white"] = f"{RAW}png/{w}.png"
    return out


PRODUCT_RE = re.compile(r"\bForti(?!net\b)[A-Za-z0-9]+")


def build_products(icons):
    overrides = json.loads(OVERRIDES.read_text()) if OVERRIDES.exists() else {}
    by_name = {e["Name"].lower(): e for e in icons}
    groups = {}
    for e in icons:
        for p in set(PRODUCT_RE.findall(e["Name"])):
            groups.setdefault(p, []).append(e)
    products = {}
    for p in sorted(groups, key=str.lower):
        members = groups[p]
        forced = overrides.get(p, {}).get("primary")
        primary = by_name.get(forced.lower()) if forced else None
        if primary is None:
            exact = [m for m in members if m["Name"].lower() == p.lower()]
            primary = exact[0] if exact else min(members, key=lambda m: (len(m["Name"]), m["Name"]))
        variants = sorted((m for m in members if m is not primary), key=lambda m: m["Name"])
        u = urls(primary)
        products[p] = {
            "primary": primary["Name"],
            "svg": u["svg"],
            "png": u["png"],
            "has_white": bool(primary.get("White Path")),
        }
        if variants:
            products[p]["variants"] = {m["Name"]: enc(stem(m["Path"])) for m in variants}
        note = overrides.get(p, {}).get("note")
        if note:
            products[p]["note"] = note
    out = {
        "_about": "Forti* product name -> icon. Use 'primary' unless a variant "
                  "matches the context better (cloud, VM, appliance size, etc.). "
                  "Variants map name -> file. URLs: " + RAW + "icons/<file>.svg, "
                  + RAW + "png/<file>.png; white version: add -white before the "
                  "extension (only when has_white is true). "
                  "Edit index/product-overrides.json to change a primary.",
        "products": products,
    }
    (INDEX_DIR / "products.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return len(products)


def build_index(manifest):
    icons = manifest["icons"]
    rows = [row(e) for e in icons]
    write_csv(INDEX_DIR / "icons.csv", rows)
    cat_dir = INDEX_DIR / "categories"
    if cat_dir.exists():
        shutil.rmtree(cat_dir)
    cats = {}
    for r in rows:
        cats.setdefault(r["category"] or "Uncategorized", []).append(r)
    for c, rs in cats.items():
        write_csv(cat_dir / f"{slug(c)}.csv", rs)
    return len(rows), len(cats), build_products(icons)


def build(changed=None):
    manifest = json.loads((ROOT / "manifest.json").read_text())
    n_png = render_pngs(changed)
    n_rows, n_cats, n_prod = build_index(manifest)
    print(f"AI files: {n_png} PNGs rendered, {n_rows} index rows, "
          f"{n_cats} categories, {n_prod} products")


if __name__ == "__main__":
    build()
