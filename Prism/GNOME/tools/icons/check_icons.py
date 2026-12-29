#!/usr/bin/python3
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Read-only checks for the public icon theme, native lookups and optional add-ons."""
import argparse
from collections import defaultdict, Counter
from configparser import ConfigParser
import csv
from io import BytesIO
from pathlib import Path
import os
import re
import sys
import xml.etree.ElementTree as ET

if not __debug__:
    raise SystemExit('Run without Python optimization. Checks use assertions.')
sys.dont_write_bytecode = True

TIERS = {16: 'small', 48: 'scalable'}
REQUIRED = set('''org.gnome.Settings org.gnome.Settings-accessibility-symbolic
    org.gnome.Settings-bluetooth-symbolic org.gnome.Nautilus org.gnome.TextEditor
    org.gnome.Terminal org.kde.systemsettings org.kde.dolphin org.kde.konsole
    systemsettings folder folder-documents folder-download application-pdf
    go-next-symbolic go-previous-symbolic pan-end-symbolic pan-start-symbolic
    audio-volume-muted-symbolic bluetooth-active-symbolic network-wireless-symbolic'''.split())
TAGS = {'{http://www.w3.org/2000/svg}' + tag for tag in
        'svg g defs stop path circle ellipse rect line polygon polyline linearGradient radialGradient clipPath'.split()}
ATTRS = set('''color width stroke stroke-linejoin y d id gradientUnits ry r y2 x2 fill
    opacity x1 stroke-linecap class stroke-miterlimit stop-opacity fill-rule height
    fill-opacity cy stroke-width offset viewBox stroke-dasharray x y1 rx stroke-opacity
    stop-color transform cx points gradientTransform spreadMethod clip-path clip-rule clipPathUnits
    preserveAspectRatio vector-effect stroke-dashoffset'''.split())


def records(theme):
    with (theme / 'SOURCES.tsv').open(encoding='utf8', newline='') as f:
        reader = csv.reader(f, delimiter='\t')
        assert next(reader) == ['context', 'name', 'method', 'source']
        for group, name, method, source in reader:
            assert re.fullmatch(r'[a-z]+', group) and re.fullmatch(r'[A-Za-z0-9_+.-]+', name)
            assert '..' not in name and not name.startswith('.')
            if method == 'contour':
                assert group != 'apps' and re.fullmatch(r'breeze:[\w+./-]+\.svg#[0-9a-f]{64}', source), source
            elif not re.fullmatch(r'draw:[A-Za-z0-9_+.-]+', source):
                raise SystemExit(f'Unrecognized source type for {group}/{name}. Check its generator separately.')
            yield group, name, method, source


def symbolic(name):
    return name.endswith(('-symbolic', '-symbolic-rtl'))


def paths(theme, overlay):
    expected = defaultdict(list)
    for group, name, _, _ in records(theme):
        expected[name].append(theme / group)
    assert REQUIRED <= expected.keys(), REQUIRED - expected.keys()
    if overlay:
        assert overlay.parent == theme.parent, 'The overlay and base must share a search directory.'
        config = ConfigParser()
        config.read(overlay / 'index.theme', encoding='utf8')
        assert config['Icon Theme']['Inherits'] == theme.name
        extra = {p.stem for p in (overlay / 'apps/scalable').glob('*.svg')}
        assert extra
        for name in extra:
            expected[name] = [overlay / 'apps']
    return expected


def validate_svg(file):
    data = file.read_bytes()
    assert not re.search(rb'<![^-]|<\?|/home/|file:|data:|@import|javascript:', data, re.I), file
    root = ET.fromstring(data)
    ids = []
    for el in root.iter():
        unknown = el.attrib.keys() - ATTRS
        if el.tag not in TAGS or unknown or (el.text or '').strip():
            raise SystemExit(f'Unsupported SVG feature in {file.name} at {el.tag}, attributes {sorted(unknown)}')
        if el.get('id'):
            ids.append(el.get('id'))
    refs = re.findall(rb'url\(#([^)]+)\)', data)
    assert len(ids) == len(set(ids)) and data.lower().count(b'url(') == len(refs), file
    assert {s.decode() for s in refs} <= set(ids), file
    return data


def inspect(theme):
    import cairo
    import gi
    gi.require_version('Rsvg', '2.0')
    from gi.repository import Rsvg
    from PIL import Image
    import prism_art

    index = ConfigParser()
    index.read(theme / 'index.theme', encoding='utf8')
    folders = set(index['Icon Theme']['Directories'].split(','))
    assert folders == set(index.sections()) - {'Icon Theme'}
    expected = set()
    sources = set()
    count = Counter()
    for group, name, method, source in records(theme):
        if source.startswith('breeze:'):
            sources.add(source)
        count['records'] += 1
        for n, tier in TIERS.items():
            small = tier == 'small'
            assert group + '/' + tier in folders
            file = theme / group / tier / (name + '.svg')
            assert file not in expected, file
            expected.add(file)
            data = validate_svg(file)
            if method == 'prism-object' and source == 'draw:settings':
                assert data == prism_art.svg(prism_art.settings(small)).encode(), file
            if method == 'prism-launcher':
                import cloud
                subject = source.removeprefix('draw:')
                if subject in cloud.ALIASES:
                    assert data == cloud.render(subject, small).encode(), file
            surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n)
            viewport = Rsvg.Rectangle()
            viewport.x = viewport.y = 0
            viewport.width = viewport.height = n
            Rsvg.Handle.new_from_data(data).render_document(cairo.Context(surface), viewport)
            surface.flush()
            channel = 3 if sys.byteorder == 'little' else 0
            assert max(bytes(surface.get_data())[channel::4]) > 32, file
            count['svg'] += 1
            if symbolic(name):
                mask = file.with_suffix('.symbolic.png')
                expected.add(mask)
                with Image.open(mask) as im:
                    side = 48 if small else 96
                    assert im.format == 'PNG' and im.mode == 'RGBA' and im.size == (side, side), mask
                    assert im.getchannel('A').getbbox(), mask
                    if method == 'prism-symbol':
                        channels = dict(zip(('success', 'warning', 'error'), im.getextrema()))
                        for key, bounds in channels.items():
                            assert bool(bounds[1]) == (f'class="{key}"'.encode() in data), mask
                count['masks'] += 1
    for p in theme.rglob('*'):
        assert not p.is_symlink(), p
        if p.is_file() and p.suffix in ('.svg', '.png'):
            expected.remove(p)
    assert not expected, sorted(expected)[:5]
    assert {p.relative_to(theme).as_posix() for p in theme.glob('*/*') if p.is_dir()
            and p.parent.name != 'LICENSES'} == folders
    count['breeze_sources'] = len(sources)
    print(dict(count))


def gtk(expected, theme, version, render, samples):
    import gi
    gi.require_version('Gtk', version)
    gi.require_version('Gdk', version)
    from gi.repository import Gtk, Gdk
    import cairo
    from PIL import Image
    if render and Gdk.Display.get_default() is None:
        raise SystemExit('GTK rendering needs a display. Use xvfb-run or omit --render.')
    t = Gtk.IconTheme.new()
    t.set_search_path([str(theme.parent)])
    if version == '3.0':
        t.set_custom_theme(theme.name)
    else:
        t.set_theme_name(theme.name)
    colors = []
    for hex_value in ('#ffffff', '#ff0000', '#ffff00', '#00ff00'):
        value = Gdk.RGBA()
        assert value.parse(hex_value)
        colors.append(value)

    def draw(icon, name, n):
        if version == '3.0':
            if symbolic(name):
                buffer, valid = icon.load_symbolic(*[colors[i] for i in (0, 3, 2, 1)])
                assert valid, name
            else:
                buffer = icon.load_icon()
            image = Image.frombytes('RGBA', (buffer.get_width(), buffer.get_height()),
                                    buffer.get_pixels(), 'raw', 'RGBA', buffer.get_rowstride())
        else:
            snapshot = Gtk.Snapshot.new()
            if symbolic(name):
                icon.snapshot_symbolic(snapshot, n, n, colors)
            else:
                icon.snapshot(snapshot, n, n)
            surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n)
            snapshot.to_node().draw(cairo.Context(surface))
            out = BytesIO()
            surface.write_to_png(out)
            image = Image.open(out).convert('RGBA')
        assert image.size == (n, n) and image.getbbox(), (name, n)
        targets = {'audio-volume-muted-symbolic': (255, 0, 0),
                   'audio-volume-high-warning-symbolic': (255, 255, 0),
                   'bluetooth-active-symbolic': (0, 255, 0)}
        if name in targets:
            pixels = image.get_flattened_data() if hasattr(image, 'get_flattened_data') else image.getdata()
            assert any(a > 75 and all(abs(v - c) < 24 for v, c in zip((r, g, b), targets[name]))
                       for r, g, b, a in pixels), (name, n)

    total = rendered = directional = 0
    for name, dirs in expected.items():
        for n, tier in TIERS.items():
            if version == '3.0':
                icon = t.lookup_icon(name, n, Gtk.IconLookupFlags.FORCE_SIZE)
                found = icon and icon.get_filename()
            else:
                icon = t.lookup_icon(name, None, n, 1, Gtk.TextDirection.NONE, Gtk.IconLookupFlags(0))
                found = icon and icon.get_file() and icon.get_file().get_path()
            suffix = '.symbolic.png' if symbolic(name) else '.svg'
            assert found and Path(found) in {d / tier / (name + suffix) for d in dirs}, (name, n, found)
            total += 1
            if version == '4.0':
                for direction, variant in ((Gtk.TextDirection.LTR, '-ltr'), (Gtk.TextDirection.RTL, '-rtl')):
                    alias = name + variant
                    if alias not in expected:
                        continue
                    selected = t.lookup_icon(name, None, n, 1, direction, Gtk.IconLookupFlags(0))
                    paths = {d / tier / (alias + suffix) for d in expected[alias]}
                    assert Path(selected.get_file().get_path()) in paths, (alias, n)
                    directional += 1
            if render and name in samples:
                draw(icon, name, n)
                rendered += 1
    print(f'GTK {version}, {total} exact paths, {directional} directional variants, {rendered} sample renders')


def qt(expected, theme):
    os.environ['QT_QPA_PLATFORM'] = 'offscreen'
    os.environ['QT_QPA_PLATFORMTHEME'] = 'basic'
    from PyQt6.QtGui import QGuiApplication, QIcon
    app = QGuiApplication([])
    QIcon.setThemeSearchPaths([str(theme.parent)])
    QIcon.setThemeName(theme.name)
    total = 0
    for name, dirs in expected.items():
        icon = QIcon.fromTheme(name)
        assert not icon.isNull(), name
        for size, tier in TIERS.items():
            image = icon.pixmap(size, size).toImage()
            assert not image.isNull() and image.width() == image.height() == size, (name, size)
            assert any(image == QIcon(str(d / tier / (name + '.svg'))).pixmap(size, size).toImage()
                       for d in dirs), (name, size)
            total += 1
    print(f'Qt 6, {total} theme renders equal direct SVG renders')
    app.quit()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('theme', type=Path)
    parser.add_argument('--overlay', type=Path)
    native = parser.add_mutually_exclusive_group()
    native.add_argument('--gtk', choices=('3.0', '4.0'))
    native.add_argument('--qt', action='store_true')
    parser.add_argument('--render', action='store_true', help='Also draw sample icons under GTK on a display')
    args = parser.parse_args()
    if args.render and not args.gtk:
        parser.error('--render requires --gtk')
    if args.overlay and not (args.gtk or args.qt):
        parser.error('--overlay requires --gtk or --qt')
    base = args.theme.absolute()
    overlay = args.overlay.absolute() if args.overlay else None
    listing = paths(base, overlay)
    print(f'{len(listing)} names')
    if args.gtk:
        samples = REQUIRED | {'audio-volume-high-warning-symbolic'}
        samples.update(n for c, n, method, _ in records(base) if method == 'prism-launcher')
        gtk(listing, overlay or base, args.gtk, args.render, samples)
    elif args.qt:
        qt(listing, overlay or base)
    else:
        inspect(base)
