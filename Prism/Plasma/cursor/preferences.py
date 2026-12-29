# SPDX-License-Identifier: GPL-3.0-or-later
"""Local settings. Read a small subset of the existing KWin effect preferences."""
from configparser import ConfigParser, Error
from dataclasses import dataclass, fields
from pathlib import Path
from io import StringIO
import os
import re

from PyQt6.QtCore import QSaveFile, QIODevice

BASE = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')
FILE = BASE/'scarlet10'/'cursor.ini'
SECTION = 'Light'


@dataclass(frozen=True)
class Options:
    Enabled: bool = True
    Intensity: int = 100
    TrailEnabled: bool = True
    TrailLife: int = 402
    TrailLength: int = 216
    TrailWidth: int = 25
    TrailColor: str = '#ff0051'
    TrailGlow: int = 100
    TrailOpacity: int = 100
    Spacing: int = 6
    DragOnly: bool = False
    DragFeedback: bool = True
    ClickEnabled: bool = True
    ClickSize: int = 33
    ClickLife: int = 760
    ClickOpacity: int = 100
    ClickGlow: int = 100
    Color0: str = '#ff0051'
    Color1: str = '#e41951'
    Color2: str = '#ff6384'
    Stroke: int = 46
    ReduceMotion: bool = False


LIMITS = {'Intensity': (0, 150), 'TrailLife': (100, 750), 'TrailLength': (60, 288),
          'TrailWidth': (10, 60), 'TrailGlow': (0, 150), 'TrailOpacity': (0, 100),
          'Spacing': (2, 12), 'ClickSize': (14, 65), 'ClickLife': (200, 1300),
          'ClickOpacity': (0, 100), 'ClickGlow': (0, 150), 'Stroke': (15, 75)}
INHERITED = ('TrailLife', 'TrailWidth', 'TrailGlow', 'TrailColor', 'TrailOpacity',
             'Spacing', 'DragOnly', 'ClickLife', 'ClickSize', 'ClickGlow',
             'ClickOpacity', 'Color0', 'Color1', 'Color2', 'Stroke')


def ini(path):
    parser = ConfigParser(interpolation=None, strict=False, allow_no_value=True,
                          delimiters=('=',), empty_lines_in_values=False)
    parser.optionxform = str
    try:
        parser.read(path, encoding='utf-8')
    except (Error, OSError, UnicodeError):
        parser.clear()
    return parser


def read(defaults=False):
    kwin = ini(BASE/'kwinrc')
    overrides = {} if defaults else ini(FILE)
    values = {}
    for f in fields(Options):
        key, fallback = f.name, f.default
        raw = None
        if key in INHERITED:
            raw = kwin.get('Effect-scarletpointer', key, fallback=None)
        if SECTION in overrides:
            raw = overrides[SECTION].get(key, raw)
        if not raw:
            continue
        try:
            if type(fallback) is bool:
                values[key] = ConfigParser.BOOLEAN_STATES[raw.lower()]
            elif type(fallback) is int:
                lo, hi = LIMITS[key]
                values[key] = max(lo, min(hi, int(raw)))
            elif re.fullmatch('#[0-9a-fA-F]{6}', raw):
                values[key] = raw.lower()
        except (ValueError, KeyError):
            pass
    return Options(**values)


def system_still():
    try:
        return float(ini(BASE/'kdeglobals').get('KDE','AnimationDurationFactor',fallback='1')) <= 0
    except (TypeError, ValueError):
        return False


def write(options):
    # Persist only explicit changes. Untouched KWin colors continue to follow KWin.
    inherited = read(defaults=True)
    parser = ini(FILE)
    if SECTION not in parser:
        parser.add_section(SECTION)
    for f in fields(options):
        k = f.name
        v = getattr(options, k)
        if v == getattr(inherited, k):
            parser.remove_option(SECTION, k)
        else:
            parser[SECTION][k] = str(v).lower()
    text = StringIO()
    parser.write(text)
    payload = text.getvalue().encode('utf-8')
    FILE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    out = QSaveFile(str(FILE))
    out.setDirectWriteFallback(False)
    if not out.open(QIODevice.OpenModeFlag.WriteOnly):
        raise OSError(out.errorString())
    if out.write(payload) != len(payload) or not out.commit():
        raise OSError(out.errorString())
