# MoleditPy Private Plugin Installer — Template

A template for running a **private MoleditPy plugin registry —
in-house, in-lab, or enterprise** — with the official Plugin
Installer.

Labs and organisations often have plugins that cannot go to the
public registry — proprietary methods, licence-restricted tools,
unpublished analysis code. With this template they get the official
install / update experience against their own registry, with **one
line changed**.

## Quick start

1. **Use this template** (or fork it) — make your copy private if it
   will hold internal details.
2. **Rewrite one URL**: in `plugin_installer_private.py`, the
   `REMOTE_JSON_URL` constant marked `TEMPLATE:` at the top of the
   file. Point it at your hosted `plugins.json`.
3. **Fill in your registry**: replace the example entry in
   `REGISTRY/plugins.json` (official format, unchanged) and host the
   plugin files next to it or at absolute http(s) URLs.
4. **Hand out `plugin_installer_private.py`** to your users once. It is a
   normal single-file MoleditPy plugin; after that, installs and
   updates come from your registry.

How it works, in detail: [docs/DESIGN.md](docs/DESIGN.md).
Step-by-step setup and use: [docs/USAGE.md](docs/USAGE.md).

## Plugin Explorer (for forks)

The `explorer/` folder is a copy of the official Plugin Explorer
(2026.11.28, monochrome theme), retitled "(Private)" and pointed at
this repository's installer and registry. A fork that wants a web
catalogue can host it next to its `REGISTRY/plugins.json` — it reads
that file directly, and its header shows the SHA256 of the installer
download. The registry also lists the installer itself
(`plugin_installer_private`), so the private edition can update
itself like the official one.

![Plugin Explorer (Private)](img/explorer-preview.png)
