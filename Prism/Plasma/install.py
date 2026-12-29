#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Install selectable Scarlet Protocol components for the current user only."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

SOURCE = Path(__file__).resolve().parent
HOME = Path.home().resolve()
THEME = "ScarletProtocol10"
EFFECTS = "aperture contour ignition inertia overdrive recall slipstream transit".split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe(path):
    require(path.is_absolute() and HOME in path.parents and path.resolve() == path,
            f"Expected an unlinked location under your home directory. Check {path}")
    for parent in path.parents:
        if parent == HOME:
            break
        require(not parent.is_symlink() and (not parent.exists() or parent.is_dir()),
                f"Preserving existing path {parent}")
    require(not path.is_symlink(), f"Preserving a link at {path}")
    return path


def xdg(key, fallback):
    return safe(Path(os.environ.get(key) or HOME / fallback))


def components():
    data = xdg("XDG_DATA_HOME", ".local/share")
    config = xdg("XDG_CONFIG_HOME", ".config")
    groups = {}
    desktop = [f"aurorae/themes/{THEME}", f"color-schemes/{THEME}.colors",
               f"plasma/desktoptheme/{THEME}", f"plasma/look-and-feel/{THEME}",
               "plasma/plasmoids/org.scarletprotocol.afterglow.launcher",
               "wallpapers/ScarletAfterglow"]
    desktop += ["plasma/wallpapers/org.scarletprotocol." + name
                for name in ("satin", "glass", "instrument", "afterglow")]
    groups["desktop"] = {f"data/{key}": data / key for key in desktop}
    groups["effects"] = {f"data/kwin/effects/kwin6_effect_scarlet_{name}":
                         data / "kwin/effects" / ("kwin6_effect_scarlet_" + name)
                         for name in EFFECTS}
    groups["toolkits"] = {f"config/{key}": config / key for key in
                          (f"Kvantum/{THEME}", f"qt5ct/colors/{THEME}.conf",
                           f"qt6ct/colors/{THEME}.conf")}
    groups["toolkits"][f"data/themes/{THEME}"] = data / "themes" / THEME
    groups["pointer"] = {"cursor": data / "scarlet10/cursor"}
    groups["terminal"] = {"terminal": data / "scarlet10/terminal",
                          f"terminal/{THEME}.colorscheme": data / f"konsole/{THEME}.colorscheme"}
    return groups


def tree(root):
    """Capture relative names, empty directories and content without following links."""
    entries = {}
    def visit(path):
        key = str(path.relative_to(root))
        require(not path.is_symlink(), f"Preserving a link at {path}")
        if path.is_dir():
            entries[key] = None
            for child in sorted(path.iterdir()):
                visit(child)
        else:
            require(path.is_file(), f"Missing or unsupported file {path}")
            with path.open("rb") as stream:
                digest = hashlib.sha256()
                for chunk in iter(lambda: stream.read(65536), b""):
                    digest.update(chunk)
            entries[key] = digest.hexdigest()
    visit(root)
    return entries


def write_receipt(path, owned):
    if not owned:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write((json.dumps({"scarlet-plasma-10.3": owned}, indent=2) + "\n").encode())
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def install_one(source, target, entries, receipt, owned):
    created = []
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        for name, digest in entries.items():
            dst = safe(target / name)
            if digest is None:
                dst.mkdir()
                created.append(dst)
            else:
                with dst.open("xb") as stream:
                    created.append(dst)
                    stream.write((source / name).read_bytes())
                if dst.name == "scarlet-cursor":
                    dst.chmod(0o755)
        require(tree(target) == entries, f"Installation verification failed at {target}")
        # Keep the copy and its receipt together even if recording fails.
        write_receipt(receipt, owned)
    except BaseException:
        for dst in reversed(created):
            if dst.is_dir():
                dst.rmdir()
            else:
                dst.unlink()
        raise


def main():
    require(os.geteuid() != 0, "Run this as your normal desktop user.")
    groups = components()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "install", "verify", "uninstall"))
    parser.add_argument("groups", nargs="*", metavar="GROUP",
                        help="Default is all groups. Choose from " + ", ".join(groups))
    args = parser.parse_args()
    require(set(args.groups) <= groups.keys(), "Unknown component group. See --help.")
    selected = {key: safe(dest) for group in (args.groups or groups)
                for key, dest in groups[group].items()}
    state = xdg("XDG_STATE_HOME", ".local/state")
    receipt = safe(state / "scarlet-protocol-plasma/10.3.json")
    owned = {}
    if receipt.exists():
        require(receipt.is_file(), f"Unexpected receipt type at {receipt}")
        record = json.loads(receipt.read_text())
        require(isinstance(record, dict) and set(record) == {"scarlet-plasma-10.3"},
                f"Preserving unrelated file at {receipt}")
        owned = record["scarlet-plasma-10.3"]
        require(isinstance(owned, dict) and set(owned) <= {k for g in groups.values() for k in g},
                f"Unknown installation record at {receipt}")
    tasks = []
    # Preflight the entire selection before any writes, including on uninstall.
    for key, target in selected.items():
        if args.action == "uninstall" and key not in owned:
            continue
        source = SOURCE / key
        require(source.resolve() == source, f"Linked package source {source}")
        entries = tree(source)
        stamp = [str(target), hashlib.sha256(json.dumps(entries).encode()).hexdigest()]
        require(key not in owned or owned[key] == stamp,
                f"Package or destination changed. Preserving {target}")
        exists = target.exists()
        if exists:
            require(tree(target) == entries, f"Preserving different contents at {target}")
            if key == "cursor" and args.action == "verify":
                require(os.access(target / "scarlet-cursor", os.X_OK), "Pointer Light is not executable.")
        if args.action == "verify":
            require(exists, f"Missing {target}")
        if args.action == "plan":
            print("Keep" if exists else "Add", target)
        elif args.action == "uninstall" or (args.action == "install" and not exists):
            tasks.append((key, source, target, entries, stamp, exists))
    for key, source, target, entries, stamp, exists in tasks:
        safe(target)
        if args.action == "install":
            owned[key] = stamp
            install_one(source, target, entries, receipt, owned)
        else:
            if exists:
                require(tree(target) == entries, f"Preserving changed target {target}")
                for name, digest in reversed(list(entries.items())):
                    dst = safe(target / name)
                    if digest is None:
                        dst.rmdir()
                    else:
                        dst.unlink()
            del owned[key]
            write_receipt(receipt, owned)
        print(args.action, target)
    if args.action == "verify":
        print(f"Verified {len(selected)} components.")
    elif args.action != "plan":
        print(f"{len(tasks)} installation records updated. Desktop selections are unchanged.")


if __name__ == "__main__":
    try:
        # A directory lock avoids creating a lock file for plan and verify.
        fd = os.open(HOME, os.O_DIRECTORY | os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            main()
        finally:
            os.close(fd)
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
