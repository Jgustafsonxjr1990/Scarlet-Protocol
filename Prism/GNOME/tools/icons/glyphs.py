# SPDX-License-Identifier: LGPL-3.0-or-later
"""Scarlet Protocol • Prism. Original cut-glass objects, drawn on a 64-unit grid.

render(key, small=False) returns a standalone SVG. classify(name) accepts an
icon name or a standard application ID and returns a key or None. Small artwork
keeps the silhouette but opens the counters and drops fine optical details.
"""
import math
import re

_INK = '#080611'
_ICE = '#fff6fa'
_SHELL = '#c2bdd4'
_PINK = '#ffacbe'
_RED = '#ff0039'
_WHITE = '#fffaff'

# Surface ramps run through the object itself. Wire and edge ramps have a fixed
# axis so horizontal or vertical engravings always have a visible stroke.
_TONES = {
    'ruby': 'ffbdcc ff3359 d20034 580821 bc002c ff0039 ff7791',
    'steel': 'fffaff cecbdc 837e99 423f54 79768f e7e1f1 fffaff',
    'carbon': '90869e 453d55 211c32 080611 181123 2b2036 665267',
    'ink': '67324b 340c20 170616 060412 0b0714 190817 590922',
    'crystal': 'ffffff f3f2ff c1bfda 8c89aa adaaca ededff ffffff',
    'azure': 'cdffff 42cbff 0874e3 072357 004eb5 36acff a8eeff',
    'teal': 'e1ffff 61f6ed 0eb8b1 063a48 007975 0cdfcb a5fff1',
    'amber': 'fff8d7 ffc360 f0731a 7e2611 d94a06 ffad34 fff6af',
    'lilac': 'ffe6ff d188fc 9d46ed 331354 651db7 a35dff e8d4ff',
    'emerald': 'e9ffee 78f999 1fbf70 034032 008856 34dc79 b8ffca',
}
_RAILS = {
    'edge': 'ffebef a29bb9 2a2938 fbf4ff 484255 231b2b ffd3e1',
    'laser': 'a8002a ff0039 fff2f6 ff3f70 ff0039 ffacbe ff0039',
    'light': 'ffd9e2 fffaff fffaff ffabbe ffdfe4 fffaff ffc0d3',
}
_REFLECTION = ((0,'ffffff',.78),(.18,'fffaff',.28),(.36,'ffefff',.04),
               (.37,'ffefff',.25),(.43,'ffefff',.05),(.44,'ffefff',0),
               (.79,'ffbacc',0),(.8,'ffc1d2',.23),(1,'fff5ff',.04))


def _gradient(name):
    if name in _RAILS:
        axis = 'gradientUnits="userSpaceOnUse" x1="4" y1="2" x2="58" y2="63"'
        colors = _RAILS[name]
    elif name == 'shine':
        axis = 'x1="0" y1="0" x2=".95" y2=".47"'
        colors = None
    else:
        axis = 'x1=".35" y1="0" x2=".6" y2="1"'
        colors = _TONES[name]
    stops = (_REFLECTION if colors is None else
             zip((0,.12,.29,.53,.72,.88,1), colors.split(), (1,)*7))
    data = ''.join(f'<stop offset="{n}" stop-color="#{c}"' +
                   (f' stop-opacity="{a}"' if a != 1 else '') + '/>'
                   for n,c,a in stops)
    return f'<linearGradient id="prg-{name}" {axis}>{data}</linearGradient>'


def _round(x,y,r):
    return f'M{x-r} {y}a{r} {r} 0 1 1 {2*r} 0a{r} {r} 0 1 1 {-2*r} 0Z'


def _box(x,y,w,h,c=2):
    return f'M{x+c} {y}h{w-c*2}l{c} {c}v{h-c*2}l{-c} {c}h{2*c-w}l{-c} {-c}v{2*c-h}Z'


def _xy(x,y,r,angle):
    angle = math.radians(angle)
    return f'{x+r*math.cos(angle):.2f} {y+r*math.sin(angle):.2f}'


def _star(x,y,r,teeth=8,depth=5):
    step = 360 / teeth
    points = (_xy(x,y,r-d,i*step+k*step-90) for i in range(teeth)
              for k,d in ((-.5,depth),(-.27,depth),(-.17,0),(.17,0),(.27,depth)))
    return 'M'+'L'.join(points)+'Z'


class _Bench:
    def __init__(self,small):
        self.small = bool(small)
        self.inks = {}
        self.parts = []

    def _color(self,name):
        if name == 'none' or name.startswith('#'):
            return name
        self.inks[name] = None
        return f'url(#prg-{name})'

    def _path(self,d,tone,width,alpha):
        paint = self._color(tone)
        ink = f'fill="none" stroke="{paint}" stroke-width="{width:g}"' if width else f'fill="{paint}"'
        if alpha != 1:
            ink += f' opacity="{alpha:g}"'
        self.parts.append(f'<path d="{d}" {ink}/>')

    def p(self,d,tone,alpha=1):
        self._path(d,tone,0,alpha)

    def s(self,d,tone,width=1,alpha=1):
        self._path(d,tone,width,alpha)

    def b(self,d,tone='ruby',size=1):
        """Bevel the actual outline, including transparent apertures."""
        if self.small:
            self.s(d,_INK,3.4*size)
            self.p(d,tone)
            self.s(d,'edge' if tone != 'ruby' else '#ff6785',1.42*size)
            return
        self.parts.append('<g transform="translate(0 1.15)">')
        self.s(d,_INK,3.1*size,.9)
        self.parts.append('</g>')
        self.s(d,_INK,3.55*size)
        self.s(d,'edge',2.36*size)
        self.s(d,_INK,1.1*size)
        self.p(d,tone)
        self.p(d,'shine',.76)
        self.s(d,'laser' if tone == 'ruby' else 'light',.56*size,.83)

    def w(self,d,width=2.8,tone='light'):
        """Luminous wire with a recessed black kerf and a bright core."""
        width += .66 if self.small else 0
        if not self.small:
            self.s(d,_RED if tone in ('laser','light') else tone,width+4,.24)
        self.s(d,_INK,width+1.94)
        self.s(d,tone,width)
        if not self.small:
            self.s(d,_WHITE,width*.27,.68)

    def f(self,d,tone=_WHITE,width=.75,alpha=.79):
        if not self.small:
            self.s(d,tone,width,alpha)

    def slits(self,x,y,w=14,rot=0):
        """Inset optical channels. The origin is the centre of the cut."""
        scale = w/14
        self.parts.append(f'<g transform="translate({x} {y}) rotate({rot}) scale({scale:g})">')
        cut='M-6.5 2.35l3.1-4.7M-1.55 2.35l3.1-4.7M3.4 2.35l3.1-4.7'
        self.s(cut,_INK,4.2 if self.small else 3.85)
        self.s(cut,'#ff496c' if self.small else _RED,2.22)
        self.f(cut,'#ffbcc9',.88,.97)
        self.parts.append('</g>')

    def gem(self,x,y,r=3,tone='ruby'):
        d=_round(x,y,r)
        self.s(d,_INK,2.2)
        self.p(d,tone)
        self.s(d,'light',.75,.86)
        if not self.small:
            self.p(_round(x-.3*r,y-.4*r,.21*r),_WHITE,.95)

    def flare(self,x,y,size=1):
        if self.small:
            return
        self.parts.append(f'<g transform="translate({x} {y}) scale({size})">')
        self.p('M-6 0Q-.45-.22 0-2.3Q.44-.22 6 0Q.44.18 0 2.3Q-.35.18-6 0Z',_WHITE)
        self.parts.append('</g>')

    def svg(self):
        defs = ''.join(_gradient(k) for k in self.inks)
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" '
                'viewBox="0 0 64 64" fill-rule="evenodd" stroke-linecap="round" '
                'stroke-linejoin="round"><!--Scarlet Prism--><defs>'+defs+
                '</defs>'+''.join(self.parts)+'</svg>\n')


_SUBJECTS = {}


def _subjects(names):
    def bind(func):
        for key in names.split():
            if key in _SUBJECTS:
                raise ValueError(key)
            _SUBJECTS[key] = func
        return func
    return bind


def render(key,small=False):
    """Draw an original object. Unknown keys raise KeyError."""
    scene = _Bench(small)
    _SUBJECTS[key](scene,key)
    return scene.svg()


@_subjects('settings dials mixer')
def _adjust(g,k):
    if k == 'settings':
        g.b(_star(32,31,28.4,9,6.3)+_round(32,31,10.5),'steel')
        g.b(_round(32,31,20)+_round(32,31,12.1))
        g.b('M26 21H38L44 31L38 41H26L20 31Z','carbon',.7)
        g.slits(32,31,15)
        g.f('M14 28A18 18 0 0 1 33 13M50 34A18 18 0 0 1 31 49')
        g.flare(22,16)
        return
    if k == 'dials':
        g.parts.append('<g transform="rotate(90 32 32)">')
    for x,y,t in ((13,21,'ruby'),(32,40,'steel'),(51,26,'ruby')):
        g.b(_box(x-3.4,6,6.8,51),'carbon',.8)
        g.s(f'M{x} {y+5}V54',_RED,2.8)
        g.f(f'M{x-.5} {y+7}V54',_PINK)
        g.b(_box(x-8,y-7,16,14,3),t,.87)
        if x == 32:
            g.slits(x,y,11)
        else:
            g.w(f'M{x-4} {y}H{x+4}',1.9)
        g.flare(x-3,y-7,.6)
    if k == 'dials':
        g.parts.append('</g>')


@_subjects('console root-shell terminal-tabs terminal-split retro-shell wave-shell double-shell shell-script shell-python')
def _console(g,k):
    c={'console':'ruby','terminal-tabs':'lilac','terminal-split':'teal',
       'wave-shell':'azure','shell-python':'amber','double-shell':'lilac',
       'root-shell':'amber','shell-script':'azure','retro-shell':'steel'}[k]
    if k == 'retro-shell':
        g.b('M12 7Q32 3 52 7Q60 8 60 17V43Q60 50 51 51H13Q4 50 4 43V17Q4 8 12 7Z',c)
        g.b('M14 12Q32 9 50 12Q55 13 55 18V39Q54 43 49 44Q32 46 15 44Q9 44 9 39V18Q9 13 14 12Z','carbon',.8)
        g.b('M18 51H46L52 58H12Z')
        g.f(''.join(f'M13 {y}H51' for y in range(15,43,3)),_SHELL,.5,.42)
        g.slits(32,54,11)
        g.w('M18 20L28 28L18 36M33 36H44',3.7,'#80ffd1')
        return
    if k == 'terminal-tabs':
        g.b('M11 12L15 6H44L49 11H54V20H11Z',c)
        g.f('M18 8H31L34 11')
    g.b('M4 16L10 10H54L60 16V48L54 54H10L4 48Z')
    g.b('M8 20L11 17H53L56 20V45L52 49H12L8 45Z','ink',.75)
    g.p('M10 21L13 18H49L33 23L10 38Z',_WHITE,.085)
    g.f('M11 47H50L54 44M9 22V20L12 18H42',_PINK)
    g.f('M12 13H22M24 13H26M48 13H52',_ICE,1.3)
    g.slits(36,13.5,12)
    g.flare(14,10,.82)
    if k=='root-shell':
        g.w('M23 24L19 42M34 24L30 42M14 29H39M13 37H38',3,'#ffe3a0')
        g.w('M41 42H49',3.7,'laser')
    elif k=='wave-shell':
        g.w('M13 24L23 32L13 40',4)
        g.w('M26 36H31L34 28L38 42L42 23L46 36H51',2.9,'#55dfff')
    elif k=='terminal-split':
        g.w('M32 21V45',2,'laser')
        g.w('M13 26L19 32L13 38M22 38H26M38 27H50M38 34H46M38 41H42',2.7,'#81ffec')
    elif k in ('double-shell','shell-python'):
        g.w('M14 24L23 32L14 40M26 24L35 32L26 40',3.8)
        g.b(_box(39,35,11,7,1),c,.66)
    elif k == 'shell-script':
        g.w('M17 24L28 32L17 40M38 23L32 41M42 41H50',3.4,'#95efff')
    else:
        g.w('M16 24L27 32L16 40',4.5)
        g.b(_box(32,36,16,6,1),c,.73)
        if k == 'terminal-tabs':
            g.f('M34 25H47M34 29H42',_SHELL,1.3)
        else:
            g.f('M43 25H50M46 28H50',_PINK,1)


@_subjects('brace editor nib code-editor')
def _code(g,k):
    if k in ('brace','code-editor'):
        g.b('M17 10L24 17L11 31L24 45L17 52L3 36V26Z','steel')
        g.b('M47 10L40 17L53 31L40 45L47 52L61 36V26Z','steel')
        g.b('M35 5H45L29 57H19Z','ruby' if k=='brace' else 'teal')
        g.f('M6 27L17 14L20 17M44 45L56 31L47 20')
        g.slits(32,31,10,-73)
        g.flare(37,6,.8)
        return
    if k=='nib':
        g.b('M4 58L11 27L38 13L51 26L37 52Z','crystal')
        g.b('M34 16L46 4L55 5L60 10V19L48 31Z')
        g.w('M6 56L24 38',2.5,'laser')
        g.gem(25,37,5,'ink')
        g.slits(48,16,13,45)
        g.f('M10 44L13 30L31 20M19 52L35 49L45 31',_WHITE,1.1)
        g.flare(44,6)
        return
    g.b('M8 9L13 4H39L49 14V52L43 58H13L8 53Z','steel')
    g.b('M13 10H36L44 18V51H13Z','ink',.6)
    g.w('M19 20H32M19 27H27M19 34H23',2.7)
    g.b('M20 50L24 39L49 14L55 14L60 19V24L34 49L22 52Z')
    g.b('M20 52L24 39L34 49Z','crystal',.57)
    g.f('M27 39L48 18M27 41L48 20')
    g.slits(49,25,12,45)
    g.flare(15,4)


@_subjects('volume archive package store')
def _archive(g,k):
    if k=='store':
        g.b('M18 23V17A14 14 0 1 1 46 17V23H39V17A7 7 0 1 0 25 17V23Z','steel')
        g.b('M10 19H54L59 52L53 58H11L5 52Z')
        g.w('M32 27V46M22 36H42',5.3)
        g.f('M12 23L8 50L13 55H20M52 24L56 51L52 55H44')
        g.slits(32,53,12)
        g.flare(19,19)
        return
    if k=='package':
        g.b('M5 17L32 4L59 17V45L32 59L5 45Z','steel')
        g.b('M5 17L32 30V59L5 45Z','ruby',.72)
        g.b('M32 30L59 17V45L32 59Z','carbon',.72)
        g.b('M17 11L26 7L52 20V33L43 38V24Z','ruby',.5)
        g.slits(18,38,15,25)
        g.f('M7 20L30 31V55M35 55L56 44V35')
        g.flare(32,5)
        return
    if k == 'volume':
        g.b('M11 6H50L56 12V51L49 58H10L5 53V12Z','steel')
        g.b('M10 12H50V46H10Z','ink',.66)
        g.b(_round(30,29,15)+_round(30,29,5))
        g.gem(30,29,3.4,'crystal')
        g.b('M29 38L46 27L50 31L48 43L43 44L42 37Z','steel',.66)
        g.f('M18 28Q20 17 31 17M25 42L30 43')
        g.slits(30,52,16)
        g.flare(18,19)
        return
    g.b('M7 22H57L54 53L49 58H15L10 53Z','ruby')
    g.b(_box(4,8,56,15,4),'steel')
    g.b(_box(22,27,20,12,2),'carbon',.8)
    g.w('M27 33H37',2.6)
    g.f('M13 26L15 51L19 54H25M51 26L49 51L45 54H39')
    g.f('M8 12H23M41 12H56',_ICE,1.25)
    g.slits(32,15,15)
    g.flare(13,8)


@_subjects('orbit northstar incognito surf map globe')
def _web(g,k):
    if k == 'map':
        g.b('M4 18L21 11L39 18L56 12L60 52L43 59L23 51L4 57Z','steel')
        g.b('M21 11L39 18L43 59L23 51Z','carbon',.64)
        g.f('M8 24L21 19L40 26L53 20M8 32L21 27L41 35L54 29M8 42L22 36L42 43L55 38',_ICE,.8,.62)
        g.w('M9 45L20 41L26 44L32 41M44 46L51 43L54 34',2.2,'#91e7ff')
        g.b('M18 19C18-1 48-1 48 19Q48 28 33 43Q18 28 18 19Z')
        g.gem(33,18,7,'ink')
        g.slits(33,30,9)
        g.flare(25,7)
        return
    if k=='surf':
        g.b('M4 44C21 42 18 5 43 8C53 9 59 15 60 26Q49 17 42 27Q37 37 27 45L14 50Z')
        g.b('M4 44C21 50 28 23 46 25Q53 25 60 31Q49 30 43 42Q32 66 4 52Z','azure',.78)
        g.b('M13 54Q23 56 36 46Q44 40 58 46Q49 45 43 51Q30 62 13 54Z','steel',.55)
        g.f('M19 36Q30 9 43 11M19 45Q29 42 35 34Q40 28 48 28')
        g.slits(38,18,13,-24)
        g.flare(33,13)
        return
    if k=='incognito':
        g.b('M5 29L13 19L18 8L31 4L46 10L51 21L60 30L54 49L33 59L12 51Z','carbon')
        g.b('M5 29L18 21L32 25L47 21L60 30L53 47L38 45L32 38L26 45L11 47Z')
        g.b('M11 30L27 33L24 39L15 39ZM53 30L37 33L40 39L49 39Z','ink',.6)
        g.f('M9 28L18 23L29 26M36 25L47 23L56 28')
        g.slits(32,15,15)
        g.flare(18,22)
        return
    if k=='northstar':
        g.b(_round(32,31,27)+_round(32,31,21),'steel')
        g.b(_round(32,31,20),'ink',.7)
        for i in range(0,360,15):
            g.f('M'+_xy(32,31,18,i)+'L'+_xy(32,31,14 if i%90==0 else 16,i),_SHELL,.92)
        g.b('M13 50L26 25L51 12L38 38Z')
        g.b('M13 50L26 25L38 38Z','steel',.57)
        g.p('M13 50L32 31L26 25Z',_WHITE,.46)
        g.p('M51 12L32 31L38 38Z',_INK,.36)
        g.gem(32,31,3.6)
        g.slits(32,55,12)
        g.flare(16,11)
        return
    g.b(_round(32,31,23 if k=='orbit' else 26),'ruby' if k=='orbit' else 'azure')
    g.w('M32 9C15 17 15 44 32 53C49 44 49 17 32 9Z',1.93)
    g.w('M11 24Q32 19 53 24M11 38Q32 43 53 38',1.94)
    g.f('M32 10V53M12 31H52',_WHITE,.97)
    if k=='orbit':
        g.b('M10 30C-6 51 22 43 36 36C56 26 61 15 51 15C67 10 65 29 38 43C14 56-10 52 10 30Z','steel',.6)
        g.gem(53,29,5,'teal')
        g.slits(34,50,11,-18)
    else:
        g.slits(32,31,15)
    g.f('M13 18Q21 6 35 8M43 51Q52 47 54 38',_WHITE,.82)
    g.flare(19,13)


