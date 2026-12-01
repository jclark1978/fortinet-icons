# Fortinet Icons: guide for AI agents

This repo mirrors the official Fortinet Icon Library (https://icons.fortinet.com). The mirror updates every Monday. Use it to find and insert Fortinet icons into branded deliverables.

Base URL for every file: `https://raw.githubusercontent.com/jclark1978/fortinet-icons/main/`

## Find an icon (cheapest first)

1. **Fortinet product?** (FortiGate, FortiNAC, FortiSASE, ...): read `index/products.json` (about 30 KB). Each product has a `primary` icon with full URLs, plus `variants` (name -> file) for cloud, VM, appliance size and so on. Read any `note` field.
2. **A concept, service, industry or form factor?** (zero trust, SD-WAN, hospital, ransomware, ...): read the matching category file in `index/categories/`. Each file is under 21 KB:

   | File | Covers |
   |---|---|
   | `secure-networking.csv` | NGFW and firewall types, SD-WAN, routing, switching, FortiExtender, network concepts, business outcomes |
   | `unified-sase.csv` | SASE, ZTNA, cloud security, endpoint, application and API security, identity |
   | `security-operations.csv` | SOC, analytics, sandbox, MDR, vulnerability management, AI security |
   | `fortiguard-services.csv` | FortiGuard services, named threats (ransomware families, CVEs), threat types |
   | `devices-and-verticals.csv` | Industries, buildings, OT and IoT devices, some general business icons |
   | `form-factors.csv` | Appliances, rack units, ASICs/SPUs, VMs, FortiOS version badges |
   | `platforms.csv`, `pillars.csv` | Fortinet platform and strategy pillars |
   | `logos.csv` | Fortinet logo and logomark |

   Fortinet assigns these categories, and they overlap. If the first file has no match, go to step 3.

3. **Not sure of the category, or no match?** Search `index/icons.csv` (all 798 icons, about 90 KB). Search it; don't load it all if you can avoid it.

CSV columns: `name, category, file, has_white, keywords` (keywords separated by `;`).

## Build the URL

`file` is already URL-encoded. Don't encode it again.

| Need | URL |
|---|---|
| SVG, default | `<base>icons/<file>.svg` |
| SVG, white | `<base>icons/<file>-white.svg` (only if `has_white` = `y`) |
| PNG, default | `<base>png/<file>.png` |
| PNG, white | `<base>png/<file>-white.png` (only if `has_white` = `y`) |

PNGs are 512 px wide with transparent backgrounds.

## Pick the format

- **Word (.docx), PowerPoint (.pptx), Excel, PDF builders, or anything that can't embed SVG:** use the PNG.
- **HTML, web pages, SVG diagrams, React:** use the SVG.

## Pick the color version

- **Light or white background:** use the default version. Default icons use dark grey (`#464646`) line work with Fortinet red (`#DA291C`) and accent colors.
- **Dark or red background:** use the `-white` version.
- If `has_white` is `n`, use the default version on a light area only.

## Usage rules

- Use icons as supplied. Don't recolor, stretch, crop, rotate or add effects. Keep the aspect ratio.
- Use one style per deliverable. Don't mix default and white versions on the same background.
- Use an icon only where it means something (a product, a capability, an industry). Don't add icons as decoration.
- The Fortinet logo is in `logos.csv`. Follow the brand guidelines for logo placement and clear space: https://www.fortinet.com/content/dam/maindam/CORPORATE/01_BRANDING/current/FTNT-Brand-Guidelines.pdf
- If no icon fits, use none. Don't substitute an icon that only looks close.

## Other files

| File | Use |
|---|---|
| `manifest.json` | Full metadata: original tags, last-modified dates, icons Fortinet has removed (`removed_upstream`). Large; use only when the index isn't enough. |
| `CATALOG.md` | Human preview page. Not needed by agents. |
| `CHANGELOG.md` | What each weekly sync added or changed. |
| `index/product-overrides.json` | Manual corrections to product primaries. Maintainers edit this file. |
