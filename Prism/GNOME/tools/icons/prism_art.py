# SPDX-License-Identifier: LGPL-3.0-or-later
"""Scarlet Protocol 10.8 • Prism. Drawing primitives, material ramps and the Settings mechanism."""
from functools import lru_cache

WHITE = '#fffaff'
ICE = '#dee3ff'
PINK = '#ff95ae'
RED = '#ff003e'
WINE = '#670021'
INK = '#070611'
TAG = '<!--Scarlet Prism-->'


def shade(color):
    return color if color.startswith('#') or color == 'none' else 'url(#pr-' + color + ')'


def opacity(a):
    return '' if a == 1 else f' opacity="{a}"'


def path(d, color, a=1):
    return f'<path d="{d}" fill="{shade(color)}"{opacity(a)}/>'


def line(d, color, width, a=1):
    return f'<path d="{d}" fill="none" stroke="{shade(color)}" stroke-width="{width}"{opacity(a)}/>'


def dot(x, y, r, color, a=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{shade(color)}"{opacity(a)}/>'


def ring(r, color, width, x=32, y=32, a=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{shade(color)}" stroke-width="{width}"{opacity(a)}/>'


def move(t, art):
    return f'<g transform="{t}">{art}</g>'


def gradient(name, axis, stops):
    kind = 'radialGradient' if len(axis) == 3 else 'linearGradient'
    keys = ('cx', 'cy', 'r') if len(axis) == 3 else ('x1', 'y1', 'x2', 'y2')
    coords = ''.join(f' {k}="{v}"' for k, v in zip(keys, axis))
    paint = ''.join(f'<stop offset="{p}" stop-color="{c}"/>' for p,c in stops)
    return f'<{kind} id="pr-{name}" gradientUnits="userSpaceOnUse"{coords}>{paint}</{kind}>'


# Separate ramps for outer metal, dark-polished bevels, glass and grazing reflections.
RAMPS = {
    'alloy': ((12,2,54,58), [(0,WHITE),(.12,'#b9c1d7'),(.24,'#4d465f'),(.35,'#15141e'),
            (.46,'#a6a9bf'),(.51,WHITE),(.57,'#78798b'),(.71,'#221f32'),(.85,'#524054'),(1,'#ffe1eb')]),
    'carbon': ((9,5,30,60), [(0,'#8b859e'),(.11,'#373545'),(.31,'#0e0c19'),(.52,'#211d30'),
            (.6,INK),(.86,'#07050b'),(1,'#781032')]),
    'ruby': ((4,9,57,44), [(0,'#ffdde1'),(.09,'#ff2459'),(.26,'#c30030'),(.38,'#70001d'),
            (.58,'#ff0037'),(.77,'#ff2b61'),(.9,'#850022'),(1,'#ff0e45')]),
    'optic': ((1,0,63,0), [(0,'#fc0047'),(.1,'#ff205d'),(.22,WHITE),(.35,'#ff174e'),(.58,'#ff0037'),
            (.78,'#ff5e83'),(.85,WHITE),(.95,'#ff0047'),(1,WINE)]),
    'lens': ((26,37,21), [(0,'#ff6a90'),(.48,'#ff003d'),(.68,'#bc002e'),(.82,'#5b0017'),(1,'#1e0217')]),
    'key': ((0,0,0,10), [(0,WHITE),(.2,PINK),(.43,RED),(.45,'#fb0037'),(.82,'#ae0028'),(1,'#ff245e')]),
}


def paints(s):
    # Avoid shipping duplicate material definitions in thousands of alias files.
    return ''.join(gradient(k,*v) for k,v in RAMPS.items() if f'url(#pr-{k})' in s)


def glint(x, y, s=1):
    return move(f'translate({x} {y}) scale({s})',
        path('M-6 0Q-.55-.19 0-1.78Q.35-.15 6 0Q.4.12 0 1.93Q-.42.16-6 0Z',WHITE))


def slits(x, y, w, h, small=False):
    cut = 'M4 0H8L4 10H0ZM10 0H14L10 10H6ZM16 0H20L16 10H12Z'
    art = line(cut,INK,2) + path(cut,'key')
    if not small:
        art += path('M4 .2H8L6 5H2ZM10 .2H14L12 5H8ZM16 .2H20L18 5H14Z',WHITE,.16)
        art += line('M4.5 .7H7M10.5 .7H13M16.5 .7H19',WHITE,.7,.94)
    return move(f'translate({x} {y}) scale({w} {h})',art)


def settings(small):
    # Eight trapezoidal teeth, a milled red gasket and a black socket.
    art = dot(32,32,24.5,INK) + dot(32,32,23.6,'alloy')
    tooth = ('M26.4 12L27.3 4L29 2.5H35L36.7 4L37.6 12Z')
    piece = (line(tooth,INK,1.3)+path(tooth,'#c5bece')
        + path('M26.4 12L27.3 4L29.7 5.3L30 10Z',WHITE)
        + path('M37.6 12L36.7 4L34.3 5.3L34 10Z','#4b455b')
        + path('M27.3 4L29 2.5H35L36.7 4L34.3 5.3H29.7Z',ICE)
        + path('M29.7 5.3H34.3L34 10H30Z','#8f879b'))
    if not small:
        piece += (line('M27.1 11L28.2 4.4L29.5 3.1H34.6',WHITE,.58)
            + line('M30 7.4H34',INK,1.49)+line('M30.5 7.4H33.5',RED,.82))
    art += ''.join(move(f'rotate({45*i} 32 32)',piece) for i in range(8))
    art += (dot(32,32,22.9,'alloy') + dot(32,32,21.2,INK)
        + dot(32,32,19.7,'lens') + ring(18,'ruby',2.1)
        + path('M13 29A19.3 19.3 0 0 1 47 20L34 22L24 28Z',WHITE,.28)
        + path('M21 47L29 40L50.6 36A19.3 19.3 0 0 1 21 47Z',RED,.58)
        + ring(19.1,'optic',1.02) + dot(32,32,13.8,'alloy') + dot(32,32,12.5,INK)
        + path('M21 32L26.5 22.5H37.5L43 32L37.5 41.5H26.5Z','carbon')
        + slits(23,27,.9,1,small))
    if small:
        return art
    facet = (path('M26 14.1L32 12.9L28.2 18.4L25.4 19.6Z',PINK,.58)
        + path('M32 12.9L38 14L35.8 18.4L28.2 18.4Z',WINE,.41)
        + line('M26.3 14.1L28.2 18.4L32 12.9',WHITE,.28,.53)
        + line('M30.2 11.8H33.8',ICE,.66,.69))
    return (art + ''.join(move(f'rotate({45*i} 32 32)',facet) for i in range(8))
        + ring(14.9,WINE,.81) + ring(13.9,WHITE,.51)
        + line('M16.6 43A19 19 0 0 0 42 48.2M14.5 25A19 19 0 0 1 26 14',PINK,.8)
        + line('M21 32L26.5 22.5H37.5L43 32L37.5 41.5H26.5Z','alloy',.63)
        + glint(22.5,15.5,.83) + glint(40,49.6,.7))


def svg(art):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'width="64" height="64" viewBox="0 0 64 64" color="#fff8fa" '
            'stroke-linejoin="round" stroke-linecap="round">' + TAG +
            '<defs>' + paints(art) + '</defs>' + art + '</svg>\n')