@_subjects('relay chat luminary nova twin')
def _assist(g,k):
    if k == 'luminary':
        g.b('M21 43Q20 39 15 34C2 16 16 4 32 4C50 4 61 19 49 34Q44 39 43 43Z','lilac')
        g.b('M21 42H43V50L37 58H27L21 50Z','steel')
        g.f('M24 46H41M26 50H39',_INK,1.3)
        g.w('M28 40L23 24L32 29L41 24L36 40',2.6,'#ffe7a5')
        g.b('M32 10L35 16L41 18L35 21L32 26L29 21L23 18L29 16Z','ruby',.5)
        g.slits(32,47,14)
        g.flare(20,8)
        return
    if k=='twin':
        g.b('M26 4L35 21L51 30L35 38L26 56L17 38L3 30L17 21Z','ruby')
        g.b('M46 24L51 36L61 42L51 48L46 58L40 48L30 42L40 36Z','lilac',.84)
        g.p('M4 30H25L26 5L17 21ZM27 54L26 30H48L35 38ZM31 42H46V25L40 36Z',_WHITE,.32)
        g.f('M26 7V27L45 30M46 29V41L57 42',_WHITE,.8)
        g.slits(24,30,15)
        g.flare(27,11)
        return
    if k=='nova':
        g.b('M7 18Q10 5 31 5Q57 5 59 25Q61 44 45 47L47 58L28 49Q7 48 5 33Z','ruby')
        for a in range(-90,270,45):
            g.w('M'+_xy(32,27,6.5,a)+'L'+_xy(32,27,15,a),2.6,'#ffde91')
        g.gem(32,27,5,'amber')
        g.slits(15,27,10,-90)
        g.flare(19,8)
        return
    if k=='relay':
        g.b('M20 19H54L60 25V44L54 50H51L53 59L39 50H23L17 44Z','steel')
        g.b('M5 13L13 5H39L46 12V32L40 39H27L10 50L13 39L5 33Z')
        for x in [15,25,35]:
            g.gem(x,22,3,'crystal')
        g.slits(42,44,13)
        g.flare(19,5)
        return
    g.b('M4 17L17 5H47L60 17V37L48 49H31L14 59L16 48L4 37Z')
    g.b('M10 19L19 11H45L54 19V34L45 43H20L10 34Z','carbon',.61)
    g.w('M16 28H21L26 18L32 36L38 17L43 28H48',3.2,'#89fff1')
    g.slits(35,46,11)
    g.f('M13 20L21 13H42M12 33L21 41H28',_ICE,.76)
    g.flare(18,6)


@_subjects('camera screenshot film cinema recorder')
def _capture(g,k):
    if k in ('camera','screenshot'):
        if k=='screenshot':
            g.w('M5 19V7H18M46 7H59V19M5 44V56H18M46 56H59V44',3,'laser')
            g.parts.append('<g transform="translate(7 6) scale(.78)">')
        g.b('M5 22L10 17H19L24 9H40L45 17H54L59 22V47L53 53H11L5 47Z','steel')
        g.b('M6 27H58V46L52 51H12L6 46Z','carbon',.42)
        g.b(_round(32,34,17))
        g.b(_round(32,34,12),'ink',.66)
        g.gem(32,34,7.6,'azure' if k=='screenshot' else 'lilac')
        g.f('M23 35A9 9 0 0 1 33 25M29 43Q37 45 41 37',_PINK,1.3)
        g.p(_round(29,30,2.35),_WHITE,.88)
        g.slits(32,13,11)
        g.gem(51,22,2)
        g.flare(21,22)
        if k=='screenshot':
            g.parts.append('</g>')
        return
    if k=='recorder':
        g.b('M40 24L56 14H60V48H55L40 39Z','steel')
        g.b(_box(4,13,42,37,6),'carbon')
        g.b(_round(25,31,13))
        g.s(_round(25,31,8),'laser',2)
        g.slits(25,31,12)
        g.f('M7 23V20L11 16H28M43 38V42L38 47H23')
        g.flare(17,20)
        return
    if k=='film':
        g.b('M8 16L53 5L57 15L11 27Z','steel')
        g.b('M7 23H57V51L51 57H13L7 51Z')
        g.b('M11 29H53V49L49 53H15L11 49Z','ink',.56)
        for n in (12,25,38):
            y=16-(n-12)*.24
            g.p(f'M{n} {y}l6-1.5 7 7-6 1.5Z',_INK,.92)
        g.b('M26 32L42 41L26 50Z','crystal',.7)
        g.slits(15,25,11)
        g.flare(43,8)
        return
    g.b('M11 12L19 5L55 24Q66 31 55 38L19 58L11 51Z')
    g.b('M20 17L46 31L20 46Z','steel',.8)
    g.p('M21 19L42 31H21Z',_WHITE,.4)
    g.f('M13 16V49L19 55L45 41')
    g.slits(15,31,13,-90)
    g.flare(20,7)


@_subjects('player radio music headphones')
def _music(g,k):
    if k=='headphones':
        g.b('M4 36C3-6 61-6 60 36L53 39C53 3 11 3 11 39Z','steel')
        for x in (5,42):
            g.b(_box(x,29,17,27,5))
            g.b(_box(x+4,34,9,18,3),'ink',.6)
            g.f(f'M{x+3} 33V47')
        g.slits(32,8,13)
        g.flare(18,11)
        return
    if k=='music':
        g.b('M17 15L51 6L56 9V45L51 51L41 54L35 52L33 47L35 41L43 37H48V23L25 29V49L20 56L11 58L5 55L4 48L9 42L17 40Z')
        g.b('M22 18L51 11V17L22 25Z','steel',.55)
        g.f('M6 49Q11 42 19 43M35 47Q39 40 50 40M53 22V34')
        g.slits(37,18,13,-13)
        g.flare(23,16)
        return
    if k=='radio':
        g.w('M16 22L46 5',3,'light')
        g.b(_box(4,19,56,37,6))
        g.b(_round(22,37,13),'ink')
        g.b(_round(22,37,8),'steel',.65)
        g.gem(22,37,4)
        g.b(_box(38,26,16,7,1),'ink',.6)
        g.f('M41 28V31M44 28V31M47 28V31M50 28V31')
        g.slits(46,41,13)
        g.flare(35,19)
        return
    g.b(_round(32,31,27),'carbon')
    g.b(_round(32,31,23)+_round(32,31,15))
    for radius in (17,19,21):
        g.f(_round(32,31,radius),_PINK,.58,.63)
    g.b('M26 19L44 31L26 43Z','crystal',.85)
    g.slits(32,50,13)
    g.flare(17,14)


@_subjects('checklist address post sealed note journal pdf book')
def _desk(g,k):
    if k in ('post','sealed'):
        g.b('M5 19L12 12H52L59 19V46L53 52H11L5 46Z','steel')
        g.b('M6 20L32 37L58 20V46L52 51H12L6 46Z','ruby',.67)
        g.w('M10 47L25 33M54 47L39 33',1.5,'laser')
        g.b('M7 17L12 12H52L57 17L34 35H30Z','ruby' if k=='post' else 'lilac',.78)
        g.f('M11 17L31 32H33L53 17M12 49H29M36 49H53')
        if k=='sealed':
            g.b('M23 29L32 26L41 29V36Q41 44 32 47Q23 44 23 36Z','steel',.85)
            g.slits(32,35,11)
        else:
            g.slits(32,20,15)
        g.flare(16,12)
        return
    if k == 'book':
        g.b('M4 12L17 7L32 12L47 7L60 12V53L47 50L32 57L17 50L4 53Z')
        g.b('M8 15L17 11L30 15V50L17 45L8 47ZM56 15L47 11L34 15V50L47 45L56 47Z','steel',.69)
        g.s('M13 21L18 19L25 22M13 28L18 26L25 29M13 35L18 33L25 36M39 22L47 19L51 21M39 29L47 26L51 28',_INK,2.45)
        g.slits(45,37,12,-12)
        g.flare(15,11)
        return
    if k=='address':
        g.b(_box(11,5,44,53,6))
        g.b(_box(17,9,33,39,3),'carbon',.65)
        g.b(_round(34,22,7),'crystal',.65)
        g.b('M22 42C22 27 46 27 46 42Z','steel',.65)
        g.w('M7 16H15M7 31H15M7 46H15',3.4)
        g.slits(34,53,13)
        g.flare(20,6)
        return
    if k=='checklist':
        g.b(_box(9,8,46,49,5),'steel')
        g.b(_box(13,12,38,40,3),'carbon',.6)
        g.b('M20 16V9L25 4H39L44 9V16Z')
        g.slits(32,10,13)
        g.w('M19 25L22 28L27 22M19 39L22 42L27 36',2.5,'laser')
        g.w('M33 26H44M33 40H44',2.4)
        g.flare(16,9)
        return
    if k=='journal':
        g.b(_box(11,5,43,53,5),'ruby')
        g.b(_box(15,9,35,45,3),'ink',.6)
        g.w('M7 15H19M7 26H19M7 37H19M7 48H19',3.2)
        g.w('M26 19H43M26 27H39M26 35H44M26 43H35',2.35)
        g.slits(37,50,12)
        g.flare(18,6)
        return
    g.b('M11 9L16 4H38L53 19V53L48 58H16L11 53Z','steel' if k=='pdf' else 'amber')
    g.b('M38 4V15L42 19H53Z','ruby',.72)
    if k=='pdf':
        g.s('M18 15H29M18 22H35M18 29H30M18 36H24',_INK,2.2)
        g.w('M42 41L55 53',4.2,'laser')
        g.b(_round(37,36,11),'ruby',.8)
        g.b(_round(37,36,7.5),'ink',.51)
        g.f('M32 35Q33 31 38 31',_WHITE,1.5)
        g.slits(24,49,13)
    else:
        g.s('M19 23H43M19 31H39M19 39H34',_INK,2.86,.94)
        g.slits(25,49,13)
        g.b('M35 55L50 40V53L48 55Z','ruby',.42)
    g.f('M14 12V9L17 7H34M50 23V33')
    g.flare(19,5)


@_subjects('cloud-sync flight cloud-safe weather')
def _sky(g,k):
    if k=='weather':
        for a in range(-180,35,45):
            g.w('M'+_xy(42,21,14,a)+'L'+_xy(42,21,17,a),2.4,'#ffc756')
        g.b(_round(42,21,11),'amber',.8)
    if k=='flight':
        g.b('M5 30L24 25L28 9Q32-1 36 9L40 25L59 30V38L38 35L36 48L43 54V59L32 56L21 59V54L28 48L26 35L5 38Z','steel')
        g.b('M32 8L37 27V39L32 48L27 39V27Z','ruby',.67)
        g.slits(32,31,11,-90)
        g.flare(32,12)
        return
    g.b('M17 52C1 52-1 30 13 27C11 8 37 4 43 20C53 18 58 25 56 33C65 40 59 52 49 52Z',
        'ruby' if k!='cloud-safe' else 'lilac')
    if k=='cloud-sync':
        g.w('M17 35C21 24 35 22 42 30L42 24M42 30H35M47 36C42 48 28 48 22 41V47M22 41H29',2.8)
        g.slits(27,17,12)
    elif k=='cloud-safe':
        g.b('M21 32L32 28L43 32V39Q43 51 32 56Q21 51 21 39Z','steel')
        g.slits(32,40,13)
    else:
        g.slits(30,35,20)
        g.w('M17 52L14 58M31 52L28 58M45 52L42 58',2.9,'#6fcaff')
    g.f('M8 36Q9 31 15 30Q16 16 29 15M44 23Q50 23 52 30')
    g.flare(19,16)


@_subjects('sensors pulse cpu firmware graph chip-boost partition sectors')
def _silicon(g,k):
    if k in ('partition','sectors'):
        if k=='sectors':
            g.b('M30 5A26 26 0 1 0 56 33H30Z')
            g.b('M35 4V27H58A25 25 0 0 0 35 4Z','steel')
            g.b('M27 34L13 48A22 22 0 0 0 46 48Z','carbon',.6)
            g.f('M11 41Q2 17 26 9M39 8Q50 10 55 23')
            g.slits(20,25,12)
            g.flare(16,11)
            return
        g.b('M7 18L16 7H49L57 18L60 46L53 55H11L4 46Z','carbon')
        g.b('M9 19L17 10H24V41H7Z','ruby',.63)
        g.b('M28 10H40V41H28Z','steel',.63)
        g.b('M44 10H48L54 19L57 41H44Z','azure',.63)
        g.w('M11 48H22M42 48H53',1.6,'laser')
        g.slits(32,48,12)
        g.flare(16,13)
        return
    if k=='graph':
        for x,h,t in ((6,24,'steel'),(24,49,'ruby'),(42,35,'carbon')):
            y=56-h
            g.b(_box(x,y,15,h,3),t)
            g.f(f'M{x+3} {y+9}V{y+4}H{x+10}M{x+3} 52H{x+12}')
            if x==24:
                g.slits(x+7.5,39,13,-90)
            else:
                g.f(''.join(f'M{x+4} {n}h7' for n in range(y+12,50,4)),_PINK,.73)
        g.flare(31,7)
        return
    if k in ('sensors','pulse'):
        if k=='sensors':
            g.b('M6 49A28 28 0 1 1 58 49L51 55H13Z','carbon')
            g.b('M11 41A22 22 0 1 1 53 41L45 38A14 14 0 1 0 19 38Z')
            for i in range(190,360,20):
                g.s('M'+_xy(32,33,18,i)+'L'+_xy(32,33,22,i),_ICE,1.45)
            g.b('M26 37L47 19L35 43Z','steel',.7)
            g.gem(31,39,5)
            g.slits(32,50,13)
            g.flare(18,14)
        else:
            g.b('M3 32H14L23 9L32 42L40 22L46 32H61L56 41H41L34 57H26L21 34L18 41H8Z')
            g.w('M7 36H16L22 23L30 51L40 30L44 36H57',2.05)
            g.slits(30,47,10,73)
            g.flare(22,12)
        return
    pins = ''.join(f'M{n} 5V13M{n} 49V58M5 {n}H13M51 {n}H59' for n in range(18,51,7))
    g.w(pins,2.5,'light')
    g.b(_box(11,10,42,42,5),'ruby' if k=='cpu' else 'steel')
    g.b(_box(16,15,32,32,4),'ink',.76)
    if k=='firmware':
        g.w('M32 21V36M24 29L32 37L40 29',3.1,'laser')
        g.f('M20 37V41H24M40 41H44V37',_ICE,1.8)
        g.slits(32,43,11)
    elif k=='chip-boost':
        g.b('M34 17L20 34H29L28 45L44 27H35L38 17Z')
        g.slits(32,49,11)
    else:
        g.b(_box(22,21,20,20,3),'steel',.72)
        g.slits(32,31,14)
        g.f('M17 34V22L21 18H31M46 29V40L42 44H33')
    g.flare(17,11)


@_subjects('fan battery flash plug-in extensions bug bug-search tools')
def _workbench(g,k):
    if k=='fan':
        g.b(_round(32,31,27.5)+_round(32,31,24),'steel')
        for n in range(5):
            g.parts.append(f'<g transform="rotate({72*n} 32 31)">')
            g.b('M31 28Q18 9 35 9Q48 11 47 18Q33 14 35 28Z','ruby',.59)
            g.f('M29 20Q26 11 35 11L42 13')
            g.parts.append('</g>')
        g.b(_round(32,31,8),'carbon',.8)
        g.slits(32,31,11)
        g.flare(14,12)
        return
    if k in ('battery','flash'):
        if k=='battery':
            g.b(_box(23,4,18,8,2),'steel')
            g.b(_box(12,10,40,48,6),'steel')
            g.b(_box(16,14,32,40,4),'ink',.62)
            for y in [24,34,44]:
                g.b(_box(20,y,24,7,1),'ruby',.48)
            g.slits(32,19,12)
            g.flare(22,10)
        else:
            g.b('M27 5H47L37 24H54L22 59L27 36H10Z')
            g.p('M27 6L25 28L11 35ZM36 25L28 36L23 54L51 25Z',_WHITE,.22)
            g.f('M14 33L29 8H42M30 37L25 52L46 29')
            g.slits(30,30,15)
            g.flare(30,5)
        return
    if k=='plug-in':
        g.b('M10 22H18V6H24V22H40V6H46V22H54V34L43 47H36V58H28V47H21L10 34Z','steel')
        g.b('M10 22H54V34L44 45H20L10 34Z')
        g.slits(32,33,18)
        g.f('M12 25H52M15 34L22 42H42L49 34')
        g.flare(18,22)
        return
    if k=='extensions':
        g.b('M9 16H23C15-1 46-1 39 16H50V28C63 20 63 50 50 43V55H37C44 39 15 39 22 55H9L5 51V39C22 46 22 18 5 25V20Z')
        g.b('M22 25L32 19L43 25V37L32 43L22 37Z','steel',.63)
        g.slits(32,31,14)
        g.f('M9 19H27M22 10C21 3 39 3 38 10M52 31Q56 28 57 33')
        g.flare(26,7)
        return
    if k=='tools':
        g.b('M38 7L47 4L39 17L47 25L59 17Q61 34 44 35L23 56Q14 62 7 55Q1 48 8 40L29 20Q29 11 38 7Z','steel')
        g.b('M8 40L24 25L37 38L22 55Q14 62 7 55Q1 48 8 40Z','ruby',.68)
        g.gem(14,49,4.4,'ink')
        g.slits(24,39,12,-45)
        g.f('M31 25L36 29M37 12Q30 18 34 22')
        g.flare(36,10)
        return
    g.w('M25 14L18 5M39 14L46 5M18 25L7 20L5 15M18 33H4M18 42L8 47L6 53M46 25L57 20L59 15M46 33H60M46 42L56 47L58 53',2.85)
    g.b('M20 24V19C20 6 44 6 44 19V24Z','steel')
    g.b('M15 27L20 21H44L49 27V40C49 61 15 61 15 40Z')
    g.w('M32 35V52',2.1,'laser')
    g.slits(32,28,15)
    g.f('M19 30V40Q19 49 27 51M45 30V39Q45 45 42 47')
    if k=='bug-search':
        g.w('M48 43L58 54',4.8,'laser')
        g.b(_round(43,39,9),'steel')
        g.gem(43,39,6,'lilac')
    g.flare(24,12)


