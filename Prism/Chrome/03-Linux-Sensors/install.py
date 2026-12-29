#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Register the local sensor helper for one unpacked Scarlet dashboard in one browser."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

NAME = "org.scarletprotocol.sensors"


def checked(path, home):
    if not path.is_absolute() or home not in path.parents or path.resolve() != path:
        raise ValueError(f"Expected a path under your home directory without links. Check {path}")
    for parent in path.parents:
        if parent == home:
            break
        if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
            raise ValueError(f"Preserving existing path {parent}")
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"Preserving existing path {path}")
    return path


def manage(extension_id, browser, action):
    if os.geteuid() == 0:
        raise ValueError("Run this as your normal desktop user.")
    if not re.fullmatch("[a-p]{32}", extension_id):
        raise ValueError("Copy the dashboard's 32-letter ID from chrome://extensions.")
    if browser not in ("google-chrome", "chromium"):
        raise ValueError("Unsupported browser.")
    home = Path.home().resolve()
    data = Path(os.environ.get("XDG_DATA_HOME") or home / ".local/share")
    config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    target = checked(data / "scarlet-protocol/sensors" / browser / extension_id / "host.py", home)
    manifest = checked(config / browser / "NativeMessagingHosts" / (NAME + ".json"), home)
    source = Path(__file__).resolve().with_name("host.py")
    if source.is_symlink() or not source.is_file():
        raise ValueError("Missing or linked host.py. Restore the original package.")
    registration = {
        "name": NAME,
        "description": "Scarlet Protocol local Linux readings",
        "path": str(target),
        "type": "stdio",
        "allowed_origins": [f"chrome-extension://{extension_id}/"],
    }
    components = [(target, source.read_bytes(), 0o700),
                  (manifest, (json.dumps(registration, indent=2) + "\n").encode(), 0o600)]
    for path, payload, mode in components:
        if path.exists():
            if path.read_bytes() != payload:
                raise ValueError(f"Preserving an existing or changed file at {path}")
            if mode == 0o700 and action != "remove" and not os.access(path, os.X_OK):
                raise ValueError(f"Existing helper lacks execute permission at {path}")
        elif action == "verify":
            raise ValueError(f"Missing {path}")
    if action == "install":
        added = []
        try:
            for path, payload, mode in components:
                if path.exists():
                    continue
                path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    added.append(path)
                    os.fchmod(stream.fileno(), mode)
                    stream.write(payload)
            if any(path.read_bytes() != payload for path, payload, _ in components):
                raise ValueError("Could not verify both installed files.")
        except BaseException:
            for path in reversed(added):
                path.unlink()
            raise
        print("Installed. Open the dashboard and choose Connect sensors.")
    elif action == "remove":
        for path, payload, _ in reversed(components):
            if path.exists() and checked(path, home).read_bytes() == payload:
                path.unlink()
        print("Sensor registration and matching helper removed.")
    else:
        print("Verified sensor registration and helper.")
    print(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extension_id", help="ID of 02-Animated-New-Tab")
    parser.add_argument("--browser", choices=("google-chrome", "chromium"), default="google-chrome")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--remove", dest="action", action="store_const", const="remove")
    actions.add_argument("--verify", dest="action", action="store_const", const="verify")
    args = parser.parse_args()
    try:
        manage(args.extension_id, args.browser, args.action or "install")
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
