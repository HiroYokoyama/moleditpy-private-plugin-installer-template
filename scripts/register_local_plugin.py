#!/usr/bin/env python3
"""
Register or update a local plugin file in REGISTRY/plugins.json.

Unlike the official registry's tooling, which registers plugins from
GitHub Release URLs, this helper works on a local .py or .zip file --
the way an in-house / in-lab registry is usually published:

    python scripts/register_local_plugin.py path/to/my_plugin.py

It reads the PLUGIN_* constants from the file, computes its SHA-256,
copies the file next to plugins.json (so the entry's downloadUrl is
just the file name, resolved against the registry URL), and inserts
or updates the entry. Existing fields the helper does not know about
are preserved on update.

Options:
    --registry PATH     plugins.json to update
                        (default: REGISTRY/plugins.json)
    --download-url URL  use this downloadUrl instead of copying the
                        file next to plugins.json (e.g. an absolute
                        http(s) URL, when the file is hosted elsewhere)
    --license TEXT      licence label if the plugin declares none
                        (default: keep the existing one, or Proprietary)
    --author-url URL    author link (default: keep the existing one)
    --tags a,b          override PLUGIN_TAGS
    --hidden            register with "visible": false
"""

import argparse
import ast
import datetime
import hashlib
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")
DEFAULT_PYTHON_SPEC = ">=3.10, <3.15"
DEFAULT_OS_LIST = ["Windows", "macOS", "Linux", "WSL"]
VALID_OS = {name.lower(): name for name in DEFAULT_OS_LIST}

STRING_CONSTANTS = {
    "PLUGIN_NAME": "name",
    "PLUGIN_VERSION": "version",
    "PLUGIN_AUTHOR": "author",
    "PLUGIN_DESCRIPTION": "description",
    "PLUGIN_LICENSE": "license",
    "PLUGIN_SUPPORTED_MOLEDITPY_VERSION": "supported_moleditpy_version",
    "PLUGIN_SUPPORTED_PYTHON_VERSION": "supported_python_version",
}
LIST_CONSTANTS = {
    "PLUGIN_TAGS": "tags",
    "PLUGIN_DEPENDENCIES": "dependencies",
    "PLUGIN_OPTIONAL_DEPENDENCIES": "optionalDependencies",
    "PLUGIN_SUPPORTED_OS": "supported_os",
}


def parse_constants(source: str) -> dict:
    """Extract PLUGIN_* constants from plugin source, without running it."""
    meta = {}
    for const, key in STRING_CONSTANTS.items():
        m = re.search(rf"^\s*{const}\s*=\s*(['\"])(.*?)\1", source, re.MULTILINE)
        if m:
            meta[key] = m.group(2).strip()
    for const, key in LIST_CONSTANTS.items():
        m = re.search(rf"^\s*{const}\s*=\s*(\[.*?\])", source, re.MULTILINE | re.DOTALL)
        if m:
            try:
                value = ast.literal_eval(m.group(1))
            except (ValueError, SyntaxError):
                continue
            if isinstance(value, (list, tuple)):
                meta[key] = [str(v) for v in value]
    if "supported_os" in meta:
        meta["supported_os"] = [
            VALID_OS[v.strip().lower()]
            for v in meta["supported_os"]
            if v.strip().lower() in VALID_OS
        ]
    return meta


def read_plugin(path: Path) -> tuple[str, dict]:
    """Return (plugin id, metadata) for a .py file or a .zip package."""
    if path.suffix == ".py":
        return path.stem, parse_constants(path.read_text(encoding="utf-8"))
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as zf:
            names = [n for n in zf.namelist() if not n.endswith("/")]
            init = [n for n in names if n.count("/") == 1 and n.endswith("/__init__.py")]
            single = [n for n in names if "/" not in n and n.endswith(".py")]
            if init:
                target = init[0]
                plugin_id = target.split("/")[0]
            elif len(single) == 1:
                target = single[0]
                plugin_id = Path(target).stem
            else:
                sys.exit("error: cannot find a package __init__.py or a "
                         "single top-level .py in the zip")
            source = zf.read(target).decode("utf-8")
        return plugin_id, parse_constants(source)
    sys.exit("error: expected a .py or .zip plugin file")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("file", type=Path, help="local .py or .zip plugin file")
    parser.add_argument("--registry", type=Path, default=Path("REGISTRY/plugins.json"))
    parser.add_argument("--download-url")
    parser.add_argument("--license", dest="license_label")
    parser.add_argument("--author-url")
    parser.add_argument("--tags")
    parser.add_argument("--hidden", action="store_true")
    args = parser.parse_args()

    if not args.file.is_file():
        sys.exit(f"error: no such file: {args.file}")
    if not args.registry.is_file():
        sys.exit(f"error: no such registry: {args.registry}")

    plugin_id, meta = read_plugin(args.file)
    if not ID_RE.match(plugin_id):
        sys.exit(f"error: plugin id {plugin_id!r} must be lowercase snake_case "
                 "(it must equal the file name without .py, or the package "
                 "folder name)")
    if not meta.get("name") or not meta.get("version"):
        sys.exit("error: PLUGIN_NAME and PLUGIN_VERSION must be declared "
                 "in the plugin file")

    entries = json.loads(args.registry.read_text(encoding="utf-8"))
    existing = next((e for e in entries if e.get("id") == plugin_id), None)
    today = datetime.date.today().isoformat()

    entry = dict(existing) if existing else {}
    entry.update(meta)
    entry["id"] = plugin_id
    entry["sha256"] = hashlib.sha256(args.file.read_bytes()).hexdigest()
    entry["firstAppeared"] = entry.get("firstAppeared", today)
    entry["lastUpdated"] = today
    entry.setdefault("author", "")
    entry.setdefault("authorUrl", "")
    if args.author_url is not None:
        entry["authorUrl"] = args.author_url
    if args.tags:
        entry["tags"] = [t.strip() for t in args.tags.split(",") if t.strip()]
    entry.setdefault("tags", [])
    entry.setdefault("dependencies", [])
    if args.license_label:
        entry["license"] = args.license_label
    elif "license" not in entry:
        entry["license"] = "Proprietary"
        print("note: no PLUGIN_LICENSE declared; recorded as Proprietary "
              "(change with --license)")
    entry.setdefault("supported_python_version", DEFAULT_PYTHON_SPEC)
    entry.setdefault("supported_os", DEFAULT_OS_LIST)
    entry["visible"] = not args.hidden if existing is None else (
        False if args.hidden else existing.get("visible", True))

    if args.download_url:
        entry["downloadUrl"] = args.download_url
    else:
        dest = args.registry.parent / args.file.name
        if args.file.resolve() != dest.resolve():
            shutil.copyfile(args.file, dest)
        entry["downloadUrl"] = args.file.name

    if existing:
        entries[entries.index(existing)] = entry
        action = "updated"
    else:
        entries.append(entry)
        action = "registered"
    args.registry.write_text(
        json.dumps(entries, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"{action}: {plugin_id} {entry['version']} "
          f"(sha256 {entry['sha256'][:12]}..., downloadUrl {entry['downloadUrl']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