@_subjects('network antenna wifi tether display remote connector printer keyboard mouse cursor')
def _devices(g,k):
    if k=='network':
        g.w('M32 23V32M16 42V32H48V42',3.5,'laser')
        for x,y,t in [(32,14,'ruby'),(16,48,'steel'),(48,48,'steel')]:
            g.b(_box(x-12,y-9,24,17,4),t)
            if x==32:
                g.slits(x,y,14)
            else:
                g.b(_box(x-7,y-5,14,9,2),'ink',.66)
                g.f(f'M{x-4} {y+1}H{x+4}',_RED,1.3)
            g.flare(x-4,y-8,.6)
        return
    if k in ('wifi','antenna'):
        if k=='wifi':
            g.b('M4 20Q32-3 60 20L55 26Q32 7 9 26Z','ruby',.83)
            g.b('M13 31Q32 14 51 31L46 37Q32 26 18 37Z','steel',.83)
            g.b('M22 42Q32 32 42 42L37 48Q32 44 27 48Z','ruby',.77)
            g.gem(32,53,4.5,'ruby')
            g.slits(32,13,12)
            g.flare(15,13)
        else:
            g.b('M28 25H36L48 56H16Z','steel')
            g.b('M32 34L37 48H27Z','ink',.52)
            g.w('M14 6Q-3 23 14 40M21 12Q10 23 21 34M50 6Q67 23 50 40M43 12Q54 23 43 34',3.4,'laser')
            g.b(_round(32,23,8.5),'ruby',.85)
            g.slits(32,23,11)
            g.flare(29,16)
        return
    if k=='tether':
        g.b(_box(7,5,29,49,5),'steel')
        g.b(_box(10,10,23,36,3),'ink',.6)
        g.b(_box(28,22,29,36,5),'ruby')
        g.b(_box(32,26,21,25,3),'carbon',.56)
        g.w('M16 21H32L27 16M45 38H28L33 43',2.75)
        g.slits(43,54,10)
        g.flare(13,6)
        return
    if k in ('display','remote','connector'):
        if k=='connector':
            g.b(_box(5,6,44,33,5),'steel')
            g.b(_box(9,10,36,24,3),'carbon',.61)
            g.b(_box(19,25,40,33,5),'ruby')
            g.b(_box(23,29,32,21,3),'ink',.6)
            g.w('M14 19H34L29 14M48 40H30L35 45',2.6)
            g.slits(39,54,11)
        else:
            g.b('M26 43H38L41 52H47L51 57H13L17 52H23Z','steel')
            g.b(_box(4,8,56,39,5),'ruby')
            g.b(_box(8,12,48,29,3),'ink',.65)
            if k=='display':
                g.p('M10 36L30 18L37 22L44 15H54L35 39H10Z','ruby')
                g.p('M15 39L37 22L44 15H54L22 39Z',_PINK,.36)
                g.f('M11 35L31 18L37 22L44 15M19 39L53 15')
            else:
                g.w('M15 21H44L38 16M49 32H20L26 37',3.12)
            g.slits(32,44,10)
        g.flare(17,8)
        return
    if k=='printer':
        g.b(_box(14,5,36,26,3),'steel')
        g.b(_box(5,19,54,28,5),'ruby')
        g.b('M11 34H53V43H11Z','ink',.65)
        g.b('M17 38H47L51 58H13Z','crystal',.82)
        g.s('M22 44H42M21 50H38',_INK,2.65)
        g.gem(49,26,2.55,'teal')
        g.slits(20,26,13)
        g.flare(16,19)
        return
    if k=='keyboard':
        g.b('M4 22L11 14H53L60 22V43L54 49H10L4 43Z')
        g.b(_box(8,18,48,27,3),'ink',.65)
        for y in (22,29):
            for x in range(11,54,8):
                g.p(_box(x,y,5,5,1),'crystal')
        g.b(_box(21,37,22,5,1),'steel',.42)
        g.slits(15,39,9)
        g.f('M48 39H52',_ICE,1.5)
        g.flare(16,15)
        return
    if k=='mouse':
        g.b('M12 26C12-3 52-3 52 26V37C52 65 12 65 12 37Z','steel')
        g.b('M13 28H51V36C51 63 13 63 13 36Z','ruby',.68)
        g.s('M32 6V27',_INK,2.3)
        g.b(_box(28,12,8,13,3),'ink',.6)
        g.slits(32,42,15)
        g.flare(21,10)
        return
    g.b('M9 5L55 34L37 38L48 54L36 59L26 41L12 55Z','steel')
    g.b('M14 13L45 32L31 34L18 45Z','ruby',.56)
    g.slits(23,28,12,36)
    g.f('M32 40L40 55M16 18L18 37')
    g.flare(13,10)


@_subjects('directory search scan desktop gallery theme layers window pointer-studio')
def _studio(g,k):
    if k in ('directory','desktop'):
        g.b('M5 14L10 9H26L33 16H53L58 21V47L52 53H11L5 47Z','steel')
        g.b('M9 22H54V47H9Z','carbon',.51)
        g.b('M5 30L11 25H58L60 28L55 49L50 54H10L5 49Z')
        g.f('M9 31L13 28H54M8 41V48L12 51H49L52 48')
        if k=='desktop':
            g.b(_box(16,30,12,8,1),'crystal',.41)
            g.b(_box(31,30,12,8,1),'steel',.41)
            g.b(_box(16,41,12,8,1),'carbon',.41)
            g.slits(39,45,12)
        else:
            g.slits(32,38,19)
        g.flare(19,9)
        return
    if k=='scan':
        g.b('M12 27L16 6H50L53 27Z','steel')
        g.b('M13 25H51L59 40V51L53 56H11L5 51V40Z','ruby')
        g.b('M17 28H47L52 39H12Z','ink',.57)
        g.s('M22 12H44M21 19H38',_INK,2.66)
        g.w('M14 35H50',2,'#7efff7')
        g.slits(32,48,15)
        g.flare(21,6)
        return
    if k=='search':
        g.b('M36 42L42 36L59 50L59 55L54 60H50Z','steel')
        g.b(_round(26,25,21)+' '+_round(26,25,14),'ruby')
        g.p(_round(26,25,13.5),'ink',.83)
        g.f('M15 24Q15 15 27 14M37 26Q35 36 25 36',_ICE,1.48)
        g.slits(26,25,14)
        g.flare(17,7)
        return
    if k in ('layers','pointer-studio'):
        for y,t in ((34,'steel'),(25,'ink'),(15,'ruby')):
            g.b(f'M5 {y+5}L32 {y-10}L59 {y+5}L32 {y+21}Z',t,.86)
            g.f(f'M11 {y+7}L32 {y+18}L53 {y+7}')
        if k=='pointer-studio':
            g.b('M33 24L57 39L47 42L53 53L46 57L40 46L33 52Z','crystal',.81)
        g.slits(32,20,16)
        g.flare(26,9)
        return
    if k=='theme':
        g.b('M34 5C14 4 2 17 4 35C6 54 27 64 42 55C48 51 39 46 43 40C46 36 56 42 59 32C62 21 48 6 34 5Z','steel')
        g.b(_round(25,37,8),'ink',.68)
        for x,y,t in ((14,23,'ruby'),(25,15,'amber'),(39,16,'teal'),(50,26,'lilac')):
            g.gem(x,y,4.8,t)
        g.slits(33,51,13)
        g.flare(21,9)
        return
    if k=='gallery':
        g.b('M6 17L46 5L51 9L59 43L18 53L13 50Z','steel')
        g.b(_box(6,17,51,39,5),'ruby')
        g.b(_box(10,21,43,29,3),'ink',.59)
        g.p('M11 46L22 32L31 41L41 27L52 44V49H11Z','steel')
        g.p('M22 32L27 40L12 46ZM42 27L34 45L51 41Z',_ICE,.42)
        g.gem(30,28,3.8,'amber')
        g.slits(32,51,12)
        g.flare(17,17)
        return
    g.b(_box(5,8,44,34,4),'steel')
    g.b(_box(9,16,36,22,2),'carbon',.68)
    g.b(_box(16,23,43,33,4))
    g.b(_box(20,31,35,21,2),'ink',.6)
    g.w('M26 44V37H34M49 38V46H41',1.8)
    g.slits(31,27,11)
    g.flare(14,8)


@_subjects('lock open-lock keyring key vault passbook guard policy firewall')
def _locks(g,k):
    if k in ('key','keyring'):
        if k=='keyring':
            g.b(_round(36,22,16)+_round(36,22,10),'steel',.8)
            g.b('M39 28L49 23L60 42L57 49L50 47L49 42L44 42Z','amber',.85)
        g.b('M34 6C57-3 68 33 44 37L37 36L31 42H26V49H19V56H6V45L25 26Q21 14 34 6Z','steel')
        g.b(_round(41,21,14))
        g.gem(44,17,5,'ink')
        g.w('M11 49L27 33',1.9,'laser')
        g.slits(40,29,11,-15)
        g.flare(34,10)
        return
    if k=='vault':
        g.b(_box(6,6,52,51,7),'steel')
        g.b(_box(11,11,42,41,4),'carbon',.68)
        g.b(_round(32,31,16))
        g.b(_round(32,31,11),'ink',.67)
        for angle in (0,120,240):
            g.w('M32 31L'+_xy(32,31,11,angle-90),3.2)
        g.gem(32,31,4.3,'steel')
        g.w('M7 16V23M7 40V47',3,'laser')
        g.slits(32,51,12)
        g.flare(20,20)
        return
    if k=='passbook':
        g.b('M5 18L11 11L44 5L50 10V23H5Z','steel')
        g.b('M5 18H51L57 24V49L51 55H12L5 48Z','ruby')
        g.b('M37 29H59V43H37C29 43 29 29 37 29Z','carbon',.7)
        g.gem(42,36,3.8,'crystal')
        g.slits(18,34,13)
        g.f('M9 23H50M9 45L15 51H48M17 13L44 9')
        g.flare(17,18)
        return
    if k in ('guard','policy'):
        g.b('M32 4L58 13V30Q58 47 32 59Q6 47 6 30V13Z','steel')
        g.b('M32 10L52 17V30Q52 43 32 53Q12 43 12 30V17Z','ruby',.73)
        g.p('M32 11V51Q13 42 13 30V18Z',_INK,.24)
        g.f('M16 19L32 13L48 19M16 33Q18 42 32 49')
        if k=='guard':
            g.w('M21 29L29 37L44 21',4.8)
        else:
            g.gem(32,23,5.2,'crystal')
            g.b('M21 38C21 27 43 27 43 38Z','steel',.7)
        g.slits(32,45,11)
        g.flare(24,9)
        return
    if k=='firewall':
        g.b('M15 28Q13 18 23 8Q23 19 29 19Q41 11 34 4Q54 12 49 31Z','amber')
        g.b(_box(5,25,54,31,4),'ruby')
        g.s('M7 35H57M7 45H57M21 27V35M43 27V35M14 35V45M32 35V45M50 35V45M21 45V54M43 45V54',_INK,2.15)
        g.f('M8 33H17M24 33H39M46 33H54M16 43H29M35 43H48')
        g.slits(32,50,12)
        g.flare(17,25)
        return
    if k=='open-lock':
        g.b('M12 29V19C12 1 46 1 46 19H37C37 11 21 11 21 19V29Z','steel')
    else:
        g.b('M14 29V21C14-1 50-1 50 21V29H41V21C41 10 23 10 23 21V29Z','steel')
    g.b(_box(9,24,46,33,6))
    g.b('M25 37A7 7 0 1 1 39 37L36 41L38 49H26L28 41Z','ink',.66)
    g.f('M13 33V30L16 27H46M13 42V49L17 53H23M51 42V49L47 53H41')
    g.slits(32,53,11)
    g.flare(20,10)


@_subjects('prism hex seal mask certificate hash rules shared')
def _identity(g,k):
    if k=='prism':
        g.b('M13 11L22 6H42L51 11L60 26L32 58L4 26Z','ruby')
        g.b('M13 11L22 6H42L51 11L60 26H4Z','steel',.67)
        g.p('M5 26H21L32 57L40 26H58L32 58Z',_INK,.24)
        g.p('M21 26L32 7L40 26ZM19 27L32 56L5 27Z',_WHITE,.32)
        g.f('M16 10L21 26L32 7L41 26L49 10M21 26L32 56L41 26')
        g.slits(32,34,12)
        g.flare(20,8)
        return
    if k == 'mask':
        g.b('M3 19L10 12L32 18L54 12L61 19L56 41L44 48L32 39L20 48L8 41Z','ruby')
        g.b('M11 24L24 27L27 35L17 36L12 32ZM53 24L40 27L37 35L47 36L52 32Z','ink',.69)
        g.f('M8 21L11 16L30 21M34 21L53 16L56 21M10 38L20 44L30 36')
        g.slits(32,24,11)
        g.flare(13,15)
        return
    if k == 'certificate':
        g.b(_box(7,8,48,40,5),'steel')
        g.b(_box(11,12,40,32,2),'carbon',.64)
        g.w('M17 20H43M17 27H31M17 34H24',2.2)
        g.b('M34 39L29 57L39 53L47 59L50 39Z','ruby',.73)
        g.b(_star(42,38,12,10,2.9),'amber',.58)
        g.slits(42,38,12)
        g.flare(18,8)
        return
    if k=='rules':
        g.b('M13 6H43L53 16V52L48 57H13L8 52V11Z','steel')
        g.b(_box(12,11,35,41,4),'ink',.66)
        g.w('M20 20H39M20 28H30M20 36H25',2.4)
        g.b('M29 33L44 28L58 33V41Q57 53 44 59Q29 53 29 41Z','ruby',.79)
        g.w('M37 41L42 46L51 37',2.8)
        g.slits(21,46,11)
        g.flare(18,6)
        return
    if k=='hash':
        g.b('M20 6H29L26 18H39L42 6H51L48 18H59L57 27H46L43 37H54L52 46H41L38 58H29L32 46H19L16 58H7L10 46H4L6 37H12L15 27H7L9 18H17ZM24 27L21 37H34L37 27Z')
        g.b('M9 18H59L57 27H7Z','steel',.64)
        g.slits(31,22,12)
        g.f('M12 39H45M14 40L21 12M31 54L33 47')
        g.flare(21,18)
        return
    if k=='shared':
        g.w('M14 32L45 15M14 32L45 48',4.7)
        for x,y,t in ((15,32,'ruby'),(46,15,'steel'),(46,48,'steel')):
            g.b(_round(x,y,11),t)
            if x==15:
                g.slits(x,y,13)
            else:
                g.gem(x,y,5)
            g.flare(x-4,y-10,.7)
        return
    if k=='seal':
        g.b(_star(32,28,24,12,4.4),'steel')
        g.b('M17 43L11 58L24 54L30 58L33 44ZM47 43L53 58L40 54L34 58L31 44Z','ruby',.72)
        g.b(_round(32,28,17))
        g.w('M23 27L30 34L41 22',3.55)
        g.slits(32,40,11)
        g.flare(21,15)
        return
    g.b('M32 4L56 18V46L32 59L8 46V18Z','steel')
    g.b('M32 10L50 21V42L32 53L14 42V21Z','carbon',.61)
    g.b('M32 15L45 23V39L32 47L19 39V23Z','ruby',.83)
    g.slits(32,31,15)
    g.f('M10 21L32 8L54 21M16 40L32 50L48 40')
    g.flare(21,12)


@_subjects('database db-view db-scan db-import db-key db-terminal')
def _storage(g,k):
    x=32 if k=='database' else 27
    g.parts.append(f'<g transform="translate({x-32} 0)">')
    for i,t in ((28,'ruby'),(15,'carbon'),(2,'ruby')):
        g.b(f'M11 {i+12}C11 {i+2} 53 {i+2} 53 {i+12}V{i+22}C53 {i+33} 11 {i+33} 11 {i+22}Z',t,.86)
        g.f(f'M14 {i+21}Q27 {i+30} 50 {i+21}',_PINK,1.1)
    g.b('M11 14C11 2 53 2 53 14C53 26 11 26 11 14Z','steel',.63)
    g.slits(32,14,15)
    g.flare(19,8)
    g.parts.append('</g>')
    if k!='database':
        _tool(g,k.split('-')[1])


