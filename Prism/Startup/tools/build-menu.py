#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Render the Prism menu, selection and countdown using librsvg and Lato.
Run from the extracted source. No system files are touched.
"""
import base64
from pathlib import Path
import shutil
import subprocess as sp
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parents[1]
out = root / 'system/grub'
out.mkdir(parents=True, exist_ok=True)
art = root / 'art'

def embed(filename):
    f = art / filename
    mime = 'svg+xml' if f.suffix == '.svg' else 'png'
    return 'data:image/' + mime + ';base64,' + base64.b64encode(f.read_bytes()).decode()

def draw(name, w, h, contents, defs=''):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{defs}</defs>{contents}</svg>"""
    ET.fromstring(svg)
    sp.run(['rsvg-convert','-o',out/(name+'.png')],input=svg.encode(),check=True)

def ramp(name, stops, horizontal=False):
    pos = 'x2="1" y2="0"' if horizontal else 'x2="0" y2="1"'
    parts = [f'<stop offset="{s[0]}" stop-color="#{s[1]}" stop-opacity="{s[2] if len(s)>2 else 1}"/>' for s in stops]
    return f'<linearGradient id="{name}" x1="0" y1="0" {pos}>' + ''.join(parts) + '</linearGradient>'

defs = ramp('fade', [(.18,'06070b',1),(.37,'0a090f',.74),(.61,'0e080e',.12),(1,'0b0911',.05)],True)
defs += ramp('floor',[(0,'03030a',.08),(.63,'03030a',0),(1,'03030a',.91)])
defs += ramp('alloy',[(0,'513541'),(.02,'24161f'),(.21,'090a11'),(.81,'0a0910'),(1,'25101a')])
defs += ramp('cabin',[(0,'2b1925',.97),(.05,'1b141f',.98),(.35,'0c0b11',.98),(.85,'0b0a10',.96),(1,'190e1a',.98)])
defs += ramp('platinum',[(0,'87445b'),(.12,'ffd2e0'),(.18,'6d4b60'),(.47,'412031'),(.76,'875e6f'),(1,'241722')],True)
defs += ramp('light',[(0,'6a0019'),(.08,'e60244'),(.26,'ff7e91'),(.31,'fff8f8'),(.39,'fa1042'),(.9,'ba012d'),(1,'4e0017')],True)
defs += ramp('ruby',[(0,'ffcad4'),(.16,'fb2950'),(.52,'bc0136'),(.82,'ef0f46'),(1,'740527')])
defs += ramp('lens',[(0,'ffc3df',.095),(.45,'ff4c79',.018),(1,'ff001f',0)])
defs += ramp('glass',[(0,'3c2b36'),(.12,'2a202c'),(.43,'1a151e'),(1,'110f19')])
defs += '''<pattern id="knurl" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(22)"><path d="M0 1h5M5 6h5" stroke="#fff5f3" stroke-width=".8" opacity=".06"/><path d="M0 3h5M5 8h5" stroke="#06070b" stroke-width="2" opacity=".36"/></pattern>
<radialGradient id="glow"><stop stop-color="#ff003c" stop-opacity=".52"/><stop offset="1" stop-color="#fa003f" stop-opacity="0"/></radialGradient>
<path id="plate" d="M73 136L102 107H505L538 124H1030L1084 178V938L1047 975H113L73 935Z"/>
<path id="sill" d="M121 354H258l14-10h123l14 10H1018"/>
<g id="cut"><path d="M0 0h17l-6 6H-6Z" fill="url(#ruby)"/><path d="M1 1h12" stroke="#ffb3bd"/></g>'''
# Fixed chrome is part of the layout. GRUB owns the entries and timer text.
scene=f'''<image xlink:href="{embed('Ignition.png')}" x="340" width="1580" height="1200" preserveAspectRatio="none"/>
<rect width="1920" height="1200" fill="url(#fade)"/><rect width="1920" height="1200" fill="url(#floor)"/>
<g fill="none" stroke-linecap="round">
<path d="M30 212V79L79 30H753L770 39H1087L1104 30H1837L1890 83V213M30 975v149l46 46h1365l18-10h207l18 10h154l52-52V981" stroke="#b53d5c" stroke-width="1.5" opacity=".76"/>
<path d="M29 150V76L76 29H224M1708 1170H1838L1890 1118V1048" stroke="#ff064f" stroke-width="5"/>
<path d="M29 119V76L76 29H158 M1800 1170H1838L1890 1118" stroke="#ffb1c2" stroke-width="2.3"/>
</g>
<ellipse cx="167" cy="304" rx="347" ry="259" fill="url(#glow)" opacity=".42"/>
<use xlink:href="#plate" fill="#020208" stroke="#030306" stroke-width="18" opacity=".8"/>
<use xlink:href="#plate" fill="url(#alloy)" stroke="url(#platinum)" stroke-width="4"/>
<use xlink:href="#plate" fill="url(#knurl)"/>
<path d="M89 148l24-24h387l33 17h488l47 47v737l-34 34H119l-30-30Z" fill="url(#cabin)" stroke="#030207" stroke-width="4"/>
<path d="M90 166v-18l23-24h386l34 17h487l47 47v82" fill="none" stroke="url(#light)" stroke-width="2.4"/>
<path d="M107 204l31-30h835l65 66v90H107Z" fill="url(#lens)" opacity=".5"/>
<path d="M91 362v506M1066 395v494" stroke="#941434" stroke-width="2"/>
<path d="M90 377v92m0 23v7m0 13v7m0 13v7" stroke="#ff3160" stroke-width="4"/>
<path d="M87 917l37 40h904l36-33" stroke="url(#platinum)" stroke-width="2" fill="none"/>
<image xlink:href="{embed('slashes.svg')}" width="57" height="57" x="130" y="154"/>
<g font-family="Lato, sans-serif">
<text x="198" y="194" font-weight="bold" letter-spacing="5.3" font-size="26" fill="#ffeff4">SCARLET PROTOCOL</text>
<text x="130" y="301" font-weight="bold" font-size="68" fill="#fff5fa">Boot menu</text>
<g fill="none">
<use xlink:href="#sill" stroke="#44061e" stroke-width="7"/>
<use xlink:href="#sill" stroke="url(#light)" stroke-width="3"/>
<path d="M134 353h124l14-10h123" stroke="#ffcecf" stroke-width="1.5"/>
</g>
<path d="M971 191h49l20 20v49" fill="none" stroke="#e07691" stroke-width="2"/>
<path d="M980 198h36l17 17v33" fill="none" stroke="#b90834" stroke-width="3"/>
<path d="M125 879H957l19-14h57" stroke="url(#platinum)" stroke-width="1" fill="none"/>
<path d="M126 880h137" stroke="url(#light)" stroke-width="3"/>
<path d="M119 963h149l13 10h592l16-10h144l-32 61H144Z" fill="#0c0b13" opacity=".94"/>
<path d="M118 962h148l14 10h592l16-10h143" fill="none" stroke="#570e27" stroke-width="2"/>
<ellipse cx="312" cy="981" rx="218" ry="25" fill="url(#glow)" opacity=".22"/>'''
for j in range(14):
    scene += f'<use xlink:href="#cut" x="{655+21*j}" y="305" opacity="{.18+.8*(j/13)**2}"/>'
