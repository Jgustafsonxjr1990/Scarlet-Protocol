# SPDX-License-Identifier: LGPL-3.0-or-later
"""Prism symbolic family. Each drawing is constructed on a 16px native grid."""
import re
from functools import lru_cache


def stroke(d,w=1.65,a=1,role=''):
    return f'<path d="{d}" fill="none" stroke="#fff8fa" stroke-width="{w}" opacity="{a}"{role}/>'


def fill(d,a=1,role=''):
    return f'<path d="{d}" fill="#fff8fa" fill-rule="evenodd" opacity="{a}"{role}/>'


def circle(x,y,r,a=1,role=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff8fa" opacity="{a}"{role}/>'


def rotate(art,n):
    return ''.join(f'<g transform="rotate({i*360//n} 8 8)">{art}</g>' for i in range(n))


def mirror(art):
    return '<g transform="translate(16 0) scale(-1 1)">'+art+'</g>'


def cog():
    return (rotate(fill('M6.7 .5H9.3L9.7 3.7H6.3Z'),8)
        + fill('M8 2.2A5.8 5.8 0 1 1 7.99 2.2ZM8 4.9A3.1 3.1 0 1 0 8.01 4.9Z')
        + fill('M7.8 6.2H9.6L8.2 9.8H6.4Z'))


def wifi(level=4):
    arcs = ['M5 10.6L7 9.5H9L11 10.6',
            'M3 8.3L6 6.5H10L13 8.3',
            'M1.1 5.9L5.1 3.4H10.9L14.9 5.9']
    return (fill('M6.1 12.6L8 11.3L9.9 12.6L8 14.7Z',1 if level else .27)
        + ''.join(stroke(d,1.8,1 if level>n else .23) for n,d in enumerate(arcs,1)))


def speaker(level=3,role=''):
    body = fill('M1 5H4L7.1 2.2H8V13.8H7.1L4 11H1Z')
    curves = ['M9.5 6L10 7V9L9.5 10','M11.4 4.4L12.4 6.4V9.6L11.4 11.6',
              'M13.3 2.8L14.8 5.7V10.3L13.3 13.2']
    if not level:
        return body + stroke('M10 5.7L14.5 10.3M14.5 5.7L10 10.3',1.9,1,role)
    return body + ''.join(stroke(d,1.55,1,role) for d in curves[:level])


def mic(level=3,role=''):
    body = fill('M4 2L5.5 .7H7.5L9 2V7L7.5 8.5H5.5L4 7Z') + stroke('M2 5V8L4.5 10.5H8.5L11 8V5M6.5 11V14H10M3 14H7')
    if not level:
        return body + stroke('M2 1L14 13',2,1,role)
    return body + ''.join(fill(f'M13 {8-3*i}h2v2h-2Z') for i in range(level))


def battery(n,charge,role):
    case = stroke('M1 5L2 4H12L13 5V11L12 12H2L1 11Z',1.5) + fill('M14.2 6H15.6V10H14.2Z')
    if n:
        case += fill(f'M2.4 5.5h{round(n*.092,2)}v5H2.4Z',1,role)
        # Negative spaces between the angled cells remain readable at 1×.
        if n>=40:
            case = case.replace('v5H2.4Z','v5H2.4Z'+''.join(f'M{x} 5.55h.7l-1.4 4.9h-.7Z'
                                for x in (4.8,7.3,9.8) if x+.7 < 2.4+n*.092))
    if not charge:
        return case
    return '<g opacity=".52">'+case+'</g>' + fill('M8.5 1L3.8 8.9H6.5L5.5 15L10.5 7.1H7.8Z')


def bluetooth(state, role):
    # Independent radio pairing motif with state colors on the signal or slash.
    radio = (fill('M6 3L7.5 1.5H10V14.5H7.5L6 13ZM7.4 4V7H8.6V4ZM7.4 8.5V12H8.6V8.5Z')
             + stroke('M4.3 5L2.9 6.8V9.2L4.3 11M11.7 5L13.1 6.8V9.2L11.7 11',1.42))
    if state in ('disabled','off','hardware-disabled','inactive'):
        return '<g opacity=".55">'+radio+'</g>'+stroke('M1.7 1.6L14.3 14.4',1.9,1,role)
    if state in ('active','on','connected','paired','activated'):
        return radio + stroke('M10.8 12.8L12.4 14.4L15.5 10.8',1.6,1,role)
    if state in ('acquiring','searching'):
        return radio + stroke('M1.5 4V2.2H4M12 2.2H14.5V4',1.58,1,role)
    if state=='disconnected':
        return radio + stroke('M11.5 1L14.6 4M14.6 1L11.5 4',1.45,1,role)
    if state=='locked':
        return radio + fill('M11 11H15V15H11Z',1,role)
    return radio


LOCK = stroke('M4.5 7V4L6.5 2H9.5L11.5 4V7') + fill('M2 6H14V13L12 15H4L2 13ZM7 9H9V12H7Z')
SEARCH = stroke('M2 5L5 2H9L11.5 4.5V8.5L8.5 11.5H5L2 8.5ZM10.3 10.3L14.3 14.3',2)
POWER = stroke('M5 3L2 6V11L5 14H11L14 11V6L11 3M8 1V8',2)
GRID = fill('M1 3L3 1H7V7H1ZM9 1H15V7H9ZM1 9H7V15H1ZM9 9H15V13L13 15H9Z')
CLOCK = stroke('M4.5 2H11.5L14 4.5V11.5L11.5 14H4.5L2 11.5V4.5ZM8 4.2V8.3L11 10.1')
WIRED = stroke('M2 4L4 2H12L14 4V10H10L9 12H7L6 10H2ZM8 12V14H14M2 14H8') + fill('M4 4H5.5V7H4ZM7.25 4H8.75V7H7.25ZM10.5 4H12V7H10.5Z')
SHIELD = stroke('M8 1L14 3.2V9L12 12L8 14.8L4 12L2 9V3.2Z')
BELL = (stroke('M2 11L4 9V5L6 2.5H10L12 5V9L14 11ZM8 1V2.7M6 13L7 14.5H9L10 13')
    + fill('M5 6L10 4L6 9Z',.58))
USER = circle(8,4.3,3.2) + fill('M1.5 14V12L5 9H11L14.5 12V14ZM4 13H12L10.4 11H5.6Z')
DISPLAY = stroke('M1.5 4L3 2.5H14.5V9.5L13 11H1.5ZM8 11V14H12M4 14H8') + fill('M4 5H7L5 8H3ZM8.5 5H10L8 8H6.5Z',.72)
KEYBOARD = (stroke('M1.3 5L3 3H14.7V11L13 13H1.3Z')
    + stroke('M3 6H5M6 6H7.5M8.5 6H10M11 6H13M3 8.5H4M5 8.5H7M8 8.5H10M11 8.5H13M5 11H11',1.36))
HOME = stroke('M1 7L8 1.6L15 7M3 5.6V14H6.5V9H9.5V14H13V5.6',1.85)
PAUSE = fill('M3 2H7V14H3ZM9 2H13V14H9Z')
TRASH = stroke('M3 4V12L5 14H11L13 12V4M1 4H15M6 4V2H10V4M6.5 6V12M9.5 6V12')
PLAY = fill('M3 1.5L14.5 8L3 14.5Z')
SUN = rotate(stroke('M8 .5V3',1.65),8)
FOLDER = stroke('M1.3 3.3H6L7.8 5H14.7V12L12.7 14H1.3Z') + fill('M1.3 7H14.7V12L12.7 14H1.3ZM6 8.5H7.2L5.7 12H4.5ZM8.5 8.5H9.7L8.2 12H7ZM11 8.5H12.2L10.7 12H9.5Z')
MONITOR = stroke('M2 4L4 2H12L14 4V11H2ZM8 11V14M4 14H12') + stroke('M3 7H5L7 4L9 9L11 6H13',1.3)
THUNDER = fill('M8 1H13L9 6H13L5 15L7 9H3Z')
PERSON = circle(8,2.6,1.8) + stroke('M1.5 5L8 6.5L14.5 5M8 6V9L4.5 14.4M8 9L11.5 14.4',2)
PRINTER = stroke('M4 5V1.5H12V5M4 11H1.5V7L3.5 5H14.5V11H12M4 9H12V14H4Z') + circle(11.5,7,.8)
GLOBE = stroke('M5 2H11L14 5V11L11 14H5L2 11V5ZM2 8H14M8 2Q3.8 8 8 14Q12.2 8 8 2',1.45)
SHARE = circle(3,8,2.4)+circle(12.4,3,2.4)+circle(12.4,13,2.4)+stroke('M12 3L3 8L12 13',1.8)
NIGHT = fill('M10 1A7.1 7.1 0 1 0 15 10L12 11L8 9L7 5Z') + fill('M12 2L13 4L15 5L13 6L12 8L11 6L9 5L11 4Z',.74)
HEADSET = stroke('M2 12V6L5 2.5H11L14 6V12') + fill('M1 8H5V14H2L1 13ZM11 8H15V13L14 14H11Z')
GRID9 = ''.join(fill(f'M{x} {y}h3v3h-3Z') for x in (1.5,6.5,11.5) for y in (1.5,6.5,11.5))


def category(n,role):
    special = {
      'appearance': stroke('M2 5L5 2H11L14 5V11L11 14H5L2 11Z')+fill('M8 2H11L14 5V11L11 14H8Z',1,role),
      'applications': GRID.replace('<path ',f'<path{role} '),
      'color': stroke('M8 1L13 8V11L10 14H6L3 11V8Z')+fill('M4 9H12V11L10 13H6L4 11Z',1,role),
      'privacy': SHIELD+stroke('M5 7.8L7.3 10L11.5 5.8',1.8,1,role),
      'mouse': stroke('M3 4L5.5 1.5H10.5L13 4V12L10.5 14.5H5.5L3 12ZM3 7.5H13M8 1V7')+fill('M4 3H7V7H4Z',.5),
      'multitasking': stroke('M2 4L4 2H10V10H2ZM6 11V14H12L14 12V6H11')+fill('M4 4H8V8H4Z',.58),
      'power': stroke('M3 5H13V9L10 12H6L3 9ZM5.5 1V5M10.5 1V5M8 12V15',1.95)+fill('M5 7H11L9 10H7Z',.58),
      'mobile-network': fill('M1 11H3.5V14H1ZM5 8H7.5V14H5ZM9 5H11.5V14H9ZM13 2H15V14H13Z'),
      'online-accounts': stroke('M14 10V5L11 2H5L2 5V11L5 14H12M11 5V10H14M10 6H6L5 8L6 10H10'),
      'about': stroke('M5 2H11L14 5V11L11 14H5L2 11V5ZM8 7V12',1.85)+circle(8,5,1),
      'wacom': stroke('M13 8V13H2V3H8M6 10L7 7L12.8 1.4L14.5 3.2L9 9Z'),
      'wellbeing': stroke('M8 14L1.5 7V4L3.5 2H6L8 4L10 2H12.5L14.5 4V7Z')+stroke('M3 7H6L7 5L9 9L10 7H13',1.3),
      'system': stroke('M1 3H4M7 3H15M1 8H9M12 8H15M1 13H5M8 13H15',1.7)+circle(5,3,2.3)+circle(11,8,2.3)+circle(7,13,2.3),
      'camera-access': stroke('M2 5H5L6 3H10L11 5H14V13H2Z')+circle(8,8.9,2.1),
      'location-access': stroke('M3 5L6 2H10L13 5V9L8 14L3 9Z')+circle(8,6.5,1.9),
      'secure-shell': stroke('M1.5 5L3.5 3H14.5V11L12.5 13H1.5ZM4 6L6.5 8L4 10M8 10H12'),
      'accessibility-seeing': stroke('M1 8L5 3.5H11L15 8L11 12.5H5Z')+circle(8,8,2.6),
      'accessibility-zoom': SEARCH+stroke('M4.5 7H9.5M7 4.5V9.5',1.5),
      'accessibility-hearing': stroke('M2 7V5L5 2H10L13 5V7L10 10L9 13L7 14H5M5 7V5.5L6 5H9L10 6L7 9V11'),
      'network-proxy': stroke('M2 5H13L10 2M14 11H3L6 14',2),
      'desktop-sharing': DISPLAY+circle(12.5,12.6,1.8),
      'remote-desktop': stroke('M1.5 5V2H14.5V10H11M8 10V14H12M2 13L9 6H4M9 6V11'),
      'screen-time': CLOCK+fill('M8 3V8L12 10V5L10 3Z',.37),
    }
    return special.get(n) or {
        'wifi':wifi(),'accessibility':PERSON,'bluetooth':bluetooth('',role),
        'display':DISPLAY,'keyboard':KEYBOARD,'network':WIRED,'notifications':BELL,
        'printers':PRINTER,'region':GLOBE,'search':SEARCH,'sharing':SHARE,'sound':speaker(),
        'time':CLOCK,'users':USER,'screen-lock':LOCK,'device-security':SHIELD+THUNDER,
        'device-diagnostics':MONITOR,'thunderbolt-access':THUNDER,'accessibility-typing':KEYBOARD,
        'accessibility-pointing':fill('M3 1L14 10H9L12 14L10 15L7 11L3 14Z'),
        'trash-file-history':TRASH,'microphone-access':mic()
    }.get(n)

ARROW_OUT = stroke('M7 2H2V14H7M5 8H14M10 4L14 8L10 12',1.85)
SWITCH = stroke('M2 5L5 2H14L11 5M14 11L11 14H2L5 11',1.8)
REBOOT = stroke('M2 6L5.5 2.5H11L14 5.5V11L11 14H5.5L2 10.5M2 1.5V6H6.5',1.9)
FLIGHT = fill('M1 6L6.6 7L6.8 2L8 .6L9.2 2L9.4 7L15 6V8L9.5 10V12.4L11.8 13.7V15L8 14.4L4.2 15V13.7L6.5 12.4V10L1 8Z')
HOTSPOT = circle(8,8,1.8)+stroke('M5 5Q2 8 5 11M11 5Q14 8 11 11M3 2.8Q-1 8 3 13.2M13 2.8Q17 8 13 13.2')
NO_WIFI = stroke('M1 5.5L2.6 4.5M5.6 3H11L15 5.6M3 8L5.1 6.7M8.8 6.3L10 6.3L13 8M5 10.5L7 9.5M2 1L14 14',1.78) + fill('M6 12.6L8 11.2L10 12.6L8 14.7Z')
BAR = fill('M2 6H4L7 3V13L4 10H2Z')+stroke('M9 5V11M11.5 3V13M14 1V15',1.7)
SAVER = stroke('M3 12V7L6 4L14 2L12 10L9 13H5M1 15L10 6')
PIN = stroke('M5 1H11L14 4V8L8 15L2 8V4ZM8 4V8',1.65)
PULSE = stroke('M1 9H4L6 4L9 12L11 7H15',1.9)
GAUGE = stroke('M2 12L1.5 8L4 4H12L14.5 8L14 12M8 11L12 6') + circle(8,11,1.8)
BALANCE = stroke('M2 13H14M8 13V3M2 4H14M4 4L1.5 9H6.5ZM12 4L9.5 9H14.5Z',1.45)
DISABLED = stroke('M1.7 1.7L14.3 14.3',1.9)
BASE = {
    'preferences-system': cog(), 'org.gnome.Settings': cog(), 'settings-configure':cog(),
    'applications-system':cog(), 'systemsettings':cog(), 'view-app-grid':GRID9,
    'org.gnome.Terminal':category('secure-shell',''), 'utilities-terminal':category('secure-shell',''),
    'org.gnome.Nautilus':FOLDER, 'system-file-manager':FOLDER, 'folder':FOLDER,
    'user-home':HOME, 'user-trash':TRASH, 'folder-download':stroke('M8 1V11M3 6L8 11L13 6M2 14H14',2),
    'folder-documents':stroke('M2.5 1.5H10L13.5 5V14.5H2.5ZM5 6H10M5 9H11M5 12H8',1.55),
    'folder-music':stroke('M6 12V3L14 1V10M6 5L14 3',1.7)+circle(4,12,2.6)+circle(12,10,2.6),
    'folder-pictures':stroke('M1.5 5L4 2.5H14.5V13.5H1.5Z')+circle(5,6,1.5)+fill('M2 13L6 8L8 10L11 6L14 10V13Z'),
    'folder-videos':stroke('M2 3H14V13H2Z')+fill('M6 5L11 8L6 11Z'),
    'folder-publicshare':SHARE, 'folder-remote':GLOBE, 'user-desktop':DISPLAY, 'user-bookmarks':fill('M3 1H13V15L8 11L3 15Z'),
    'network-server':GLOBE, 'network-workgroup':SHARE, 'system-lock-screen':LOCK, 'lock':LOCK,
    'system-shutdown':POWER, 'system-reboot':REBOOT, 'system-log-out':ARROW_OUT,
    'system-switch-user':SWITCH, 'system-suspend':NIGHT, 'system-search':SEARCH, 'edit-find':SEARCH,
    'system-users':USER,'system-user-list':USER, 'system-run':category('secure-shell',''),
    'media-playback-start':PLAY, 'media-playback-pause':PAUSE, 'media-playback-stop':fill('M2 2H14V14H2Z'),
    'media-skip-forward':fill('M2 2L11.4 8L2 14ZM11.6 2H14V14H11.6Z'),
    'media-skip-backward':fill('M14 2L4.6 8L14 14ZM2 2H4.4V14H2Z'),
    'notification':BELL,'notifications':BELL,'notifications-disabled':'<g opacity=".65">'+BELL+'</g>'+DISABLED,
    'input-keyboard':KEYBOARD,'audio-speakers':speaker(2),'audio-input-microphone':mic(2),
    'audio-headphones':HEADSET,'audio-headset':HEADSET, 'video-display':DISPLAY,
    'network-wireless':wifi(),'network-wireless-connected':wifi(),'network-wireless-disabled':NO_WIFI,
    'network-wireless-hardware-disabled':NO_WIFI,'network-wireless-hotspot':HOTSPOT,
    'network-wired':WIRED,'network-wired-activated':WIRED, 'network-vpn':SHIELD+circle(8,7,1.8)+stroke('M8 7V11'),
    'airplane-mode':FLIGHT, 'night-light':NIGHT,
    'power-profile-balanced':BALANCE, 'power-profile-performance':GAUGE, 'power-profile-power-saver':SAVER,
    'preferences-desktop-accessibility':PERSON,'preferences-system-network':WIRED, 'preferences-desktop-sound':speaker(),
    'preferences-desktop-display':DISPLAY,'preferences-desktop-keyboard':KEYBOARD,'preferences-system-bluetooth':bluetooth('',''),
}


def glyph(name,role):
    if 'bluetooth' in name:
        state = name.split('bluetooth',1)[1].lstrip('-')
        return bluetooth(state,role)
    if name.startswith('org.gnome.Settings-'):
        return category(name[19:],role)
    if name=='network-wireless-hardware-disabled' and role:
        return NO_WIFI+stroke('M2 1L14 14',1.78,1,role)
    if name=='network-vpn':
        return SHIELD+circle(8,7,1.8,1,role)+stroke('M8 7V11',1.65,1,role)
    if name=='notifications-disabled':
        return '<g opacity=".58">'+BELL+'</g>'+stroke('M1.7 1.7L14.3 14.3',1.9,1,role)
    if name in BASE:
        return BASE[name]
    if name.startswith('audio-volume-'):
        state=name[13:]
        if state=='overamplified':
            return BAR
        return speaker({'muted':0,'low':1,'medium':2}.get(state,3),role)
    if name.startswith('microphone-sensitivity-'):
        return mic({'muted':0,'low':1,'medium':2,'high':3}[name[23:]],role)
    m=re.fullmatch(r'battery-level-(\d+)(-charging|-charged)?',name)
    if m:
        return battery(int(m[1]),m[2],role)
    if name.startswith('network-wireless-signal-'):
        return wifi(('none','weak','ok','good','excellent').index(name[24:]))
    if name in ('network-wireless-off','network-wireless-disconnected'):
        return '<g opacity=".55">'+wifi()+'</g>'+stroke('M2 1L14 14',1.88,1,role)
    if name=='network-wired-disconnected':
        return '<g opacity=".58">'+WIRED+'</g>'+stroke('M2 1L14 14',1.88,1,role)
    if name in ('display-brightness','brightness-high','high-brightness'):
        return SUN+circle(8,8,3.6,1,role)


@lru_cache(maxsize=1024)
def contour(path):
    # GTK's SVG recoloring applies a fill even to open strokes. Convert the
    # final optical stroke width to a closed outline before generating masks.
    import pathops
    from fontTools.svgLib.path import parse_path
    from fontTools.pens.svgPathPen import SVGPathPen
    d, color, width, attrs = re.fullmatch(
        r'<path d="([^"]+)" fill="none" stroke="([^"]+)" stroke-width="([^"]+)"([^>]*)/>',path).groups()
    shape=pathops.Path()
    parse_path(d,shape.getPen())
    shape.stroke(float(width),pathops.LineCap.BUTT_CAP,pathops.LineJoin.BEVEL_JOIN,1)
    pen=SVGPathPen(None,ntos=lambda n:format(round(n,3),'g'))
    shape.draw(pen)
    return f'<path d="{pen.getCommands()}" fill="{color}"{attrs}/>'


def symbol(rel,role):
    """Keep the PNG's success, warning or error role in both native formats."""
    raw=rel.stem
    name=re.sub(r'(-rtl)?-symbolic(-rtl)?$','',raw)
    if raw==name:
        return
    code=glyph(name,' class="'+role+'"' if role else '')
    if not code:
        return
    if '-rtl' in raw:
        code=mirror(code)
    if role:
        code=re.sub(r'<[^>]+class="[^"]+"[^>]+>',lambda m:m[0].replace('#fff8fa',
            dict(success='#56e4ad',warning='#ffbe57',error='#ff3656')[role]),code)
    if rel.parts[1]=='scalable':
        # Slimmer strokes for large dialogs and higher-resolution status art.
        code=re.sub(r'stroke-width="([.\d]+)"',lambda m:f'stroke-width="{round(float(m[1])*.91,3)}"',code)
    code=re.sub(r'<path d="[^"]+" fill="none" [^>]+/>',lambda m:contour(m[0]),code)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16" '
            'stroke-linecap="butt" stroke-linejoin="bevel"><!--Scarlet Prism-->'+code+'</svg>\n')