def _tool(g,k):
    """Secondary tool in the lower right, with its own silhouette."""
    if k in ('view','scan'):
        g.w('M48 47L58 57',5.4,'light')
        g.b(_round(42,40,12),'ruby')
        g.b(_round(42,40,8.4),'azure' if k=='view' else 'ink',.5)
        g.f('M36 39Q37 35 42 35',_ICE,1.19)
        if k=='scan':
            g.w('M37 40H48M42 35V45',1.85)
    elif k=='key':
        g.b('M31 54L43 42C39 27 61 26 60 39Q58 49 49 48L47 52H43V56H39V59H31Z','amber',.81)
        g.gem(52,38,3,'ink')
    elif k=='import':
        g.w('M46 30V56M35 45L46 56L57 45',5.4,'#97ffdc')
    elif k=='terminal':
        g.b(_box(30,30,30,25,4),'ruby',.66)
        g.w('M36 37L43 43L36 49M48 49H54',2.55)
    elif k=='list':
        g.b(_box(32,30,27,26,4),'steel',.85)
        g.s('M38 36H53M38 43H53M38 50H49',_INK,2.96)
    elif k=='stats':
        for n,h,t in ((32,13,'steel'),(42,27,'ruby'),(52,20,'crystal')):
            g.b(_box(n,57-h,7,h,1.6),t,.7)
    elif k=='restore':
        g.w('M32 41A14 14 0 1 1 34 53M32 31V42H42',4.1,'#8dffd9')
    elif k=='check':
        g.b(_round(45,44,14),'emerald')
        g.w('M37 44L43 50L54 38',3.4)
    elif k=='clock':
        g.b(_round(45,44,14),'steel')
        g.b(_round(45,44,11),'ink',.58)
        g.w('M45 36V44L51 48',2.7)
    elif k=='medical':
        g.b('M40 30H51V39H60V50H51V59H40V50H31V39H40Z','ruby')
        g.s('M45.5 35V54M36 44.5H55',_ICE,2.94)
    elif k=='folder':
        g.b('M31 34H42L47 39H59V55H31Z','steel')
        g.b('M31 44H60L56 56H32Z','ruby',.65)
    elif k=='shield':
        g.b('M31 34L45 29L59 34V42Q59 52 45 59Q31 52 31 42Z','ruby')
        g.w('M38 42L43 47L52 38',2.6)
    elif k=='launch':
        g.b('M35 29L59 44L35 59Z','emerald')
        g.f('M38 34V53L53 44')
    elif k=='stop':
        g.b(_box(34,32,24,24,4),'ruby')
        g.s('M40 44H52',_WHITE,3.82)
    elif k=='send':
        g.w('M32 44H57M45 32L57 44L45 56',5,'#a4fbff')
    elif k=='receive':
        g.w('M58 44H33M45 32L33 44L45 56',5,'#a4fbff')
    elif k=='wave':
        g.w('M29 44H36L40 36L46 54L52 38L55 44H58',3.36,'#90ffee')
    elif k=='edit':
        g.b('M31 58L33 48L52 29L60 37L41 56Z','amber')
        g.s('M35 47L42 54M49 34L55 40',_INK,2.2)
    else:
        raise ValueError(k)


@_subjects('disk-view disk-restore disk-list disk-scan disk-check disk-import disk-medical disk-clock disk-stats disk-folder disk-key disk-edit')
def _disk(g,k):
    g.b('M10 6H40L46 12V47L40 53H10L5 48V12Z','carbon')
    g.b(_round(25,26,17),'steel')
    g.b(_round(25,26,11),'ruby',.77)
    g.gem(25,26,4,'ink')
    g.f('M11 26A14 14 0 0 1 25 12M14 25Q14 19 19 16')
    g.slits(17,47,13)
    g.flare(16,11)
    _tool(g,k.split('-')[1])


@_subjects('signal relay-node network-scan spectrum packet waves dish target radar cyber-eye')
def _signals(g,k):
    if k=='dish':
        g.b('M21 40H34L41 52H49L53 58H10L14 52H17Z','steel')
        g.b('M10 8L51 45C20 62-8 30 10 8Z')
        g.w('M29 25L45 10',3.5)
        g.gem(45,10,5)
        g.w('M48 22Q54 20 56 14M49 30Q58 27 60 19',2,'laser')
        g.slits(20,34,13,38)
        g.flare(10,17)
        return
    if k=='relay-node':
        g.b('M6 14L18 7L29 14V27L18 34L6 27ZM35 14L46 7L58 14V27L46 34L35 27Z','steel')
        g.w('M18 34V43H46V34M29 20H35',3.1,'laser')
        g.b('M20 40L32 33L44 40V52L32 59L20 52Z')
        g.slits(32,46,13)
        g.gem(18,20,6,'azure')
        g.gem(46,20,6,'ruby')
        g.flare(14,10)
        return
    if k=='spectrum':
        for n,h,t in ((6,16,'steel'),(15,31,'ruby'),(24,53,'ruby'),(33,40,'steel'),(42,26,'ruby'),(51,15,'steel')):
            g.b(_box(n,int(31-h/2),6,h,2),t,.72)
        g.slits(27,30,13,-90)
        g.flare(27,6)
        return
    if k=='signal':
        g.b('M4 19L10 13H54L60 19V45L54 51H10L4 45Z','steel')
        g.b(_box(8,18,48,27,4),'ink',.78)
        g.f('M13 25H51M13 32H51M13 39H51M19 21V42M31 21V42M43 21V42',_SHELL,.62,.74)
        g.w('M11 34H18L23 24L31 40L39 21L45 34H54',2.9,'laser')
        g.slits(32,48,11)
        g.flare(16,13)
        return
    if k=='waves':
        g.b('M4 36Q12 8 22 20L36 38Q45 47 58 19L60 31Q48 59 36 48L19 30Q12 25 6 47Z','ruby')
        g.w('M4 28Q12 4 24 13L40 31Q48 39 56 11',2.7)
        g.slits(42,46,12,-15)
        g.flare(17,13)
        return
    if k=='packet':
        for n,t in ((13,'ruby'),(32,'steel'),(51,'ruby')):
            y=12 if n==32 else 22
            g.b(_box(n-7,y,14,30,4),t)
            g.f(f'M{n-4} {y+6}V{y+15}')
        g.w('M6 16H16M46 16H56M26 49H38',2,'laser')
        g.slits(32,26,13,-90)
        g.flare(30,12)
        return
    if k=='cyber-eye':
        g.b('M3 31Q31-10 61 31Q31 71 3 31Z','steel')
        g.b('M7 31Q32 1 57 31Q32 60 7 31Z','ink',.5)
        g.b(_round(32,31,16))
        g.b(_round(32,31,10),'carbon',.62)
        g.slits(32,31,13)
        g.f('M19 30Q21 19 31 18M34 44Q42 42 45 34')
        g.flare(22,20)
        return
    if k=='network-scan':
        g.w('M13 17L39 15L27 36L13 17M27 36L13 49',3,'light')
        for x,y,t in ((13,17,'ruby'),(39,15,'steel'),(27,36,'ruby'),(13,49,'steel')):
            g.b(_round(x,y,8),t,.77)
        g.slits(13,17,10)
        _tool(g,'view')
        g.flare(34,9)
        return
    g.b(_round(32,31,26),'steel')
    g.b(_round(32,31,22),'ink',.69)
    if k=='radar':
        g.p('M32 31L19 15Q39 2 51 23Z','ruby',.95)
        g.s(_round(32,31,16)+_round(32,31,9),_PINK,1.16,.79)
        g.f('M32 12V49M13 31H51',_ICE,1)
        g.w('M32 31L46 17',2.6,'laser')
        g.gem(20,36,2.8)
        g.gem(38,42,2.8,'teal')
        g.slits(32,54,12)
    else:
        g.s(_round(32,31,14),'laser',4)
        g.w('M32 4V21M32 41V58M5 31H22M42 31H59',2.6,'light')
        g.slits(32,31,12)
    g.flare(18,10)


@_subjects('crystal toolset widget gamepad user users training tour help location')
def _utilities(g,k):
    if k=='crystal':
        for angle in range(0,360,60):
            g.parts.append(f'<g transform="rotate({angle} 32 31)">')
            g.b('M29 28V20L21 12L24 9L29 13V6L32 3L35 6V13L40 9L43 12L35 20V28Z','azure',.58)
            g.f('M32 6V24M24 11L32 18L40 11',_ICE,1.26)
            g.parts.append('</g>')
        g.b('M32 18L43 24V37L32 44L21 37V24Z','steel',.84)
        g.b('M32 22L40 26V35L32 40L24 35V26Z','ruby',.57)
        g.slits(32,31,12)
        g.flare(26,14,.95)
        return
    if k=='toolset':
        g.b('M19 22V12L24 7H40L45 12V22H38V15H26V22Z','steel')
        g.b('M5 23L11 17H53L59 23V50L54 55H10L5 50Z')
        g.b('M5 29H59V37H5Z','ink',.56)
        g.b('M13 26H22V40H13ZM42 26H51V40H42Z','steel',.6)
        g.slits(32,45,13)
        g.f('M10 23L14 20H50M9 43V48L12 51H52L55 48V43')
        g.flare(17,17)
        return
    if k=='gamepad':
        g.b('M6 26Q10 8 25 15H39Q54 8 58 26L61 45Q58 55 49 50L42 43H22L15 50Q5 55 3 45Z')
        g.b('M15 24H21V29H27V35H21V41H15V35H9V29H15Z','steel',.63)
        for x,y,t in ((45,25,'amber'),(52,32,'azure'),(45,39,'teal'),(38,32,'lilac')):
            g.gem(x,y,2.73,t)
        g.slits(32,21,12)
        g.f('M7 41L10 24L14 19M50 19L54 23L57 41')
        g.flare(18,15)
        return
    if k=='widget':
        for x,y,t in [(6,5,'steel'),(35,5,'ruby'),(6,34,'ruby'),(35,34,'carbon')]:
            if t=='steel':
                g.b(_round(x+11,y+11,11),t)
                g.slits(x+11,y+11,14)
            elif t=='carbon':
                g.b(_box(x,y,22,22,4),t)
                g.w(f'M{x+5} {y+11}h12M{x+11} {y+5}v12',2.7)
            else:
                g.b(_box(x,y,22,22,4),t)
                g.f(f'M{x+3} {y+12}V{y+5}L{x+5} {y+3}H{x+11}')
        g.flare(14,6)
        return
    if k in ('user','users'):
        if k=='users':
            g.b(_round(47,18,9.5),'steel')
            g.b('M38 30Q59 24 60 44V50H38Z','carbon')
            g.parts.append('<g transform="translate(-3 6) scale(.87)">')
        g.b('M22 35Q5 39 7 55Q32 62 57 55Q59 39 42 35L32 41Z')
        g.b(_round(32,19,14),'steel')
        g.slits(32,50,16)
        g.f('M12 48Q14 41 21 39M43 39Q50 41 52 48M21 19Q23 9 33 8')
        g.flare(24,9)
        if k=='users':
            g.parts.append('</g>')
        return
    if k=='training':
        g.b('M15 28V46Q32 59 49 46V28Z','steel')
        g.b('M4 23L32 9L60 23L32 37Z')
        g.w('M55 27V43L52 49M55 43L58 49',2.6,'#ffda81')
        g.slits(32,23,15)
        g.f('M8 23L32 12L56 23M18 44Q31 54 45 44')
        g.flare(22,15)
        return
    if k=='tour':
        g.b('M27 57V6H35V57Z','steel')
        g.b('M8 11H49L60 21L49 31H8Z')
        g.b('M55 35H16L5 45L16 55H55Z','carbon')
        g.slits(31,21,18)
        g.w('M17 45H43M24 40L17 45L24 50',2.65)
        g.flare(16,11)
        return
    if k=='help':
        g.b(_round(32,31,27)+_round(32,31,13),'steel')
        for a in range(0,360,90):
            g.parts.append(f'<g transform="rotate({a} 32 31)">')
            g.b('M22 6Q32 2 42 6L37 19Q32 17 27 19Z','ruby',.65)
            g.f('M25 8Q32 5 39 8')
            g.parts.append('</g>')
        g.slits(32,11,12)
        g.flare(15,11)
        return
    g.b('M10 26C10-3 54-3 54 26Q54 39 32 59Q10 39 10 26Z','ruby')
    g.b(_round(32,25,14),'steel')
    g.b(_round(32,25,10),'ink',.68)
    g.slits(32,25,14)
    g.f('M16 20Q19 10 30 8M15 34L31 54L43 41')
    g.flare(21,9)


@_subjects('letters symbols spelling lamp night day logs keycaps radio-link')
def _misc(g,k):
    if k=='letters':
        g.b('M5 55L24 8L32 5L40 8L59 55H44L41 45H23L20 55ZM27 34H37L32 19Z')
        g.b('M16 35H48L52 43H12Z','steel',.72)
        g.slits(32,39,13)
        g.f('M10 51L27 11L32 9M38 11L47 32M50 46L53 52')
        g.flare(25,10)
        return
    if k=='symbols':
        g.b(_round(32,31,27),'steel')
        g.b(_round(32,31,23),'ruby',.73)
        g.gem(22,24,4,'ink')
        g.gem(42,24,4,'ink')
        g.w('M17 35Q31 51 47 35',3.17)
        g.slits(32,14,12)
        g.flare(18,11)
        return
    if k=='spelling':
        g.b('M7 11L11 7H45L49 11V46L45 50H11L7 46Z','steel')
        g.s('M14 34L21 15L28 34M17 27H25M34 17H42M34 24H40',_INK,3.13)
        g.w('M26 44L38 55L59 31',5,'laser')
        g.slits(18,42,12)
        g.flare(14,7)
        return
    if k in ('day','night','lamp'):
        if k=='night':
            g.b('M39 5C25 8 25 43 57 36C51 63 15 64 8 38C2 18 19 4 39 5Z','steel')
            g.b('M46 8L50 17L59 21L50 25L46 33L42 25L34 21L42 17Z')
            g.slits(23,33,14,51)
            g.f('M12 39Q22 57 42 50M12 26Q12 17 25 11')
            g.flare(19,13)
        elif k=='lamp':
            g.b('M17 9H42L53 33H6Z','ruby')
            g.b('M27 33H34V49L47 53V57H14V53L27 49Z','steel')
            g.w('M46 34V44',2.15,'#ffda92')
            g.slits(30,22,14)
            g.flare(20,9)
        else:
            for a in range(0,360,45):
                g.w('M'+_xy(32,31,22,a)+'L'+_xy(32,31,27,a),2.8,'laser')
            g.b(_round(32,31,18),'amber')
            g.slits(32,31,16)
            g.flare(21,17)
        return
    if k=='radio-link':
        g.b('M12 16Q12 5 24 5Q36 5 36 16V29Q36 39 24 39Q12 39 12 29ZM19 16V29Q24 36 29 29V16Q24 9 19 16Z','steel')
        g.b('M5 33Q5 22 17 22Q29 22 29 33V46Q29 57 17 57Q5 57 5 46ZM12 34V46Q17 53 22 46V34Q17 27 12 34Z','ruby')
        g.w('M40 25Q46 31 40 37M47 19Q58 31 47 43M53 13Q65 31 53 49',2.7,'laser')
        g.slits(17,40,13,90)
        g.flare(24,6)
        return
    if k=='keycaps':
        for x,y,t in ((6,32,'steel'),(34,32,'ruby'),(20,6,'ruby')):
            g.b(_box(x,y,23,23,4),t)
            g.b(_box(x+3,y+3,17,15,3),'ink',.45)
        g.slits(31,16,12)
        g.w('M21 39L16 43L21 47M41 39L46 43L41 47',2.6)
        g.flare(26,6)
        return
    g.b('M10 9L15 4H47L53 10V53L47 58H15L10 53Z','steel')
    g.b(_box(14,9,35,44,3),'ink',.62)
    for row in (17,27,37):
        g.gem(21,row,2.4,'ruby' if row==27 else 'teal')
        g.w(f'M28 {row}H{43 if row!=27 else 37}',2.12)
    g.slits(33,47,14)
    g.flare(17,5)


@_subjects('system-time timetable timer')
def _time(g,k):
    if k=='timetable':
        g.b(_box(6,10,51,46,5),'steel')
        g.b(_box(6,10,51,13,4),'ruby',.72)
        g.w('M17 6V15M46 6V15',3.7)
        for x in (13,23,33,43):
            for y in (27,36,45):
                g.p(_box(x,y,6,6,1),'ruby' if (x,y)==(23,36) else _INK)
        g.slits(32,16,13)
        g.flare(10,12)
        return
    if k=='timer':
        g.b(_box(24,4,16,10,3),'steel')
        g.w('M47 18L52 13',4.5)
        g.b(_round(32,34,23))
        g.b(_round(32,34,18),'ink',.73)
        g.w('M32 34L40 22',2.9)
        g.slits(32,44,13)
        g.gem(32,34,3.2,'steel')
        g.flare(18,15)
        return
    g.b(_round(28,27,23),'steel')
    g.b(_round(28,27,19),'ink',.72)
    for a in range(0,360,30):
        g.f('M'+_xy(28,27,13 if a%90 else 12,a)+'L'+_xy(28,27,16,a),_SHELL,1.25)
    g.w('M28 14V27L18 32',2.95)
    g.gem(28,27,3.2)
    g.b(_star(45,44,15,8,3.5),'ruby',.72)
    g.b(_round(45,44,8.3),'carbon',.65)
    g.slits(45,44,11)
    g.flare(16,8)


@_subjects('zip parcel market download install updates box-cart cart')
def _software(g,k):
    if k=='zip':
        g.b(_box(11,5,42,52,6),'ruby')
        g.b(_box(23,6,18,47,2),'ink',.72)
        for y in range(8,34,5):
            x=26 if y%2 else 31
            g.p(_box(x,y,8,4,1),'crystal')
        g.b('M23 35L28 30H36L41 35L44 49L39 54H25L20 49Z','steel',.7)
        g.slits(32,45,14)
        g.f('M15 13V47L18 51M49 13V47L46 51')
        g.flare(17,7)
        return
    if k=='parcel':
        g.b('M5 20L32 7L59 20V47L32 58L5 47Z','ruby')
        g.b('M5 20L32 7L59 20L32 31Z','steel',.65)
        g.b('M32 31L59 20V47L32 58Z','carbon',.54)
        g.b('M14 16L22 12L51 24V50L43 53V27Z','steel',.57)
        g.slits(18,37,14,18)
        g.f('M8 24V45L26 52M34 32L55 24')
        g.flare(32,7)
        return
    if k=='market':
        g.b(_box(9,21,46,34,3),'steel')
        g.b(_box(15,30,33,25,2),'ink',.61)
        g.b('M6 19L14 8H50L58 19V25Q51 34 45 25Q38 34 32 25Q25 34 19 25Q12 34 6 25Z','ruby')
        g.b('M19 25V19L22 8H32V25Q25 34 19 25ZM45 25V19L42 8H50L58 19V25Q51 34 45 25Z','steel',.45)
        g.slits(32,42,17)
        g.f('M9 19H55M18 34V50H45')
        g.flare(18,8)
        return
    if k=='download':
        g.b('M4 38L12 30H22V38H42V30H52L60 38V50L53 57H11L4 50Z','steel')
        g.b('M5 39H21L27 46H37L43 39H59V50L53 56H11L5 50Z','ruby',.57)
        g.b('M24 5H40V21H51L32 41L13 21H24Z','ruby')
        g.slits(32,51,12)
        g.f('M27 8V24H20L32 37M40 40H55')
        g.flare(26,6)
        return
    if k=='install':
        g.b('M5 17L18 10L31 17L19 24L32 30L46 24L33 17L46 10L59 17L54 25L59 33L32 54L5 33L10 25Z','steel')
        g.b('M10 25L32 35L54 25V45L32 57L10 45Z','ruby',.69)
        g.b('M32 35L54 25V45L32 57Z','carbon',.5)
        g.w('M32 5V26M23 17L32 26L41 17',4,'#ffd7a6')
        g.slits(20,41,12,22)
        g.flare(18,11)
        return
    if k=='updates':
        g.b('M7 23Q15 4 36 7L47 12L54 6V27H33L40 20Q24 11 15 28Z','ruby')
        g.b('M57 40Q49 59 28 56L17 51L10 57V36H31L24 43Q40 52 49 35Z','steel')
        g.slits(31,31,13)
        g.f('M13 20Q23 4 43 14M52 42Q40 57 21 49')
        g.flare(22,12)
        return
    if k=='box-cart':
        g.b('M4 20L32 6L60 20L32 34Z','steel')
        g.b('M4 28L32 42L60 28V36L32 50L4 36Z','ruby')
        g.b('M4 41L32 55L60 41V46L32 59L4 46Z','steel',.65)
        g.slits(32,20,16)
        g.f('M11 20L32 10L52 20')
        g.flare(21,12)
        return
    g.w('M5 8H12L23 47H51',3.5)
    g.b('M15 16H59L53 37L21 41Z','ruby')
    g.slits(36,27,16)
    g.gem(25,54,4.6,'steel')
    g.gem(49,54,4.6,'steel')
    g.f('M20 19H55L50 34L25 37')
    g.flare(24,17)