for i in range(29):
    y = 400+16*i
    scene += f'<path d="M1054 {y}h-{10 if i%4==0 else 5}" stroke="#a3536c" opacity=".72" stroke-width="1.3"/>'
for x, key, label, width in [(126,"↑ ↓","Navigate",64),(338,"Enter","Boot",87),(517,"E","Edit",45),(641,"C","Console",45)]:
    scene+=f'''<g transform="translate({x} 1050)">
    <rect width="{width}" height="47" rx="10" fill="#010106" stroke="#6f3347" stroke-width="1.5"/>
    <rect x="2" y="1.5" width="{width-4}" height="40" rx="8" fill="url(#glass)" stroke="#97556b" stroke-width="1"/>
    <path d="M10 2h{width-20}" stroke="#ecabb8" stroke-width="1.2"/>
    <text fill="#ffdbe4" font-size="23" font-weight="bold" text-anchor="middle" x="{width/2}" y="30">{key}</text>
    <text x="{width+14}" y="31" font-size="25" fill="#eddfea">{label}</text></g>'''
scene += '''<path d="M1582 1077h54l18-13h117" fill="none" stroke="url(#light)" stroke-width="2"/>
<text x="1770" text-anchor="end" y="1100" letter-spacing="4" font-size="20" fill="#fbd7e4">PRISM 10.8</text></g>'''
draw('afterglow',1920,1200,scene,defs)
shutil.copyfile(art/'Ignition.png',out/'glass.png')
# W, C, E use identical center profiles and avoid stretched end details.
face = ramp('state',[(0,'ff8f9d'),(.07,'d42551'),(.15,'ba003b'),(.47,'93012e'),(.49,'86002a'),(.93,'56041e'),(1,'f10c4c')])
face += ramp('over',[(0,'fff4ff',.52),(.14,'fffaff',.11),(.9,'fffaff',0)])
sel = '''<path d="M2 12L12 1H120L135 15V36L124 47H13L2 36Z" fill="url(#state)" stroke="#ff3b6b" stroke-width="1.5"/>
<path d="M4 12L13 3H119L132 16V22H4Z" fill="url(#over)"/>
<path d="M3 12L13 2H119L133 15" stroke="#ffd2d7" fill="none"/>
<path d="M3 36L13 46H124L134 36" stroke="#ff4271" fill="none"/>
<path d="M8 17l7 7-7 7" stroke="#ffebf3" stroke-width="2.5" fill="none"/>
<path d="M97 42L106 8h17l7 8v19l-6 7Z" fill="#36041c" opacity=".65"/>'''
for i in range(3):
    sel += f'<path d="M{103+i*7} 36l8-24h4l-8 24Z" fill="url(#ruby)"/><path d="M{103+i*7} 36l8-24" stroke="#ffcbda" stroke-width="1.1"/>'
