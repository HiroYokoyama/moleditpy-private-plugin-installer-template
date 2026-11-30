# How it works

This template lets an organisation run a **private MoleditPy plugin
registry** — for in-house plugins that cannot be published to the
official registry — using the official Plugin Installer itself, with
exactly one line changed.

## The moving parts

```
                 plugins.json                      plugin .py / .zip
                (your server)                       (your server)
                     |                                    |
   Plugin Installer  |  1. GET plugins.json               |
   (this template, --+----->  compare version + sha256    |
    one URL edited)  |  2. GET downloadUrl -------------->|
                     |  3. verify sha256, check version / |
                     |     OS / Python compatibility      |
                     v  4. install into ~/.moleditpy/plugins/
                MoleditPy loads the plugin as usual
```

1. **Registry** — `REGISTRY/plugins.json` in this template. A JSON list
   in exactly the official format (same fields: `id`, `name`,
   `version`, `downloadUrl`, `sha256`, `supported_*`, `visible`, …).
   Host it anywhere reachable over http(s): an intranet web server,
   GitHub Enterprise Pages, an S3 bucket, etc.
2. **Installer** — `plugin_installer_private.py`, a copy of the official
   Plugin Installer provided by its copyright holder under MIT for
   this template (the official edition stays LGPL-3.0-or-later).
   The logic is identical to the official file; the differences
   are naming only — the file is `plugin_installer_private.py`,
   `PLUGIN_NAME` is "Plugin Installer (Your Group)" (a placeholder
   suffix each fork replaces with its own group name), and self-references
   (settings file, CLI name, startup-check property) follow the file
   name, so the official and private editions can coexist in one
   plugins folder.
3. **The one edit** — the `REMOTE_JSON_URL` constant at the top of
   `plugin_installer_private.py`, marked with a `TEMPLATE:` comment block.
   Everything else derives from it: the registry fetch, relative
   `downloadUrl` resolution (relative URLs are resolved against the
   registry URL, so a registry and its files can live side by side),
   and user-facing error messages.

## What you get for free (unchanged official behaviour)

- Update checks at startup and on demand, GUI and CLI
  (`moleditpy -r plugin_installer_private list / check / update / install`).
- SHA-256 verification of every download against `plugins.json`.
- Safe archive handling: zip extraction limits and path-traversal
  rejection are built into the official installer.
- Compatibility gating on MoleditPy version, Python version and OS
  from the registry entry's `supported_*` fields.
- The one-name rule still applies: a plugin's registry `id` equals its
  file name (or package folder name), lowercase snake_case.

## Provenance — versions at copy time

Copied on 2026-11-28 from `HiroYokoyama/moleditpy-plugins`:

- Plugin Installer: version **2026.11.22**, at commit
  `09334ca853a4daf88f4201bd977da2339e33acee` (this template's
  `plugin_installer_private.py`, re-versioned to 0.0.0 as a template).
- Plugin Explorer: version **2026.11.30**, at commit
  `57329270f893705f2134dbdfee4f94a0f2e2945a` (the PR #76 merge,
  tagged `v2026.11.30` in the official repo).

The template does not track later official updates automatically;
when the official installer gains something a fork wants, copy the
newer file in the same way and re-apply the naming differences
listed in the file header.

## What a fork does

1. Fork (or "Use this template") and make the copy private if needed.
2. Rewrite `REMOTE_JSON_URL` in `plugin_installer_private.py` to the fork's
   own hosted `plugins.json`.
3. Replace the example entry in `REGISTRY/plugins.json` with the
   organisation's plugins; host the `.py` / `.zip` files next to it
   (relative `downloadUrl`) or anywhere http(s) (absolute URL).
4. Distribute the edited `plugin_installer_private.py` to users once (it is a
   normal single-file MoleditPy plugin). From then on, installs and
   updates flow from the private registry only.

## Explorer page

`explorer/` is the official Plugin Explorer copied into the template
(2026.11.28, including author search and exact `?n=` links), with the
title, the header installer-download link (`../plugin_installer_private.py`
at this repository's root), the footer registry link and a monochrome
theme adjusted for a private registry. It fetches
`../REGISTRY/plugins.json`, so a fork can host it next to its registry
with no build step. This repository's own GitHub Pages does **not**
serve it (excluded in `_config.yml`): those Pages render this
template's README with the site template shared by the MoleditPy
plugin repositories, for presentation only.

## Boundaries

- This template is **unofficial**: it is not the official registry,
  and plugins installed through a private registry are not reviewed
  or endorsed by the MoleditPy project. Plugins are Python code —
  a private registry should only list code the organisation trusts.
- The plugins themselves keep their own licences. Independently
  developed plugins that use MoleditPy's documented plugin API may be
  distributed under any licence, including proprietary ones (see the
  main application's LICENSING.md); this template's MIT licence does
  not extend to them.
- The official registry remains the default: an unedited copy of
  `plugin_installer_private.py` talks to the official registry exactly like
  the official installer.