@_subjects('project puzzle-code blocks branch merge terminal-build mobile-code vm container')
def _developer(g,k):
    if k in ('branch','merge'):
        g.w('M18 14V50',6.4)
        if k=='branch':
            g.w('M18 43Q18 30 32 30Q46 30 46 15',5.4,'laser')
            g.gem(46,14,8,'ruby')
        else:
            g.w('M18 14Q18 28 32 28Q46 28 46 42',5.4,'laser')
            g.gem(46,44,8,'ruby')
        g.gem(18,14,8,'steel')
        g.b(_round(18,48,10),'ruby',.84)
        g.slits(18,48,12)
        g.flare(15,8,.81)
        return
    if k=='puzzle-code':
        g.b('M7 12H18Q23 22 30 12H49L54 17V26Q41 31 54 39V50H36Q30 39 23 50H7Z','ruby')
        g.w('M22 23L13 31L22 39M37 23L46 31L37 39M32 21L27 41',3.2)
        g.slits(40,16,11)
        g.f('M11 15H17M10 38V46H17')
        g.flare(12,12)
        return
    if k=='mobile-code':
        g.b(_box(13,4,38,55,6),'steel')
        g.b(_box(17,9,30,44,3),'ink',.61)
        g.w('M25 24L16 32L25 40M39 24L48 32L39 40',3.41)
        g.b('M33 20H38L31 44H26Z','ruby',.75)
        g.slits(32,14,12)
        g.f('M26 56H38',_INK,1.22)
        g.flare(20,5)
        return
    if k=='project':
        g.b('M6 15L12 9H28L34 15H52L58 21V48L52 54H12L6 48Z','steel')
        g.b('M6 24H20L25 20H58V48L52 54H12L6 48Z','ruby',.72)
        g.w('M24 29L15 37L24 45M40 29L49 37L40 45M35 27L29 47',3)
        g.slits(19,15,11)
        g.flare(15,9)
        return
    if k=='terminal-build':
        g.b(_box(4,8,49,39,6),'ruby')
        g.b(_box(8,14,41,28,3),'carbon',.65)
        g.w('M14 21L22 28L14 35M27 35H34',3.3)
        g.b(_star(45,44,15.8,8,4),'steel',.73)
        g.gem(45,44,7,'ruby')
        g.slits(28,11,11)
        g.flare(12,9)
        return
    if k in ('blocks','container'):
        for x,y,t in ((5,29,'ruby'),(32,29,'steel'),(18.5,6,'carbon' if k=='blocks' else 'ruby')):
            g.b(f'M{x} {y+7}l13-7 13 7v15l-13 7-13-7Z',t,.78)
            g.p(f'M{x+13} {y+14}l13-7v15l-13 7Z',_INK,.23)
            g.f(f'M{x} {y+7}l13 7 13-7M{x+13} {y+14}v14')
        if k=='container':
            g.w('M10 28V15H16M48 15H54V28M22 58H42',2.4,'laser')
        g.slits(31,14,13)
        g.flare(22,13)
        return
    g.b('M5 17L32 4L59 17V46L32 59L5 46Z','steel')
    g.b('M5 17L32 30L59 17V46L32 59L5 46Z','ruby',.68)
    g.b('M32 30L59 17V46L32 59Z','carbon',.59)
    g.w('M12 27L24 33V44L12 38ZM40 33L52 27V38L40 44Z',1.96)
    g.slits(32,17,16)
    g.f('M10 17L32 7L54 17')
    g.flare(24,9)


@_subjects('dock sun-wall paper-stack reader glasses inkpen feed news')
def _accessories(g,k):
    if k=='dock':
        g.b('M7 31L15 21H49L57 31L60 46L55 52H9L4 46Z','steel')
        g.b('M6 35H58L60 46L55 52H9L4 46Z','carbon',.65)
        for x,y,t in ((18,23,'ruby'),(32,15,'ruby'),(46,23,'azure')):
            g.b(_box(x-6,y-6,12,12,3),t,.76)
        g.slits(32,44,14)
        g.flare(29,10)
        return
    if k=='sun-wall':
        g.b('M6 15L13 8H51L58 15V44L51 51H13L6 44Z','steel')
        g.b(_box(10,12,44,34,3),'ink',.6)
        g.b('M15 36A17 17 0 0 1 49 36Z','ruby',.73)
        g.w('M13 37H51M19 42H45',1.84)
        g.f('M32 14V17M17 17L22 21M47 17L42 21')
        g.b('M16 51H48L52 56H12Z','ruby',.59)
        g.slits(32,53,12)
        g.flare(16,9)
        return
    if k=='paper-stack':
        g.b('M6 16L35 5L51 47L20 58Z','carbon')
        g.b('M19 5L57 13L49 58L11 49Z','steel',.85)
        g.b(_box(15,12,33,42,3),'ruby',.65)
        g.w('M21 24H42M21 31H36M21 38H39',2.12)
        g.slits(33,46,12)
        g.flare(21,12)
        return
    if k=='reader':
        g.b('M8 12L15 5H47L54 12V52L48 58H14L8 52Z','carbon')
        g.b(_box(13,10,36,39,4),'crystal',.7)
        g.s('M20 19H41M20 27H36M20 35H42M20 42H32',_INK,2.32)
        g.slits(31,53,12)
        g.flare(18,7)
        return
    if k=='glasses':
        g.b('M8 37L18 13L25 10L26 15L22 17L18 34ZM56 37L46 13L39 10L38 15L42 17L46 34Z','steel')
        g.w('M24 35Q32 30 40 35',3.4)
        for x in (18,46):
            g.b(_round(x,38,13),'ruby',.85)
            g.b(_round(x,38,9),'ink',.58)
            g.f(f'M{x-6} 39Q{x-4} 32 {x+2} 32')
        g.slits(18,39,11)
        g.flare(13,27)
        return
    if k=='inkpen':
        g.b('M12 55L15 43L48 7L55 6L60 11L58 18L26 52Z','ruby')
        g.b('M12 55L15 43L26 52Z','steel',.6)
        g.b('M42 14L48 7L59 17L53 23Z','steel',.55)
        g.f('M18 43L42 17M23 46L46 21M15 45L14 51')
        g.w('M7 57H36Q48 56 52 48',1.96,'laser')
        g.slits(37,29,13,-48)
        g.flare(50,8)
        return
    if k=='news':
        g.b('M5 12L10 7H45L50 12V23H59V49L54 55H10L5 50Z','steel')
        g.b(_box(10,13,34,17,3),'ruby',.65)
        g.slits(27,21,14)
        g.s('M12 37H25M30 37H43M12 44H25M30 44H40M50 28V47L55 51',_INK,2.57)
        g.flare(15,8)
        return
    g.b('M9 8Q55 9 56 55H46Q44 20 9 18Z','steel')
    g.b('M9 26Q36 28 38 55H27Q26 38 9 36Z','ruby')
    g.gem(14,49,6.8,'ruby')
    g.slits(39,25,13,43)
    g.f('M12 11Q45 14 52 47M13 29Q30 33 34 50')
    g.flare(14,9)


@_subjects('server server-launch server-stop server-view server-terminal server-folder server-shield server-wave server-send server-receive')
def _server(g,k):
    is_stack = k == 'server'
    if not is_stack:
        g.parts.append('<g transform="translate(-2 2) scale(.86)">')
    for n,t in ((39,'ruby'),(22,'carbon'),(5,'steel')):
        g.b(_box(7,n,50,17,4),t,.89)
        g.gem(16,n+8.5,3.4,'teal' if n!=5 else 'ruby')
        if n==22:
            g.slits(32,n+8.5,14)
        else:
            g.s(''.join(f'M{x} {n+6}v5' for x in range(26,50,5)),_INK,2.13)
            g.f(f'M24 {n+13}H48',_ICE,.68)
        g.f(f'M10 {n+7}L13 {n+3}H35',_WHITE,.72)
    g.flare(21,6)
    if not is_stack:
        g.parts.append('</g>')
        _tool(g,k[7:])


@_subjects('route gateway tunnel route-map trace wave-send wave-receive switch tunnel-key tunnel-wave web-link')
def _routes(g,k):
    if k=='route':
        g.w('M12 49H40C59 49 59 30 40 30H23C5 30 5 13 23 13H53',4.5,'laser')
        g.w('M44 5L54 13L44 21',3.32)
        g.b(_round(14,49,10),'steel',.77)
        g.slits(14,49,12)
        g.flare(13,16)
        return
    if k=='route-map':
        g.b('M6 13L23 6L41 13L58 6V49L41 56L23 49L6 56Z','steel')
        g.b('M23 6L41 13V56L23 49Z','carbon',.65)
        g.w('M14 40L29 33L35 21L49 17',3.55,'laser')
        g.gem(14,40,4,'ruby')
        g.gem(49,17,4,'teal')
        g.slits(32,44,12,15)
        g.f('M10 16L20 11M44 16L55 11')
        g.flare(18,10)
        return
    if k=='trace':
        g.b(_round(32,31,26),'ink')
        g.f('M16 14L45 49M9 31H55M15 47L48 14M32 8V55',_SHELL,1.16,.8)
        g.w('M15 38L23 22L40 39L49 22',2.95,'laser')
        for x,y in ((15,38),(23,22),(40,39),(49,22)):
            g.gem(x,y,3.55,'steel')
        g.slits(32,12,13)
        g.flare(21,8)
        return
    if k in ('wave-send','wave-receive'):
        if k=='wave-receive':
            g.parts.append('<g transform="translate(64 0) scale(-1 1)">')
        g.b('M7 22H31V10L60 31L31 52V40H7Z')
        g.w('M8 32H14L18 26L22 37L27 30L32 32H39',2.8)
        g.f('M34 17L54 31L34 45')
        g.slits(42,31,11)
        g.flare(25,22)
        if k=='wave-receive':
            g.parts.append('</g>')
        return
    if k=='switch':
        g.b('M4 22L11 12H53L60 22V45L53 52H11L4 45Z','steel')
        g.b(_box(8,27,48,19,3),'carbon',.59)
        for x in range(11,54,11):
            g.b(_box(x,31,8,7,1),'ruby',.51)
            g.f(f'M{x+2} 42H{x+6}',_PINK,1.68)
        g.slits(32,19,15)
        g.flare(17,12)
        return
    if k=='web-link':
        g.b('M4 33L20 17Q32 6 42 18L35 25Q32 21 27 25L13 39Q9 47 18 48L28 38L35 45L24 55Q8 63 4 47Z')
        g.b('M60 30L44 46Q32 57 22 45L29 38Q32 42 37 38L51 24Q55 16 46 15L36 25L29 18L40 8Q56 0 60 16Z','steel',.85)
        g.w('M23 40L42 21',3.91,'laser')
        g.slits(47,10,11,-11)
        g.flare(16,23)
        return
    if k=='gateway':
        g.b('M7 54V12L23 5H45L55 11V52H44V17H20V54Z','steel')
        g.b('M8 12L33 6V56L8 50Z','ruby',.76)
        g.gem(24,35,3,'crystal')
        g.w('M37 32H57M48 24L57 32L48 40',3.51,'laser')
        g.slits(20,22,12,-11)
        g.flare(20,9)
        return
    g.b('M5 54V32C5 0 59 0 59 32V54H48V32C48 13 16 13 16 32V54Z','steel')
    g.b('M13 54V33C13 10 51 10 51 33V54H41V33C41 23 23 23 23 33V54Z','ruby',.7)
    g.f('M8 43V30Q10 14 30 12M56 32Q54 19 43 16')
    g.slits(32,13,14)
    g.flare(16,14)
    if k=='tunnel':
        g.w('M7 56H56M32 48V52M32 34V39',2.45)
    else:
        _tool(g,k.split('-')[1])


@_subjects('satellite cell-tower mesh-network antenna-check lane fiber optical radio-pad web-radar monitor-wave waveform')
def _communications(g,k):
    if k=='satellite':
        g.parts.append('<g transform="translate(2 2) scale(.935) rotate(-35 32 31)">')
        g.b('M4 20H18V43H4ZM46 20H60V43H46Z','azure')
        g.s('M11 22V41M53 22V41M6 31H16M48 31H58',_ICE,1.36)
        g.w('M18 31H46M32 8V16M32 47V54',2.54)
        g.b(_box(20,14,24,34,4),'ruby')
        g.slits(32,31,16)
        g.f('M24 19H40M24 42H40')
        g.flare(23,16)
        g.parts.append('</g>')
        return
    if k=='cell-tower':
        g.b('M22 57L30 23H34L42 57Z','steel')
        g.b(_round(32,20,8.6),'ruby')
        g.slits(32,20,11)
        g.w('M19 12Q11 20 19 28M13 6Q-1 20 13 34M45 12Q53 20 45 28M51 6Q65 20 51 34',2.92,'laser')
        g.w('M24 51L36 39M40 51L28 39',2.3)
        g.flare(27,13)
        return
    if k=='mesh-network':
        g.w('M32 12L10 47H54ZM10 47L32 33L54 47M32 12V33',3.51,'light')
        for x,y,t in ((32,12,'ruby'),(11,47,'ruby'),(53,47,'ruby'),(32,33,'steel')):
            g.b(_round(x,y,7.5),t,.8)
        g.slits(32,33,10)
        g.flare(30,6)
        return
    if k=='antenna-check':
        g.w('M6 21Q32-1 58 21M15 32Q30 16 47 30M23 41Q31 35 37 39',5,'laser')
        g.b(_round(31,50,7.7),'steel')
        g.slits(29,13,11)
        _tool(g,'check')
        g.flare(19,13)
        return
    if k=='fiber':
        g.b('M7 14L12 9H23V24H12L7 20ZM41 41H52L57 45V51L52 56H41Z','steel')
        g.w('M23 16H42C57 16 57 32 42 32H22C7 32 7 48 22 48H41',5.1,'laser')
        g.slits(15,17,11)
        g.f('M13 10H21M44 43H51')
        g.flare(13,10)
        return
    if k=='optical':
        g.b('M4 19L13 10H51L60 19L36 36V54H28V36Z','steel')
        g.b('M4 19H60L36 36V53H28V36Z','ruby',.69)
        g.f('M9 21L31 35V50M50 22L35 33')
        g.slits(32,15,14)
        g.flare(21,10)
        return
    if k=='lane':
        g.b('M21 7H43L60 55H4Z','carbon')
        g.w('M23 10L9 52M41 10L55 52',2.85,'laser')
        g.w('M32 11V15M32 22V28M32 36V43',2.6)
        g.slits(32,50,13)
        g.flare(23,10)
        return
    if k=='radio-pad':
        g.b(_box(5,9,53,43,6),'steel')
        g.b(_box(9,14,45,32,4),'ink',.58)
        g.w('M14 26Q32 10 49 26M20 33Q32 21 43 33M26 40Q32 34 37 40',3.1,'laser')
        g.slits(32,49,11)
        g.flare(14,10)
        return
    if k=='web-radar':
        g.b(_round(30,29,25),'ruby')
        for radius in (10,17):
            g.s(_round(30,29,radius),_SHELL,1.48)
        g.f('M5 29H55M30 5V53M13 12L47 46M13 46L47 12',_SHELL,.95)
        g.slits(30,29,12)
        _tool(g,'view')
        g.flare(18,8)
        return
    if k=='monitor-wave':
        g.b(_box(4,9,56,36,4),'steel')
        g.b(_box(8,13,48,28,3),'ink',.62)
        g.w('M12 28H21L26 18L33 38L40 22L45 28H52',2.72,'laser')
        g.b('M24 45H40L43 51H49L53 57H11L15 51H21Z','ruby')
        g.slits(32,52,12)
        g.flare(13,9)
        return
    g.b('M3 31H10V20H18V42H25V8H34V54H41V18H50V31H61V41H56V47H46V58H27V48H17V55H9V41H3Z','ruby')
    g.w('M6 35H14V26M14 32V46H22M29 15V54M46 22V42M51 35H58',1.88)
    g.slits(36,55,11)
    g.flare(29,9)


@_subjects('globe-view globe-scan globe-check globe-shield globe-list globe-terminal globe-send globe-receive globe-key globe-wave')
def _network_tools(g,k):
    g.b(_round(25,26,21),'ruby')
    g.w('M25 6C7 15 8 36 25 46C42 36 43 15 25 6Z',1.84)
    g.w('M7 20Q25 15 43 20M7 33Q25 38 43 33',1.88)
    g.f('M25 8V43M6 26H43',_ICE,.91)
    g.slits(25,26,12)
    g.flare(15,9)
    _tool(g,k.split('-')[1])


@_subjects('mail-launch mail-stop mail-send mail-view mail-shield mail-check mail-list')
def _mail_tool(g,k):
    g.b('M5 19L11 12H45L51 19V42L45 48H11L5 42Z','steel')
    g.b('M6 20L28 33L50 20V42L46 47H11L6 42Z','ruby',.63)
    g.b('M6 19L11 12H45L50 19L29 34H27Z','ruby',.75)
    g.f('M9 41L20 32M11 19L28 31L45 19',_ICE,1.16)
    g.slits(28,20,13)
    g.flare(18,12)
    _tool(g,k.split('-')[1])


