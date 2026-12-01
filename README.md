# Fortinet Icons

A mirror of the official [Fortinet Icon Library](https://icons.fortinet.com), kept current automatically.

## What's here

| Path | Contents |
|---|---|
| `icons/` | Every SVG from the library, original Fortinet filenames. Each icon has a default version and a `-white` version. `icons/Colors/` holds the brand color swatches. |
| `manifest.json` | Name, category, tags, filenames and last-modified date for every icon, plus any icons Fortinet has since removed. |
| [`CATALOG.md`](CATALOG.md) | Browsable list by category with previews. |
| [`CHANGELOG.md`](CHANGELOG.md) | What each weekly sync added or updated. |

## How it updates

`.github/workflows/sync-icons.yml` runs every Monday (11:17 UTC). It runs `scripts/sync_icons.py`, which:

1. Reads the icon metadata embedded in icons.fortinet.com.
2. Downloads `Fortinet-Icon-Library.zip` and writes any new or changed SVGs.
3. Fetches single files for anything in the metadata that the zip is missing.
4. Rebuilds `manifest.json` and `CATALOG.md`, and logs changes in `CHANGELOG.md`.

The workflow commits only when something changed. Icons that Fortinet removes stay in the repo and are listed under `removed_upstream` in `manifest.json`.

To run it now: **Actions > Sync Fortinet icons > Run workflow**. To run it locally: `python3 scripts/sync_icons.py` (Python 3.9+, no dependencies).

## Usage

Icons are Fortinet property. Follow the [Fortinet brand guidelines](https://www.fortinet.com/content/dam/maindam/CORPORATE/01_BRANDING/current/FTNT-Brand-Guidelines.pdf) when you use them.