for side,x,width in [('w',0,23), ('c',52,10), ('e',94,43)]:
    draw('select_'+side,width,48,f'<g transform="translate({-x} 0)">{sel}</g>',defs+face)
track=ramp('well',[(0,'733247'),(.14,'220812'),(.37,'07050d'),(.8,'2e0c1a'),(1,'983653')])
charge=ramp('lightbar',[(0,'55041b'),(.2,'f60048'),(.54,'ffb2c5'),(.65,'fc144f'),(.92,'b20735'),(1,'58051b')])
charge+=ramp('spark',[(0,'ff808e',0),(.82,'ffd7e2'),(1,'ffffff')],True)
draw('track_c',10,14,'<rect y="2" width="10" height="10" fill="url(#well)"/>',track)
for side,w in [('c',10),('e',52)]:
    cap='<rect y="5" width="51" height="4" fill="url(#spark)"/><path d="M46 13l5-12" stroke="white" stroke-width="2"/>' if side=='e' else ''
    draw('charge_'+side,w,14,f'<rect y="2" width="{w}" height="10" fill="url(#lightbar)"/>'+cap,charge)
for name,pt,style in [('menu',18,'Afterglow'),('small',15,'AfterglowSmall')]:
    font=sp.check_output(['fc-match','-f','%{file}','Lato:style=Regular'],text=True)
    if Path(font).name!='Lato-Regular.ttf':
        raise SystemExit('Install the Lato fonts to build the two GRUB faces')
    sp.run(['grub-mkfont','--size='+str(pt),'--range=0x20-0x24F','--name='+style,'--output='+str(out/(name+'.pf2')),font],check=True)
print("Prism artwork compiled",out)
# Compact menu preserves the same screen positions with longer boot labels.
compact = out.parent / 'compact'
compact.mkdir(exist_ok=True)
for src in out.iterdir():
    if src.is_file() and src.name not in ('theme.txt','menu.pf2'):
        shutil.copyfile(src,compact/src.name)
(compact/'theme.txt').write_text((out/'theme.txt').read_text()
    .replace('Afterglow Regular 18','Afterglow Regular 14')
    .replace('width = 46%', 'width = 47%')
    .replace('item_icon_space = 20','item_icon_space = 4'))
sp.run(['grub-mkfont','--size=14','--range=0x20-0x24F','--name=Afterglow','--output='+str(compact/'menu.pf2'),font],check=True)