@_subjects('pinpad token keyhole identity pinwheel imprint card badge tag lock-check lock-key lock-terminal')
def _authentication(g,k):
    if k=='token':
        g.b('M13 12H37L48 24V48L37 58H13L5 50V20Z','ruby')
        g.b('M35 14L45 4H58V19L47 29Z','steel',.78)
        g.s('M45 13L49 9M50 18L54 14',_INK,2.3)
        g.b(_round(25,34,12),'ink',.76)
        g.slits(25,34,14)
        g.f('M9 25V21L15 15H27M9 45L15 54H30')
        g.flare(19,13)
        return
    if k=='pinpad':
        g.b(_box(11,5,42,53,6),'steel')
        g.b(_box(15,10,34,14,3),'ink',.72)
        g.slits(32,17,15)
        for y in (28,37,46):
            for x in (17,28,39):
                g.b(_box(x,y,8,6,1),'ruby' if x==39 else 'carbon',.55)
        g.flare(20,6)
        return
    if k=='keyhole':
        g.b('M32 5C11 5 4 29 18 40L11 56H53L46 40C60 29 53 5 32 5Z','steel')
        g.b('M32 10C15 10 11 30 23 38L18 51H46L41 38C53 30 49 10 32 10Z','ruby',.68)
        g.b('M26 28A6 6 0 1 1 38 28L35 32L37 40H27L29 32Z','ink',.69)
        g.slits(32,46,12)
        g.f('M18 27Q20 14 30 14')
        g.flare(19,10)
        return
    if k=='pinwheel':
        for i in range(4):
            g.parts.append(f'<g transform="rotate({90*i} 32 31)">')
            g.b('M24 24L24 5H44L51 13H33V24Z','steel' if i%2 else 'ruby',.76)
            g.f('M27 18V8H38')
            g.parts.append('</g>')
        g.b(_round(32,31,10),'carbon')
        g.slits(32,31,13)
        g.flare(28,5)
        return
    if k=='imprint':
        g.w('M7 33C7-2 56-4 57 30M11 46C13 42 14 38 14 32C14 5 50 6 50 31Q50 42 54 47',3.1,'laser')
        g.w('M16 53Q22 44 22 30C22 16 42 15 42 30Q42 44 48 53M24 57Q30 45 30 30M35 32Q35 47 40 57',3.15)
        g.slits(32,10,13)
        g.flare(18,10)
        return
    if k=='card':
        g.b(_box(5,12,54,39,6),'ruby')
        g.b(_box(11,22,20,19,3),'amber',.65)
        g.s('M18 24V39M25 24V39M12 31H18M25 31H30',_INK,1.65)
        g.w('M37 29H52M37 36H48',2.35)
        g.slits(42,20,14)
        g.f('M10 44L14 48H45')
        g.flare(19,13)
        return
    if k in ('identity','badge'):
        g.b(_box(10,12,44,45,5),'steel')
        g.b(_box(14,17,36,35,4),'ink',.69)
        g.b(_box(20,5,24,14,3),'ruby')
        g.slits(32,12,13)
        if k=='identity':
            g.gem(32,29,7,'steel')
            g.b('M20 46C20 33 44 33 44 46Z','ruby',.65)
        else:
            g.b('M32 23L35 30L44 31L38 37L40 45L32 41L24 45L26 37L20 31L29 30Z','ruby',.67)
        g.flare(24,6)
        return
    if k=='tag':
        g.b('M5 36L34 7H51L58 14V31L29 59Z')
        g.gem(45,20,5,'ink')
        g.b('M11 36L29 18L46 35L28 53Z','steel',.58)
        g.slits(29,36,15,-45)
        g.f('M35 11H49L54 16V27')
        g.flare(40,7)
        return
    g.b('M12 25V18C12 0 42 0 42 18V25H34V18C34 9 20 9 20 18V25Z','steel')
    g.b(_box(6,21,42,32,6),'ruby')
    g.slits(22,36,15)
    g.f('M10 32V28L13 25H36M10 44L15 49H29')
    g.flare(16,10)
    _tool(g,k.split('-')[1])


@_subjects('files-view files-list files-restore files-edit files-stats files-check files-scan files-clock files-key')
def _files(g,k):
    g.b('M5 13L10 8H24L31 15H46L51 20V45L46 50H10L5 45Z','steel')
    g.b('M6 26L12 21H52L48 46L43 51H10L6 47Z','ruby',.8)
    g.slits(19,32,13)
    g.f('M11 25H40M9 40V44L12 48H28')
    g.flare(16,9)
    _tool(g,k.split('-')[1])


@_subjects('form-view form-list form-check form-edit form-stats form-clock form-import form-scan form-key form-terminal')
def _records(g,k):
    g.b('M8 10L13 5H33L47 19V48L42 54H13L8 49Z','steel')
    g.b('M33 6V15L37 19H46Z','ruby',.7)
    g.s('M15 23H37M15 30H31M15 37H26M15 44H22',_INK,2.63)
    g.slits(22,14,13)
    g.flare(15,6)
    _tool(g,k.split('-')[1])


@_subjects('shield-launch shield-stop shield-list shield-view shield-scan shield-terminal shield-wave shield-key')
def _badges(g,k):
    g.b('M26 5L48 13V28Q48 43 26 54Q5 43 5 28V13Z','steel')
    g.b('M26 11L43 17V28Q43 39 26 48Q10 39 10 28V17Z','ruby',.73)
    g.p('M26 12V47Q11 40 11 28V17Z',_INK,.3)
    g.slits(25,25,15)
    g.f('M13 19L26 14L39 19M13 32Q15 38 25 44')
    g.flare(20,8)
    _tool(g,k.split('-')[1])


@_subjects('keys-view keys-list keys-edit keys-wave keys-scan keys-check')
def _credentials(g,k):
    g.b('M7 45L23 28Q19 9 35 6Q50 4 52 18Q54 35 36 37L31 42H25V48H19V54H7Z','steel')
    g.b(_round(36,21,13),'ruby',.67)
    g.slits(36,21,14,-35)
    g.f('M11 49L26 33M25 18Q28 10 35 10')
    g.flare(31,10)
    _tool(g,k.split('-')[1])


@_subjects('grid grid-list grid-view grid-check grid-scan grid-stats grid-import')
def _matrix(g,k):
    g.b('M14 5H40L51 16V41L40 52H14L4 41V16Z','carbon')
    for y in (14,24,34):
        for x in (10,20,30,40):
            t='ruby' if (x+y)%3 else 'steel'
            g.b(_box(x,y,6,6,1.25),t,.43)
    g.slits(26,46,11)
    g.flare(18,6)
    if k!='grid':
        _tool(g,k.split('-')[1])


@_subjects('terminal-view terminal-key terminal-wave terminal-list terminal-shield terminal-send terminal-check')
def _console_tools(g,k):
    g.b(_box(4,9,49,39,5),'ruby')
    g.b(_box(8,15,41,28,3),'ink',.69)
    g.w('M14 22L22 29L14 36M26 36H32',2.86)
    g.slits(27,12,11)
    g.flare(15,9)
    _tool(g,k.split('-')[1])


@_subjects('duplex send-channel sealed-channel signal-path plug-cable plug-link adapter chip-channel data-bus switchboard')
def _data_link(g,k):
    if k=='duplex':
        g.b('M5 13H38V5L58 20L38 34V25H5Z','ruby')
        g.b('M59 38H26V30L6 45L26 59V50H59Z','steel')
        g.slits(22,19,14)
        g.f('M39 10L52 20L40 28M18 42L23 39M33 41H55')
        g.flare(13,14)
        return
    if k=='send-channel':
        g.b('M5 17L17 11L32 17L44 11L58 17V36L46 43L32 36L17 43L5 36Z','carbon')
        for x,y,col in ((6,12,'ruby'),(23,22,'steel'),(40,12,'ruby')):
            g.b(_box(x,y,16,17,3),col,.8)
            g.f(f'M{x+3} {y+8}v-4h7')
        g.w('M9 51H52L47 46M52 51L47 56',3.58,'laser')
        g.slits(31,30,11)
        g.flare(13,13)
        return
    if k=='sealed-channel':
        g.w('M5 31H59M10 25L5 31L10 37M54 25L59 31L54 37',3.24,'light')
        g.b('M19 24V17Q19 5 32 5Q45 5 45 17V24H38V18Q38 12 32 12Q26 12 26 18V24Z','steel')
        g.b(_box(15,21,34,27,5))
        g.slits(32,34,16)
        g.w('M23 55H41',2.51,'laser')
        g.flare(26,8)
        return
    if k=='signal-path':
        g.w('M5 41H14L20 18L28 48L37 15L44 41H58',4.12,'laser')
        g.b(_round(12,41,8.6),'steel',.74)
        g.b(_round(51,41,8.6),'steel',.74)
        g.slits(51,41,11)
        g.gem(12,41,3.7,'ruby')
        g.flare(36,17)
        return
    if k in ('plug-cable','plug-link'):
        g.b('M15 8H49V22L44 27H20L15 22Z','steel')
        g.s('M22 11V19M29 11V19M36 11V19M43 11V19',_INK,2.7)
        g.b('M10 23H54V37L44 48H20L10 37Z','ruby')
        g.slits(32,34,15)
        if k=='plug-cable':
            g.w('M32 46V56H52',4.1)
        else:
            g.w('M7 12V21M57 12V21M19 55H45',3.1,'laser')
        g.f('M14 27H50M15 35L22 44H42L49 35')
        g.flare(21,9)
        return
    if k=='adapter':
        g.b('M7 15L14 8H50L57 15V44L50 51H14L7 44Z','steel')
        g.b('M12 18L18 13H46L52 18V39L46 45H18L12 39Z','ink',.62)
        for x in range(18,50,7):
            g.gem(x,24,2.62)
            if x<44:
                g.gem(x+3,33,2.53,'crystal')
        g.b(_box(21,45,22,11,3),'ruby',.73)
        g.slits(32,50,13)
        g.flare(17,8)
        return
    if k=='chip-channel':
        g.w('M5 17H17L26 24M5 45H17L26 38M59 17H47L38 24M59 45H47L38 38',2.9,'laser')
        g.b(_box(17,16,30,30,5),'steel')
        g.b(_box(21,20,22,22,4),'ruby',.62)
        g.slits(32,31,14)
        for x,y in ((8,17),(8,45),(56,17),(56,45)):
            g.gem(x,y,4.5,'steel')
        g.flare(22,17)
        return
    if k=='data-bus':
        g.b('M5 19L14 10H50L59 19L51 26H13Z','steel')
        g.b('M5 31L13 24H51L59 31L51 38H13Z','ruby')
        g.b('M5 43L13 36H51L59 43L50 52H14Z','carbon')
        g.slits(32,43,14)
        g.f('M15 15H48M14 31H49')
        g.flare(19,11)
        return
    g.b(_box(5,8,54,47,5),'carbon')
    for x1,x2,y,col in ((14,35,18,'ruby'),(26,50,30,'steel'),(14,38,42,'ruby')):
        g.w(f'M{x1} {y}H{x2}',3.56,'laser' if col=='ruby' else 'light')
        g.gem(x1,y,4.55,col)
        g.gem(x2,y,4.55,col)
    g.slits(47,18,10)
    g.flare(20,9)


@_subjects('reticle sonar probe beacon crosshair mesh-eye signals spectrum-view radar-tower network-map hive sieve')
def _observatory(g,k):
    if k=='reticle':
        g.b(_round(32,31,19)+_round(32,31,12),'steel')
        g.w('M5 22V6H21M43 6H59V22M5 40V56H21M43 56H59V40',3.2,'laser')
        g.slits(32,31,15)
        g.flare(23,14)
        return
    if k=='sonar':
        g.b(_round(32,31,26),'carbon')
        g.b(_round(32,31,21),'ink',.63)
        g.w('M20 18Q32 9 44 18M20 44Q32 53 44 44M24 23Q32 18 40 23M24 39Q32 44 40 39',2.1,'laser')
        g.w('M17 23Q12 31 17 39M47 23Q52 31 47 39',2.1,'light')
        g.slits(32,31,13)
        g.flare(17,10)
        return
    if k=='probe':
        g.b('M8 46L32 22L43 33L19 57L8 57Z','steel')
        g.b('M26 19L39 6L49 16L57 24L44 37Z','ruby')
        g.s('M36 26L47 15',_INK,3.2)
        g.w('M16 11V19M9 15H22M48 44V56M42 50H54',2.4)
        g.slits(21,43,14,-46)
        g.f('M32 20L39 11L51 24')
        g.flare(33,14)
        return
    if k=='beacon':
        g.b('M13 45L16 23C18 6 46 6 48 23L51 45Z','ruby')
        g.b('M7 47L12 42H52L57 47V55H7Z','steel')
        g.w('M19 26L27 18M5 19L10 22M59 19L54 22M32 5V8',2.93)
        g.slits(32,49,14)
        g.f('M17 35V38H47M44 29L42 21')
        g.flare(24,14)
        return
    if k=='crosshair':
        g.b(_round(28,28,22)+_round(28,28,15),'ruby')
        g.w('M28 5V14M5 28H14M28 42V51M42 28H51',3.82)
        g.slits(28,28,12)
        _tool(g,'wave')
        g.flare(15,10)
        return
    if k=='mesh-eye':
        g.b('M4 25L17 10H47L60 25V36L47 52H17L4 36Z','steel')
        g.b('M9 31Q32 1 55 31Q32 60 9 31Z','ruby',.76)
        g.b(_round(32,31,11),'ink',.72)
        g.slits(32,31,13)
        g.f('M11 23L19 14H45L53 23M11 39L19 48H45L53 39')
        g.flare(20,10)
        return
    if k=='signals':
        g.b('M4 35L13 29V51L4 55ZM19 22L29 16V48L19 51ZM35 15L45 9V45L35 48Z','ruby')
        g.b('M51 9L60 5V41L51 44Z','steel')
        g.slits(40,26,13,-90)
        g.f('M8 37V50M23 26V43M38 19V38M55 14V39')
        g.flare(40,14)
        return
    if k=='spectrum-view':
        g.b(_round(27,26,22),'carbon')
        g.w('M12 26H19L23 14L29 37L35 21L40 26',2.56,'laser')
        g.slits(23,41,12)
        _tool(g,'view')
        g.flare(16,8)
        return
    if k=='radar-tower':
        g.b('M15 51L25 37H39L49 51V56H15Z','steel')
        g.b('M5 15L59 15L54 22Q48 43 32 43Q16 43 10 22Z','ruby')
        g.w('M32 27V8',2.6)
        g.gem(32,9,4,'ruby')
        g.slits(32,34,13)
        g.f('M10 19H28M36 19H54M16 25Q19 34 26 37')
        g.flare(16,15)
        return
    if k=='network-map':
        g.w('M15 15H49V48H15ZM15 15L49 48M49 15L15 48',2.82)
        for x,y,t in ((15,15,'ruby'),(49,15,'steel'),(15,48,'steel'),(49,48,'ruby')):
            g.b(_round(x,y,8),t,.76)
        g.b(_round(32,31,9),'carbon',.81)
        g.slits(32,31,11)
        g.flare(13,8)
        return
    if k=='hive':
        for x,y,t in ((19,18,'ruby'),(45,18,'steel'),(19,45,'steel'),(45,45,'ruby')):
            g.b(f'M{x} {y-13}l11 6v13l-11 6-11-6v-13Z',t,.78)
            g.f(f'M{x-8} {y-5}l8-5 8 5')
        g.b(_round(32,31,10),'ink',.76)
        g.slits(32,31,12)
        g.flare(16,9)
        return
    g.b('M5 9H59V18L38 37V52L26 58V37L5 18Z','steel')
    g.b('M6 14H58V19L40 35H24L6 19Z','ruby',.62)
    for x in range(15,55,8):
        g.gem(x,19,1.9,'ink')
    g.slits(32,29,12)
    g.f('M28 38V52L34 49')
    g.flare(18,9)


