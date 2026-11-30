# Licensing

This template is licensed under the **MIT License** (see
[LICENSE](LICENSE)).

## Why MIT for this template

The point of a template is that a lab copies it, edits it, and runs
it in-house. MIT was chosen so that this is as frictionless as
possible:

- A fork may be modified and used internally — including inside a
  company — with no obligation to publish the modifications.
- The only condition is keeping the copyright and licence notice.
- Corporate and institutional licence reviews pass MIT quickly,
  which matters for the in-house / in-lab use this template is for.

## Relation to the official edition

`plugin_installer_private.py` is a copy of the Plugin Installer in
the official `moleditpy-plugins` repository, where it is licensed
**LGPL-3.0-or-later**, and that edition remains LGPL.

Both editions can legitimately coexist because the copyright holder
of the copied code is the same person: a licence is a permission
granted *by* the copyright holder, so the holder may also release
the same code under MIT for this template. The authorship of the
copied files was verified before this template was published — in
the source repositories' histories, the installer, the Explorer and
the site template files are authored by the copyright holder alone
(the Explorer additionally contains commits by the project's bot
account, made at the holder's direction and merged by him).

If you received the installer from the official repository, the
LGPL terms of that copy apply to it; if you received it as part of
this template, the MIT terms apply.

## Plugins distributed through a private registry

Plugins keep their own licences; this template's MIT licence does
not extend to them. Independently developed plugins that use
MoleditPy's documented plugin API may be distributed under any
licence, including proprietary ones (see the main application's
LICENSING.md) — which is what makes closed in-house distribution
through a private registry possible.

## Third-party components

This template bundles no third-party code. The installer declares
`PySide6-Essentials` as a dependency (provided by the MoleditPy
installation, under its own LGPL / commercial terms) and otherwise
uses only the Python standard library. The Explorer and the site
template link to external resources (the main application's
stylesheet and favicon, the Inter font from Google Fonts) without
copying them.
