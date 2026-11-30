# Usage

How a lab (or any group) runs its own private MoleditPy plugin
registry with this template, and how its members use it.

Nothing in this template is specific to GitHub: the registry is a
static `plugins.json` plus plugin files, and the installer is one
Python file that reads one URL. The whole setup can be copied to
any server that serves files over http(s).

## For the lab (setting up)

1. **Copy this template** — "Use this template" / fork on GitHub,
   download the archive, or copy the folder. The licence is MIT
   (see [LICENSING.md](../LICENSING.md)), so in-house modification
   and redistribution are fine.
2. **Decide where the registry lives.** Any http(s) location works:
   an intranet web server, a lab machine running a static file
   server, object storage (S3 etc.), GitLab / GitHub Enterprise
   Pages, or a public GitHub Pages site for a public collection.
3. **Edit one line.** In `plugin_installer_private.py`, rewrite the
   `REMOTE_JSON_URL` constant (marked with a `TEMPLATE:` comment
   block) to the URL of your `plugins.json`. Also replace the
   `(Your Group)` placeholder in `PLUGIN_NAME` and set
   `PLUGIN_AUTHOR` to your lab's name (it may stay empty).
4. **Register your plugins** with the helper script (or by editing
   `REGISTRY/plugins.json` directly — the format is the official
   registry format, unchanged):

   ```
   python scripts/register_local_plugin.py path/to/my_plugin.py
   ```

   It reads the `PLUGIN_*` constants from a local `.py` / `.zip`,
   computes its SHA-256, copies the file next to `plugins.json`
   (so `downloadUrl` is just the file name, resolved against the
   registry URL) and adds or updates the entry. Because relative
   `downloadUrl`s travel with the folder, the whole registry can
   later be copied to another server with no further edits beyond
   step 3. Use `--download-url` when a plugin file is hosted
   somewhere else, at an absolute http(s) URL.
5. **Hand out the installer once.** Give members the edited
   `plugin_installer_private.py` to place in their MoleditPy
   plugins folder (`~/.moleditpy/plugins/`). It coexists with the
   official Plugin Installer: different file name, different
   settings file.

## For members (using it)

- Install, update and remove the lab's plugins from the
  "Plugin Installer (Your Group)" window inside MoleditPy, or from
  the terminal:

  ```
  moleditpy -r plugin_installer_private list
  moleditpy -r plugin_installer_private install <id>
  moleditpy -r plugin_installer_private update --all
  moleditpy -r plugin_installer_private check
  ```

- Every download is verified against the SHA-256 recorded in the
  registry, and compatibility (MoleditPy / Python / OS) is checked
  before installing — the same behaviour as the official installer.
  Plain http on an intranet is acceptable for the same reason: the
  hash, not the transport, is what the installer trusts.

## Optional: a catalogue page

Place `explorer/` next to the `REGISTRY/` folder on the same server
and it works as a searchable catalogue page: it fetches
`../REGISTRY/plugins.json` relative to itself, with no build step.
It is a static page; hosting it is independent of the installer
itself.

## Moving servers

Copy the registry folder (and the explorer, if used) to the new
server, rewrite `REMOTE_JSON_URL` in the installer to the new
location, and redistribute that one file — or keep the old URL
redirecting. Registry entries with relative `downloadUrl`s need no
changes.