@_subjects('panel gear-panel tuning dock-view portrait portrait-stack sea-drive partition-rings image-crop debug-controls report')
def _workspace(g,k):
    if k=='panel':
        g.b(_box(4,9,56,45,5),'steel')
        g.b(_box(8,13,48,37,3),'ink',.67)
        g.b(_box(9,14,46,9,2),'ruby',.49)
        for x,y,t in ((14,28,'ruby'),(31,28,'steel'),(14,38,'steel'),(31,38,'ruby')):
            g.p(_box(x,y,13,6,1),t)
        g.slits(31,18,11)
        g.flare(11,10)
        return
    if k=='gear-panel':
        g.b(_box(5,8,46,37,5),'steel')
        g.b(_box(9,13,38,27,3),'carbon',.66)
        g.w('M14 21H40M14 29H26',2.52)
        g.gem(24,21,4.2)
        g.gem(19,29,4.2)
        g.b(_star(43,42,17,8,4),'ruby',.79)
        g.b(_round(43,42,9),'ink',.64)
        g.slits(43,42,12)
        g.flare(13,8)
        return
    if k=='tuning':
        g.b(_round(32,31,26),'steel')
        g.b(_round(32,31,21),'carbon',.81)
        for a in range(-225,51,22):
            g.s('M'+_xy(32,31,15,a)+'L'+_xy(32,31,19,a),_PINK,1.35)
        g.b(_round(32,31,12),'ruby',.74)
        g.w('M32 31L39 21',2.89)
        g.slits(32,49,13)
        g.flare(15,11)
        return
    if k=='dock-view':
        g.b(_box(5,7,54,42,5),'steel')
        g.b(_box(9,11,46,32,3),'ink',.64)
        g.p('M11 38L23 19L31 26L42 15L54 38Z','ruby')
        g.b('M8 44H56L59 54L55 57H9L5 54Z','carbon',.8)
        for x in (12,21,30,39,48):
            g.p(_box(x,47,6,6,1),'ruby' if x in (12,30) else 'steel')
        g.slits(32,17,12)
        g.flare(15,7)
        return
    if k=='portrait':
        g.b(_box(6,10,52,42,6),'ruby')
        g.b(_box(10,14,44,34,4),'ink',.66)
        g.gem(22,25,6,'crystal')
        g.b('M13 42Q13 32 22 32Q31 32 31 42Z','steel',.69)
        g.w('M36 23H48M36 30H46',2.1)
        g.slits(42,40,11)
        g.flare(16,11)
        return
    if k=='portrait-stack':
        g.b('M4 14L38 5L52 46L16 56Z','steel')
        g.b('M20 10L59 17L51 58L12 51Z','ruby',.84)
        g.gem(36,27,7,'steel')
        g.b('M23 43Q27 30 37 36Q46 37 46 48Z','ink',.74)
        g.slits(35,48,12,11)
        g.flare(23,11)
        return
    if k=='sea-drive':
        g.b('M16 45C1 45 0 27 11 23C11 6 37 4 42 17C52 14 61 21 58 30Q62 45 47 45Z','azure')
        g.b('M7 38H57V50L51 56H13L7 50Z','steel')
        g.w('M11 31Q20 24 30 30Q42 36 53 28',3.12,'laser')
        g.slits(23,47,15)
        g.gem(45,47,3)
        g.flare(17,15)
        return
    if k=='partition-rings':
        g.b(_round(32,31,26),'carbon')
        for start,end,t in ((-82,20,'ruby'),(28,108,'steel'),(116,193,'azure'),(201,270,'ruby')):
            g.b('M'+_xy(32,31,24,start)+'A24 24 0 0 1 '+_xy(32,31,24,end)+'L'+
                _xy(32,31,12,end)+'A12 12 0 0 0 '+_xy(32,31,12,start)+'Z',t,.61)
        g.slits(32,31,14)
        g.flare(16,13)
        return
    if k=='image-crop':
        g.b('M10 4H18V46H59V54H10Z','steel')
        g.b('M5 10H53V59H45V18H5Z','ruby')
        g.b('M22 22H41V42H22Z','carbon',.51)
        g.p('M23 40L30 31L34 35L38 28L40 40Z','ruby')
        g.gem(26,26,2.4,'amber')
        g.slits(31,14,12)
        g.flare(20,11)
        return
    if k=='debug-controls':
        g.b(_star(25,27,21,8,5.2),'steel')
        g.b(_round(25,27,13),'ruby',.62)
        g.slits(25,27,15)
        _tool(g,'terminal')
        g.flare(16,15)
        return
    g.b('M28 8L36 8L60 49L56 55H8L4 49Z','ruby')
    g.b('M32 15L52 49H12Z','ink',.69)
    g.w('M32 26V36',3.68)
    g.gem(32,43,2.15,'crystal')
    g.slits(32,52,11)
    g.flare(26,15)


@_subjects('archive-search packet-view data-cluster drive-shift photo-restore drive-inspect server-glass')
def _utilities_secondary(g,k):
    if k=='archive-search':
        g.b(_box(7,11,39,40,5),'ruby')
        g.b(_box(4,8,46,13,3),'steel',.77)
        g.slits(25,14,13)
        g.f('M11 25V45H27M13 27H27')
        _tool(g,'view')
        g.flare(13,9)
        return
    if k=='packet-view':
        g.b('M4 16L24 6L44 16V38L24 49L4 38Z','ruby')
        g.b('M4 16L24 6L44 16L24 26Z','steel',.63)
        g.b('M24 26L44 16V38L24 49Z','carbon',.51)
        g.slits(14,32,12,23)
        _tool(g,'view')
        g.flare(17,11)
        return
    if k=='data-cluster':
        g.b('M6 14L16 5H37L47 14V37L37 46H16L6 37Z','ink')
        for x,y,t in ((12,12,'steel'),(27,12,'ruby'),(12,27,'ruby'),(27,27,'steel')):
            g.b(_box(x,y,12,12,3),t,.65)
        g.slits(18,18,9)
        _tool(g,'stats')
        g.flare(15,7)
        return
    if k=='drive-shift':
        g.b('M8 24L16 9H48L56 24V40L48 48H16L8 40Z','steel')
        g.b('M10 24H54V40L48 46H16L10 40Z','carbon',.64)
        g.w('M17 31H36M17 38H27',2.3)
        g.slits(32,17,13)
        _tool(g,'restore')
        g.flare(21,10)
        return
    if k=='photo-restore':
        g.b(_box(5,9,45,36,4),'ruby')
        g.b(_box(9,13,37,27,3),'carbon',.65)
        g.p('M10 38L18 26L24 32L34 20L45 36V39H10Z','steel')
        g.gem(18,20,3.5,'amber')
        g.slits(23,43,10)
        _tool(g,'restore')
        g.flare(15,10)
        return
    if k=='drive-inspect':
        g.b('M13 10H43L51 30V46L46 51H9L5 46V30Z','steel')
        g.b('M6 30H50V46L46 50H9L6 46Z','ruby',.65)
        g.slits(25,20,14)
        g.w('M13 39H25',2.12)
        _tool(g,'scan')
        g.flare(16,11)
        return
    g.b(_box(7,7,50,49,5),'ruby')
    g.b(_box(11,11,42,41,3),'carbon',.61)
    for y in (17,28,39):
        g.gem(18,y,2.8,'teal' if y==28 else 'ruby')
        g.w(f'M26 {y}H43',2.36)
    g.slits(35,48,13)
    g.flare(13,8)


@_subjects('magnets atom capsule filter-leaf binder pencil-case vault-dial viewfinder stack-chart vector-shift')
def _equipment(g,k):
    if k=='magnets':
        g.b('M7 11H22V34C22 47 42 47 42 34V11H57V34C57 66 7 66 7 34Z','ruby')
        g.b('M7 8H22V22H7ZM42 8H57V22H42Z','steel',.71)
        g.slits(32,50,15)
        g.f('M11 27V34Q11 45 22 51M53 27V34Q53 45 42 51')
        g.flare(13,9)
        return
    if k=='atom':
        for n in range(0,180,60):
            g.parts.append(f'<g transform="rotate({n} 32 31)">')
            g.w('M32 5C49 5 49 57 32 57C15 57 15 5 32 5Z',2.36,'light' if n else 'laser')
            g.parts.append('</g>')
        g.b(_round(32,31,10),'ruby')
        g.slits(32,31,12)
        g.gem(15,15,4.1,'teal')
        g.flare(30,6)
        return
    if k=='capsule':
        g.b('M10 32L33 9C47-5 69 17 55 31L32 54C18 68-4 46 10 32Z','ruby')
        g.b('M10 32L22 20L44 42L32 54C18 68-4 46 10 32Z','steel',.64)
        g.slits(42,22,14,-44)
        g.f('M10 43Q10 37 21 28M29 18L37 10L42 9')
        g.flare(40,10)
        return
    if k=='filter-leaf':
        g.b('M9 46C2 20 20 8 57 6Q58 47 20 51Z','ruby')
        g.b('M7 57L5 51L46 17L26 43Z','steel',.69)
        g.f('M13 30Q21 15 39 12M28 46Q46 43 52 23')
        g.slits(23,27,12,-33)
        g.flare(24,16)
        return
    if k=='binder':
        g.b('M9 9L15 4H48L54 10V52L48 58H15L9 52Z','ruby')
        g.b('M16 8H26V54H16Z','steel',.62)
        for y in (16,30,44):
            g.gem(21,y,2.9,'ink')
        g.w('M31 16H47M31 23H44M31 30H46',2.24)
        g.slits(39,45,14)
        g.flare(30,5)
        return
    if k=='pencil-case':
        g.b('M12 39V13L18 4L24 13V39ZM28 39V18L34 9L40 18V39ZM44 39V19L50 10L56 19V39Z','steel')
        g.b('M6 28L57 28L52 54L47 58H16L11 54Z')
        g.slits(31,43,17)
        g.f('M12 32H52L49 51M18 14V24M34 19V25M50 20V25')
        g.flare(16,29)
        return
    if k=='vault-dial':
        g.b(_round(32,31,27),'carbon')
        g.b(_round(32,31,23)+_round(32,31,17),'ruby',.77)
        for a in range(0,360,20):
            g.f('M'+_xy(32,31,18,a)+'L'+_xy(32,31,22,a),_ICE,.94)
        g.b(_round(32,31,14),'steel',.61)
        g.w('M32 19V25',2.71,'laser')
        g.slits(32,34,15)
        g.flare(16,14)
        return
    if k=='viewfinder':
        g.w('M6 19V7H19M45 7H58V19M6 43V55H19M45 55H58V43',3.2,'light')
        g.b('M7 31Q32 0 57 31Q32 62 7 31Z','ruby')
        g.b(_round(32,31,12),'carbon',.66)
        g.slits(32,31,14)
        g.flare(25,18)
        return
    if k=='stack-chart':
        g.b(_box(7,6,50,51,5),'carbon')
        for x,y,t in ((13,13,'ruby'),(13,24,'steel'),(13,35,'ruby')):
            w={13:25,24:36,35:18}[y]
            g.b(_box(x,y,w,7,2),t,.52)
        g.slits(40,48,13)
        g.flare(18,7)
        return
    g.b('M7 47L31 8L57 47Z','steel')
    g.b('M16 42L31 18L48 42Z','ruby',.62)
    for x,y in ((9,47),(31,10),(55,47)):
        g.b(_box(x-5,y-5,10,10,2),'carbon',.72)
    g.slits(32,35,13)
    g.f('M12 40L25 19M36 19L49 40')
    g.flare(26,17)


@_subjects('remote-chat remote-wide workstation distribution timer-digits hardware settings-orbit package-build')
def _workstations(g,k):
    if k in ('remote-chat','remote-wide','workstation'):
        g.b(_box(5,7,54,37,5),'steel')
        g.b(_box(9,11,46,28,3),'ink',.64)
        if k=='remote-chat':
            g.b('M16 16H48V30H32L24 36V30H16Z','ruby',.68)
            g.slits(32,23,14)
        elif k=='remote-wide':
            g.w('M15 18H25M15 18V28M49 33H39M49 33V23M15 18L26 29M49 33L38 22',2.54,'laser')
            g.slits(32,41,11)
        else:
            g.w('M16 18L24 25L16 32M30 32H41',2.94)
            g.slits(41,18,12)
        g.b('M6 47H58L61 54L56 57H8L3 54Z','ruby',.7)
        g.f('M11 51H22M27 51H36M41 51H52')
        g.flare(15,8)
        return
    if k=='distribution':
        g.b('M32 5L49 16V37L32 48L15 37V16Z','ruby')
        g.b('M15 16L32 5L49 16L32 27Z','steel',.57)
        g.slits(32,17,13)
        g.w('M32 33V52M8 31V52H56V31',3.12)
        g.gem(8,30,4)
        g.gem(56,30,4)
        g.gem(32,52,4)
        g.flare(22,13)
        return
    if k=='timer-digits':
        g.b(_box(5,10,54,42,5),'ruby')
        g.b(_box(10,16,44,28,3),'ink',.67)
        g.w('M15 24L19 20H24V39H16V29H24M39 20H48V29H40V39H48',2.44)
        g.gem(32,25,1.95)
        g.gem(32,34,1.95)
        g.slits(32,48,13)
        g.flare(18,10)
        return
    if k=='hardware':
        g.b('M8 14L16 6H48L56 14V49L48 57H16L8 49Z','carbon')
        g.b(_box(15,12,34,37,4),'ruby',.7)
        g.b(_box(21,19,22,22,3),'ink',.65)
        g.slits(32,30,13)
        g.f('M17 47H48M16 16H48')
        g.flare(21,8)
        return
    if k=='settings-orbit':
        g.b(_star(32,31,27,8,5),'ruby')
        g.b(_round(32,31,18),'steel')
        g.b(_round(32,31,12),'carbon',.64)
        g.slits(32,31,15)
        g.f('M15 27Q18 15 30 14M48 35Q45 47 35 48')
        g.flare(20,17)
        return
    g.b('M5 17L26 6L48 17V41L26 52L5 41Z','ruby')
    g.b('M5 17L26 6L48 17L26 28Z','steel',.67)
    g.b('M26 28L48 17V41L26 52Z','carbon',.63)
    g.slits(26,17,12)
    g.b(_star(45,43,15,8,3.8),'steel',.76)
    g.gem(45,43,6)
    g.flare(21,9)


# Standard public icon aliases. Keep local launcher overrides outside the library.
ALIASES = {
    'settings': 'org.gnome.Settings org.kde.systemsettings gnome-control-center systemsettings systemsettings5 systemsettings6 preferences-system settings-root-category kdesystemsettings applications-system system-preferences kcm_landingpage xfce4-settings-manager org.xfce.settings.manager',
    'dials': 'org.gnome.tweaks gnome-tweaks gnome-tweak-tool tweak-tool tweaks kde-config kcm_qtquicksettings xfwm4-tweaks',
    'mixer': 'pavucontrol kmix org.kde.kmix alsamixer org.gnome.VolumeControl multimedia-volume-control easyeffects com.github.wwmm.easyeffects',
    'console': 'org.gnome.Ptyxis ptyxis com.mitchellh.ghostty io.github.ghostty ghostty xterm xterm-color x-terminal-emulator x-terminal xfce4-terminal org.xfce.terminal org.xfce.terminalemulator foot rxvt-unicode urxvt xterm-wrapper terminal-emulator',
    'terminal-tabs': 'yakuake org.kde.yakuake org.kde.qmlkonsole qmlkonsole guake kitty org.kde.konsoleprofile',
    'terminal-split': 'tilix com.gexperts.Tilix terminator zellij tmux screen',
    'wave-shell': 'com.rioterm.Rio rio alacritty org.alacritty.Alacritty Alacritty',
    'double-shell': 'org.wezfurlong.wezterm wezterm warp-terminal dev.warp.Warp tabby',
    'retro-shell': 're.sonny.Retro cool-retro-term retroterm',
    'root-shell': 'utilities-root-terminal root-terminal su-to-root x-terminal-emulator-root',
    'shell-script': 'pwsh powershell powershell-preview shell-script bash zsh fish ksh shell',
    'shell-python': 'bpython org.bpython-interpreter.bpython python python2 python3 pythonbackend ipython idle idle3 jupyter-notebook',
    'brace': 'codeblocks code-blocks visual-studio vscodium-insiders emacs org.gnu.Emacs qt-creator bluefish atom io.atom.Atom brackets io.brackets.Brackets devhelp org.gnome.Devhelp',
    'editor': 'mousepad org.xfce.mousepad xed pluma leafpad nota org.kde.nota xfce-text-editor text-editor',
    'nib': 'vim gvim neovim nvim io.neovim.nvim org.neovim.nvim org.gnome.gVim helix sublime-text com.sublimetext.Three',
    'code-editor': 'intellij idea jetbrains-idea pycharm jetbrains-pycharm webstorm jetbrains-webstorm com.jetbrains.IntelliJ-IDEA-Community com.jetbrains.PyCharm-Community',
    'volume': 'gnome-disks org.gnome.DiskUtility org.gnome.DiskUtility.Devel gnome-disk-utility gnome-disk-image-mounter gnome-disk-image-writer disks kcm_disks',
    'archive': 'org.gnome.FileRoller org.gnome.FileRoller.Devel file-roller engrampa utilities-file-archiver',
    'package': 'synaptic software-properties-gtk apper muon octopi gdebi packagekit gnome-software-local-file-packagekit snap-store_packagekit-session-installer yast-sw_single',
    'store': 'deepin-app-store dde-store snapdiscover discover muondiscover',
    'orbit': 'yandex-browser qupzilla falkon org.kde.falkon rekonq konqbrowser',
    'northstar': 'konqueror org.kde.konqueror vivaldi vivaldi-stable com.vivaldi.Vivaldi opera opera-stable',
    'incognito': 'tor-browser torbrowser torbrowser-launcher org.torproject.torbrowser org.torproject.torbrowser-launcher mullvad-browser',
    'surf': 'microsoft-edge microsoft-edge-stable microsoft-edge-beta com.microsoft.Edge',
    'map': 'org.gnome.Maps gnome-maps maps puremaps google-maps-geo-handler openstreetmap-geo-handler wheelmap-geo-handler cartes-geo-handler kgeography org.kde.kgeography qgis org.qgis.qgis',
    'globe': 'internet-web-browser default-browser web-browser webbrowser webengine org.xfce.webbrowser www',
    'relay': 'im.riot.Riot im.vector element org.kde.neochat slack com.slack.Slack gajim org.gajim.Gajim pidgin konversation org.kde.konversation quassel hexchat xchat kopete viber com.viber.Viber vesktop dev.vencord.Vesktop',
    'chat': 'chatgpt ChatGPT com.openai.ChatGPT org.openai.chatgpt openai chatgpt-desktop',
    'luminary': 'proton-lumo-ai proton-lumo-ai_proton-lumo-ai lumo',
    'nova': 'claude claude-desktop com.anthropic.Claude',
    'twin': 'gemini gemini-desktop gemini-desktop_gemini-desktop gemini-cli',
    'camera': 'org.gnome.Snapshot snapshot org.gnome.Cheese cheese kamoso org.kde.kamoso kcm_kamera guvcview',
    'screenshot': 'spectacle org.kde.spectacle flameshot org.flameshot.Flameshot ksnapshot ksnip org.kde.ksnip xfce4-screenshooter org.xfce.screenshooter org.buddiesofbudgie.BudgieScreenshot accessories-screenshot accessories-screenshot-tool gnome-screenshot shutter',
    'film': 'org.gnome.Showtime showtime org.gnome.Totem totem handbrake fr.handbrake.ghb',
    'cinema': 'mpv io.mpv.Mpv smplayer info.smplayer.SMPlayer haruna org.kde.haruna bomi xine kaffeine kmplayer minitube org.tordini.flavio.Minitube smtube dragonplayer org.kde.dragonplayer',
    'recorder': 'vokoscreen vokoscreenNG recordmydesktop simplescreenrecorder org.gnome.SoundRecorder',
    'player': 'spotify com.spotify.Client spotify-client rhythmbox org.gnome.Rhythmbox elisa org.kde.elisa amarok org.kde.amarok juk org.kde.juk clementine application-x-clementine audacious',
    'radio': 'goodvibes io.gitlab.Goodvibes gpodder org.gpodder.gpodder shortwave de.haeckerfelix.Shortwave',
    'music': 'gnome-music org.gnome.Music lollypop vvave org.kde.vvave cantata babe Cynthiune rosegarden com.rosegardenmusic.rosegarden',
    'headphones': 'mixxx ardour org.ardour.Ardour kwave org.kde.kwave qtractor lmms',
    'checklist': 'org.gnome.Todo gnome-todo org.gnome.Endeavour zanshin planner korg-todo org.kde.zanshin',
    'address': 'org.gnome.Contacts gnome-contacts office-address-book kaddressbook org.kde.kaddressbook org.kde.merkuro.contact',
    'post': 'internet-mail claws-mail org.claws_mail.Claws-Mail kmail org.kde.kmail org.kde.merkuro.mail kube-mail org.xfce.mailreader GNUMail',
    'sealed': 'me.proton.Mail ch.protonmail.protonmail-desktop protonmail-desktop proton-mail protonmail proton-mail-bridge',
    'note': 'affiche knotes org.kde.knotes buho xpad qownnotes sticky-notes',
    'journal': 'cherrytree com.giuspen.cherrytree joplin net.cozic.joplin_desktop obsidian md.obsidian.Obsidian logseq org.gnome.Notes',
    'pdf': 'org.gnome.Papers org.gnome.Papers-previewer org.gnome.Evince evince papers acroread masterpdfeditor net.codeindustry.MasterPDFEditor graphics-viewer-document zathura',
    'book': 'calibre calibre-ebook-edit',
    'cloud-sync': 'com.dropbox.Client dropbox nextcloud com.nextcloud.desktopclient.nextcloud owncloud syncthing syncthing-gtk kaccounts-nextcloud kaccounts-owncloud rclone-browser bittorrent-sync',
    'flight': 'send-anywhere sendto org.buddiesofbudgie.sendto',
    'cloud-safe': 'proton-drive protondrive me.proton.Drive',
    'weather': 'org.gnome.Weather gnome-weather weather',
    'sensors': 'org.gnome.SystemMonitor org.gnome.SystemMonitor.Devel gnome-system-monitor gnome-system-monitor-kde utilities-system-monitor plasma-systemmonitor org.kde.plasma-systemmonitor ksysguard org.kde.ksysguard xfce4-taskmanager',
    'pulse': 'org.gnome.Resources net.nokyan.Resources resources',
    'cpu': 'hwinfo hwloc lstopo hardinfo hardinfo2 kinfocenter org.kde.kinfocenter',
    'firmware': 'org.gnome.Firmware org.freedesktop.fwupd gnome-firmware gnome-software-local-file-fwupd fwupd',
    'graph': 'baobab-usage org.gnome.Usage labplot kchart massif-visualizer org.kde.massif-visualizer',
    'chip-boost': 'org.rnd2.cpupower_gui cpupower-gui cpupower cpu-x',
    'partition': 'gparted gpartedbin org.gnome.GParted',
    'sectors': 'org.gnome.baobab baobab filelight org.kde.filelight qdirstat',
    'fan': 'thinkpad-fan-control fancontrol fancontrol-gui coolercontrol',
    'battery': 'org.gnome.PowerStats gnome-power-statistics utilities-energy-monitor powertop',
    'flash': 'kcm_bolt kcm_mobile_power kcm_powerdevilprofilesconfig',
    'plug-in': 'com.mattjakeman.ExtensionManager extension-manager gnome-shell-extension-prefs',
    'extensions': 'org.gnome.Extensions org.gnome.Extensions.Devel org.gnome.Shell.Extensions gnome-extensions gnome-shell-extension-tool',
    'bug': 'apport-gtk bug-buddy bugs',
    'bug-search': 'gdbgui lldb edb ghidra rizin',
    'tools': 'system-run meson kde-builder kdesrc-build jetbrains-toolbox',
    'network': 'preferences-system-network preferences-system-network-connection network-manager nm-connection-editor nm-applet kcm_networkmanagement kcm_netpref',
    'antenna': 'ModemManager nm-wwan-tower kcm_cellular_network',
    'wifi': 'kcm_mobile_hotspot hotspot wireless-tools wifi',
    'tether': 'kdeconnect org.kde.kdeconnect kdeconnect-app kdeconnectindicator kdeconnectindicatordark org.kde.kdeconnect.app org.kde.kdeconnect.sms org.kde.kdeconnect.handler org.kde.kdeconnect.nonplasma android-file-transfer',
    'display': 'network.cycles.wdisplays wdisplays arandr lxrandr kcm_kscreen org.xfce.settings.display',
    'remote': 'FreeRDP krdc org.kde.krdc remmina org.remmina.Remmina remote-desktop',
    'connector': 'org.gnome.Connections gnome-connections anydesk com.anydesk.Anydesk rustdesk com.rustdesk.RustDesk teamviewer',
    'printer': 'printer system-config-printer print-manager',
    'keyboard': 'input-keyboard ibus ibus-setup ibus-engine ibus-keyboard im-config org.freedesktop.IBus.Setup kcm_keyboard kcm_virtualkeyboard org.xfce.settings.keyboard',
    'mouse': 'kcm_mouse kcm_touchpad org.xfce.settings.mouse kcm_tablet',
    'cursor': 'preferences-desktop-cursors kcm_cursortheme org.scarletprotocol.pointer',
    'directory': 'pcmanfm pcmanfm-qt nemo thunar org.xfce.thunar org.xfce.filemanager GWorkspace krusader_user krusader_root',
    'desktop': 'com.github.spheras.desktopfolder desktopfolder org.xfce.xfdesktop',
    'search': 'kfind org.kde.kfind catfish org.xfce.Catfish gnome-search-tool kcm_plasmasearch',
    'scan': 'scanner org.gnome.SimpleScan simple-scan skanlite org.kde.skanlite skanpage org.kde.skanpage xsane',
    'gallery': 'org.gabmus.hydrapaper hydrapaper digikam org.kde.digikam kphotoalbum showfoto darktable org.darktable.Darktable kcm_wallpaper',
    'theme': 'preferences-desktop-theme kcolorchooser org.kde.kcolorchooser org.kde.kcolorschemeeditor kcm_colors kcm_desktoptheme kcm_lookandfeel org.xfce.settings.appearance org.xfce.settings.color',
    'layers': 'org.scarletprotocol.iconstudio org.kde.iconexplorer org.kde.Ikona kcm_icons cuttlefish',
    'window': 'preferences-system-windows org.scarletprotocol.windowstudio kcm_kwindecoration kcm_kwinrules kcm_kwinoptions kcm_kwin_effects kcm_kwin_effects_x11 org.xfce.xfwm4',
    'pointer-studio': 'nanook-effects-settings',
    'lock': 'gnome-software-lock gcr-password',
    'open-lock': 'lightdm-settings lightdm-gtk-greeter-settings kcm_sddm',
    'keyring': 'org.gnome.seahorse seahorse gcr-key-pair gcr-gnupg kleopatra org.kde.kleopatra',
    'key': 'me.proton.Pass proton-pass gcr-key keepass keepass2 keepassx keepassx2 keepassxc org.keepassxc.KeePassXC com.bitwarden.desktop bitwarden lastpass',
    'vault': 'truecrypt veracrypt cryptsetup plasmavault',
    'passbook': 'kwalletmanager kwalletmanager2 org.kde.kwalletmanager org.kde.kwalletmanager5 org.kde.kwalletd',
    'guard': 'debian-security clamtk clamscan',
    'policy': 'org.freedesktop.MalcontentControl malcontent-control parental-controls',
    'firewall': 'firewall-config gufw kcm_firewall fwbuilder',
    'prism': 'org.scarletprotocol.launcher cyberpunk-scarlet-protocol',
    'hex': 'ghex org.gnome.GHex okteta org.kde.okteta radare2',
    'seal': 'gcr-viewer',
    'mask': 'preferences-system-privacy',
    'certificate': 'gcr-prompter',
    'hash': 'gtkhash org.gtkhash.gtkhash',
    'rules': 'kcm_kwinrules_x11',
    'shared': 'gnome-user-share-webdav',
    'database': 'kexi calligrakexi mariadb',
    'db-view': 'sqlitebrowser org.sqlitebrowser.sqlitebrowser dbeaver io.dbeaver.DBeaverCommunity',
    'db-scan': 'database-check',
    'db-import': 'database-import',
    'db-key': 'database-locked',
    'db-terminal': 'mysql mycli psql',
    'disk-list': 'lsblk',
    'disk-scan': 'gsmartcontrol',
    'disk-check': 'testdisk',
    'disk-import': 'imagewriter usb-creator-kde unetbootin',
    'disk-medical': 'disk-repair',
    'disk-clock': 'org.gnome.DejaDup deja-dup timeshift',
    'disk-stats': 'disk-usage',
    'disk-folder': 'kcm_desktoppaths',
    'disk-key': 'disk-encryption',
    'disk-edit': 'kfloppy',
    'signal': 'wireshark org.wireshark.Wireshark org.wireshark.Stratoshark',
    'relay-node': 'network-transmit',
    'packet': 'ettercap ettercap-pkexec',
    'waves': 'qbittorrent org.qbittorrent.qBittorrent ktorrent org.kde.ktorrent transmission-gtk',
    'dish': 'kismet',
    'target': 'burpsuite zaproxy',
    'radar': 'metasploit-framework',
    'cyber-eye': 'ophcrack-cli',
    'crystal': 'snowflake',
    'toolset': 'system-tools applications-utilities',
    'widget': 'applications-other applications-all org.gnome.Zenity zenity yad',
    'gamepad': 'steam com.valvesoftware.Steam lutris net.lutris.Lutris heroic com.heroicgameslauncher.hgl org.gnome.Games kcm_gamecontroller',
    'user': 'preferences-desktop-user goa-account gnome-about-me',
    'users': 'config-users users-admin kcm_users kuser kcm_kaccounts',
    'training': 'offsec offsec-training applications-education',
    'tour': 'org.gnome.Tour gnome-tour gnome-initial-setup',
    'help': 'org.gnome.Yelp yelp help-browser system-help khelpcenter org.kde.khelpcenter',
    'location': 'geoclue geoclue-demo-agent preferences-system-location',
    'letters': 'org.gnome.font-viewer gnome-font-viewer kfontview org.kde.kfontview preferences-desktop-font-installer kcm_fonts kcm_fontinst fontforge org.fontforge.FontForge',
    'symbols': 'org.gnome.Characters gnome-characters gucharmap accessories-character-map Charmap org.freedesktop.IBus.Panel.Emojier org.kde.plasma.emojier',
    'spelling': 'lokalize org.kde.lokalize crow-translate',
    'lamp': 'gammastep gammastep-indicator redshift redshift-gtk',
    'night': 'kcm_nightlight kcm_nighttime gammastep-status-on',
    'day': 'kcm_kgamma gammastep-status-off',
    'logs': 'org.gnome.Logs gnome-logs utilities-log-viewer ksystemlog gnome-system-log',
    'keycaps': 'org.gnome.Tecla kcm_keys',
    'radio-link': 'bluetooth kcm_bluetooth blueman blueman-manager blueman-adapters bluetooth-sendto',
    'system-time': 'time-admin preferences-system-time gnome-datetime-panel budgie-datetime-panel kcm_clock',
    'timetable': 'calindori org.kde.merkuro.calendar SimpleAgenda',
    'timer': 'ktimer kronometer org.kde.kronometer ktimetracker org.kde.ktimetracker',
    'zip': 'zipper xarchiver 7zip',
    'parcel': 'ark org.kde.ark peazip',
    'market': 'io.github.kolunmi.Bazaar bazaar',
    'download': 'jdownloader org.jdownloader.JDownloader kget org.kde.kget',
    'install': 'io.github.prateekmedia.appimagepool appcenter io.elementary.appcenter',
    'updates': 'snap-store_show-updates system-software-update org.kde.discover.notifier',
    'box-cart': 'io.github.N3kosempai.klia-store flatpak-discover',
    'cart': 'LinStore snap-store snap-store_snap-store',
    'project': 'kdevelop org.kde.kdevelop qtcreator org.qt-project.qtcreator clang++',
    'puzzle-code': 'better-scratch scratch scratch-desktop',
    'blocks': 'godot org.godotengine.Godot',
    'branch': 'git-cola com.github.git_cola.git-cola kdesvn cervisia',
    'merge': 'sublime-merge com.sublimemerge.App kdiff3 org.kde.kdiff3 kompare org.kde.kompare meld org.gnome.meld',
    'terminal-build': 'clang cmake CMakeSetup',
    'mobile-code': 'android-studio android-studio_android-studio com.google.AndroidStudio jetbrains-android-studio',
    'vm': 'org.gnome.Boxes gnome-boxes VBox virtualbox virtualbox-vbox org.virtualbox.VirtualBox qemu aqemu virt-manager virt-viewer',
    'container': 'com.docker.docker docker-desktop docker podman-desktop io.podman_desktop.PodmanDesktop',
    'dock': 'latte-dock plank cairo-dock',
    'sun-wall': 'org.ubuntubudgie.wallstreet-control org.ubuntubudgie.wallstreetcontrol',
    'paper-stack': 'okular org.kde.okular okularApplication_pdf',
    'reader': 'ViewPDF calibre-viewer foliate com.github.johnfactotum.Foliate',
    'glasses': 'DictionaryReader accessories-dictionary gnome-dictionary org.gnome.Dictionary',
    'inkpen': 'TextEdit featherpad',
    'feed': 'akregator org.kde.akregator alligator org.kde.alligator quiterss',
    'news': 'Grr liferea net.sourceforge.liferea',
    'server': 'rygel rygel-full samba cockpit',
    'route': 'ktrip org.kde.ktrip',
    'gateway': 'kcm_proxy',
    'tunnel': 'wireguard',
    'route-map': 'net-route',
    'trace': 'traceroute',
    'switch': 'kcm_mobile_wired',
    'tunnel-key': 'protonvpn proton-vpn-gnome-desktop com.protonvpn.www',
    'tunnel-wave': 'mullvad-vpn org.kde.vpnimport',
    'web-link': 'kcm_webshortcuts',
    'satellite': 'gqrx',
    'monitor-wave': 'qps',
    'waveform': 'pulseview gtkwave',
    'globe-check': 'network-manager-applet',
    'globe-terminal': 'ktelnetservice5 ktelnetservice6',
    'globe-shield': 'openvpn',
    'globe-view': 'knetattach org.kde.knetattach',
    'mail-send': 'sendmail',
    'mail-view': 'geary org.gnome.Geary',
    'mail-check': 'mailnag',
    'mail-shield': 'thunderbird-openpgp',
    'timer-digits': 'alarm-clock-applet',
    'disk-restore': 'backintime backintime-qt',
    'magnets': 'transmission-qt aria2',
    'imprint': 'fingerprint-gui fprint-demo',
    'identity': 'goa-account-exchange goa-account-ms365 goa-account-google',
    'card': 'gcr-smart-card',
    'lock-key': 'kwalletmanager5-kwalletd',
    'files-view': 'kfmclient kfmclient_dir',
    'files-check': 'kcm_baloofile',
    'files-restore': 'kup kcm_kup',
    'files-edit': 'krename org.kde.krename',
    'form-check': 'kcmspellchecking',
    'form-edit': 'texstudio org.texstudio.TeXstudio kile scribus net.scribus.Scribus',
    'form-stats': 'labplot2 org.kde.labplot2',
    'form-clock': 'kcm_recentFiles',
    'form-import': 'kcm_filetypes',
    'form-scan': 'kcm_feedback',
    'form-key': 'kcm_screenlocker',
    'form-terminal': 'kcm_kwin_scripts kcm_kwin_scripts_x11',
    'terminal-key': 'ssh-askpass-gnome org.kde.ksshaskpass',
    'terminal-view': 'org.kde.plasma-interactiveconsole',
    'duplex': 'ftp filezilla org.filezillaproject.Filezilla',
    'adapter': 'minicom',
    'data-bus': 'kcachegrind org.kde.kcachegrind',
    'switchboard': 'kcm_pulseaudio qpwgraph helvum',
    'reticle': 'zenmap zenmap-root',
    'probe': 'gpick gdb',
    'beacon': 'kalarm org.kde.kalarm',
    'signals': 'kcm_mobile_wifi',
    'network-map': 'nmap',
    'panel': 'org.buddiesofbudgie.BudgiePanel org.xfce.panel',
    'gear-panel': 'kvantum kvantummanager qt5ct qt6ct',
    'tuning': 'kcm_style breezestyleconfig breeze-settings oxygen-settings',
    'dock-view': 'org.scarletprotocol.desktopstudio',
    'portrait': 'AddressManager',
    'portrait-stack': 'shotwell org.gnome.Shotwell',
    'sea-drive': 'seadrive',
    'partition-rings': 'partitionmanager org.kde.partitionmanager',
    'image-crop': 'converseen net.fasterland.converseen',
    'debug-controls': 'debug-run org.kde.kdebugsettings',
    'report': 'tools-report-bug org.kde.drkonqi org.kde.drkonqi.coredump.gui',
    'archive-search': 'baloo org.kde.baloorunner tracker-search',
    'packet-view': 'wireshark-gtk',
    'photo-restore': 'photorec qphotorec',
    'drive-inspect': 'guymager guymager_128',
    'server-glass': 'smb4k',
    'atom': 'kalzium org.kde.kalzium',
    'binder': 'texdoctk',
    'pencil-case': 'kolourpaint org.kde.kolourpaint',
    'vault-dial': 'ophcrack',
    'viewfinder': 'gwenview_importer org.kde.gwenview_importer',
    'stack-chart': 'htop btop',
    'vector-shift': 'calligrakarbon karbon freecad org.freecad.FreeCAD openscad',
    'remote-chat': 'krfb org.kde.krfb',
    'remote-wide': 'xfreerdp xfreerdp3 xfreerdp-file',
    'workstation': 'rdesktop',
    'distribution': 'flatpak',
    'settings-orbit': 'SystemPreferences',
    'hardware': 'org.scarletprotocol.systemcore',
    'package-build': 'pyinstaller',
}


KEYS = tuple(_SUBJECTS)
_MATCH = {alias.casefold(): key for key, aliases in ALIASES.items() for alias in aliases.split()}


def classify(name):
    """Use exact names only. Unknown, symbolic and path references stay untouched."""
    if not isinstance(name,str) or not name or '/' in name or '\\' in name:
        return None
    name = name.casefold()
    key = _MATCH.get(name)
    if key:
        return key
    if name.endswith('.desktop'):
        name = name[:-8]
    if name.endswith('.svg'):
        name = name[:-4]
    key = _MATCH.get(name)
    if key:
        return key
    if name.startswith('kali-'):
        return _MATCH.get(name[5:])
    if re.fullmatch(r'python[23]\.\d+',name):
        return 'shell-python'
    return None
