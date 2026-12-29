#!/usr/bin/python3
"""Refresh the Scarlet Protocol GNOME 51 Prism art on a staged theme."""
from pathlib import Path
import argparse
import re

def blend(a,b,f):
    vals=[round(int(a[i:i+2],16)*(1-f)+int(b[i:i+2],16)*f) for i in (1,3,5)]
    return '#'+''.join(f'{v:02x}' for v in vals)

def gradient(name, stops, direction='x1="0" y1="0" x2="0" y2="1"'):
    s=f'<linearGradient id="{name}" {direction}>'
    for i,stop in enumerate(stops):
        if isinstance(stop,str):
            stop=(round(i/(len(stops)-1),4),stop)
        k,c,*o=stop
        opacity=f' stop-opacity="{o[0]}"' if o else ''
        s+=f'\n  <stop offset="{k}" stop-color="{c}"{opacity}/>'
    return s+'\n</linearGradient>\n'

def svg(w,h,title,defs,art):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<title>Prism | {title}</title>
<defs>
{defs}</defs>
{art.strip()}
</svg>
'''

def edge(state,kind):
    """A 32px lamp with two adjoining glass ends and a full-depth 2px slot."""
    on=state=='active'
    ruby,hot,white,metal,dark=(('#ff0048','#ff4d71','#fff4f9','#a9093e','#62031e')
                                if on else ('#85223e','#aa5974','#d0a4b2','#631530','#331420'))
    defs=gradient('outer',[(0,ruby),(.12,hot),(.18,white),(.33,hot),(.43,ruby),
                           (.64,ruby),(.85,hot),(.9,white),(1,ruby)],'x2="1" y2="0"')
    defs+=gradient('flare',[(0,white,0),(.29,hot,.75),(.53,white),(.69,hot,.65),(1,ruby,0)],'x2="1" y2="0"')
    defs+=gradient('glass',[(0,hot),(.32,ruby),(.67,metal),(.69,dark),(1,metal,.2)])
    defs+=gradient('titanium',['#251b26','#09070f','#696273' if on else '#38323d','#292634','#130f19','#05040c'])
    defs+=gradient('bend',[white,hot,metal,dark],'x1="1" x2="0" y2="1"')
    # The refractions stay inside the lens. Only the straight run repeats.
    if kind=='frame':
        body=''
        for inset,stroke in enumerate([ruby,ruby,metal,dark,'#211120','#191624','#37303f','#06060e','#3d3443' if on else '#282330']):
            size=71-2*inset
            body+=f'<rect x="{inset+.5}" y="{inset+.5}" width="{size}" height="{size}" rx="{19.5-inset}" fill="none" stroke="{stroke}"/>\n'
        for name,angle in [('top',0),('right',90),('bottom',180),('left',270)]:
            body+=f'''<g id="{name}" transform="rotate({angle} 36 36)">
  <path d="M20 1H52V4.5H40L37 2H35L32 4.5H20Z" fill="url(#glass)"/>
  <path d="M20 0H52V1H20Z" fill="url(#outer)"/>
  <path d="M20 2.2H35L32 3.45H20ZM37 2.2H52V3.5H40Z" fill="url(#flare)" opacity=".89"/>
  <path d="M20 5H32L35 2V8H20ZM37 2L40 5H52V8H37Z" fill="url(#titanium)"/>
  <path d="M20 5.5H31L34 2.5M38 2.5L41 5.5H52" stroke="{hot}" stroke-opacity=".58" fill="none"/>
  <path d="M20 7.5H29L30 6.5M31 7.5H32M42 7.5H52" stroke="{white}" stroke-width=".7" stroke-opacity=".32" fill="none"/>
  <path d="M32 6L35 2V9H32.5Z M37 2L40 6 39.5 9H37Z" fill="#05040b" opacity=".91"/>
  <path d="M34.5 0V9" stroke="#07040b" stroke-opacity=".58"/>
  <path d="M37.5 0V2.6" stroke="{white}" stroke-opacity=".95"/>
  <path d="M37.5 4V8" stroke="{hot}" stroke-opacity=".63"/>
  <path data-classic-slit="true" data-pitch="32" d="M36 0V9" stroke="#020307" stroke-width="2"/>
  <path d="M20 2A18 18 0 0 0 2 20" stroke="{ruby}" stroke-width="2" fill="none"/>
  <path d="M20 .65A19.35 19.35 0 0 0 .65 20" fill="none" stroke="url(#outer)" stroke-width="1.3"/>
  <path d="M1.65 20A18.35 18.35 0 0 1 20 1.65C12.9 2 3.5 6.9 3.1 20Z" fill="{white}" opacity=".69"/>
  <path d="M20 3.1A16.9 16.9 0 0 0 3.1 20L4.2 13.8 6.8 9.8 11.1 9.3 14 5.35Z" fill="url(#bend)" opacity=".8"/>
  <path d="M20 4.7A15.3 15.3 0 0 0 4.7 20" fill="none" stroke="#080510" stroke-width="2"/>
  <path d="M20 4.5A15.5 15.5 0 0 0 4.5 20" fill="none" stroke="{ruby}"/>
  <path d="M20 5.6A14.4 14.4 0 0 0 5.6 20C7.6 11.6 10.95 8.2 20 5.6Z" fill="url(#flare)"/>
  <path d="M8.75 17.5L10 13.25 13.25 10 17.5 8.75" stroke="{hot}" stroke-width=".8" fill="none"/>
  <path d="M6.8 6.65L9.8 6 12.5 3Z" fill="{white}" opacity=".67"/>
'''
            for d in (0,3,6):
                body+=f'''  <g transform="translate({d} 0)">
    <path d="M41.5 7.8L44.1 4" stroke="#0b050e" stroke-width="2.2"/>
    <path d="M41.5 7.6L44 4" stroke="{hot}" stroke-width="1.15"/>
    <path d="M43 5.33L44 4" stroke="{white}" stroke-width="1.15"/>
  </g>
'''
            body+='</g>\n'
        return svg(72,72,f'{state} • 20px corners and 32px repeat',defs,body)
    # Header lamps are tuned independently for maximized and framed windows.
    body=f'''<path d="M0 4H11L15 1H17L21 4H32V9H0Z" fill="url(#titanium)"/>
<path d="M0 4.5H11L14 1.5M18 1.5L21 4.5H32" fill="none" stroke="{white}" stroke-opacity=".26"/>
<path d="M0 6.5H32M0 9.5H32" stroke="#04040a"/>
<path d="M0 6.9H32V9H0Z" fill="{ruby if kind=='rail' else metal}"/>
<path d="M0 8.5H32" stroke="url(#outer)"/>
<path d="M0 7.75H15L12 6.9H0ZM17 6.9H32V7.6H20Z" fill="url(#flare)" opacity=".78"/>
<path d="M13 4L15 2H17L19 4V9H13Z" fill="#07070e" opacity=".57"/>
<path d="M14.5 1V9" stroke="#02030a" stroke-opacity=".65"/>
<path d="M17.5 1V9" stroke="#afa2bf" stroke-opacity=".3"/>
<path d="M17.5 7V9" stroke="{white}" stroke-opacity=".85"/>
<path data-classic-slit="true" data-pitch="32" d="M16 1V9" stroke="#020307" stroke-width="2"/>
'''
    for d in (0,3,6):
        body+=f'''<g transform="translate({d} 0)" opacity="{.86 if on else .45}">
<path d="M21 6L23 3" stroke="#02030a" stroke-width="2.5"/>
<path d="M21 6L23 3" stroke="{hot}" stroke-width="1.1"/>
<path d="M21 6L22.35 4" stroke="{white}" stroke-width=".75"/>
</g>\n'''
    return svg(32,10,f'{state} • header {kind}',defs,body)


def control(role,state):
    """Cut ruby, amber or emerald behind a ring of dark brushed titanium."""
    color,highlight,path={
        'left':('#ff0646','#ff7395','M20.5 10.5L13.5 17L20.5 23.5'),
        'right':('#ff0646','#ff7395','M13.5 10.5L20.5 17L13.5 23.5'),
        'down':('#ff0646','#ff7395','M10.5 14L17 20.5L23.5 14'),
        'close':('#ff0039','#ff5267','M11.5 11.5L22.5 22.5M22.5 11.5L11.5 22.5'),
        'maximize':('#00d687','#45ffae','M10.5 20L17 13.5 23.5 20'),
        'minimize':('#ffad10','#ffd35c','M10.5 17.1H23.5'),
        'restore':('#00d687','#52ffb5','M11 15.5H19.5V23H11ZM14.5 11.5H23V19') }[role]
    inactive=state=='inactive'
    pressed=state=='pressed'
    hover=state=='hover'
    if inactive:
        color=blend(color,'#626075',.86)
        highlight=blend(highlight,'#cdccda',.84)
    if hover:
        color=blend(color,highlight,.48)
    glow=blend('#fffaff',highlight,.12 if hover else .27)
    bright=blend('#fff5fc',highlight,.16 if hover else .65)
    basecolor=blend('#0a0912',color,.15 if not inactive else .06)
    midtone=blend('#110c17',color,.53 if hover else (.41 if pressed else .3))
    if inactive: midtone='#262630'
    face=[(0,blend(midtone,'#f0f0ff',.22)),(.19,midtone),(.425,basecolor),
          (.73,blend('#03030b',color,.08)),(1,midtone)]
    if pressed: face=[(0,'#07040d'),(.6,basecolor),(1,midtone)]
    defs=gradient('socket',['#988a99','#302d3a','#090810','#161421','#736775'])
    defs+=gradient('glass',face)
    defs+=gradient('lens',[(0,glow),(.09,highlight),(.29,color),(.52,midtone),(.73,color),(.87,highlight),(1,color)])
    defs+=gradient('sweep',[(0,'#ffffff',.54),(.34,'#fffaff',.15),(.44,'#f9f3ff',.042),(.449,'#ffefff',.15),(.70,'#ffd5f5',.01),(1,highlight,.15)],'x2=".93" y2=".45"')
    defs+=gradient('prism',[(0,highlight,.05),(.21,color,.75),(.4,glow,.96),(.54,glow,1),(.70,highlight,.85),(1,highlight,.08)],'x2="1" y2="0"')
    defs+=gradient('type',[(0,bright),(.42,glow),(.62,highlight),(1,bright)])
    defs+='''<clipPath id="clip"><rect x="4" y="4" width="26" height="26" rx="7.6"/></clipPath>\n'''
    face_opacity=.35 if pressed else (.5 if inactive else 1)
    glyphwidth=1.8 if role=='restore' else 2.4
    shift=1 if pressed else 0
    art=f'''<rect x=".5" y=".5" width="33" height="33" rx="10.8" fill="#05040b" stroke="url(#socket)"/>
<rect x="1.5" y="1.5" width="31" height="31" rx="9.8" fill="{color}" opacity="{.57 if hover else .32}"/>
<rect x="2" y="2" width="30" height="30" rx="9.3" fill="url(#lens)"/>
<rect x="3.5" y="3.5" width="27" height="27" rx="8.2" fill="#06040d"/>
<rect x="4.2" y="4.2" width="25.6" height="25.6" rx="7.6" fill="url(#glass)"/>
<g opacity="{face_opacity}">
  <g clip-path="url(#clip)">
'''
    for n in range(12):
        y=5+2*n
        art+=f'    <path d="M4 {y+.5}H30" stroke="{highlight}" stroke-width=".6" opacity="{.18 if n%3==0 else .087}"/>\n'
    art+=f'''    <path d="M4 16V4H30V9L19 11 15 14Z" fill="url(#sweep)"/>
    <path d="M30 11L22 12 13 29H15Z" fill="{glow}" opacity=".06"/>
    <path d="M5.5 10L9 5.5H24L28.5 10M5.5 23L10 27H24L28.5 23" stroke="{highlight}" stroke-opacity=".45" fill="none" stroke-width=".8"/>
    <path d="M6 24C7 28 10 29 15 29H20Q28 29 28.85 21.35C25.7 27.9 14.4 29.5 6 24Z" fill="{color}" opacity=".5"/>
  </g>
  <path d="M5.6 9.8Q7.6 4.5 12 4.5H22Q27 4.5 28.65 9" fill="none" stroke="url(#prism)" stroke-width="1"/>
  <path d="M7 26C11 30.5 24 30.5 27 26" fill="none" stroke="url(#prism)" stroke-width="1"/>
  <path d="M4 7.65Q5 3 11.1 2.75L9 3.75Z M23.3 31.1L28.5 28.9 30 26.6Q28.8 30.55 23.3 31.1Z" fill="{glow}" opacity=".9"/>
  <path d="M8.5 3.2Q12.7 1.2 23.3 2.8" fill="none" stroke="url(#prism)" stroke-width=".7"/>
  <path d="M6.3 28.6C11.2 31.7 23 32 28 28" fill="none" stroke="url(#prism)" stroke-width="1"/>
  <path d="M2.6 14.5V19.5M31.4 14.5V19.5" stroke="{color}" stroke-width="1.55"/>
  <path d="M2.6 15.5V18.5M31.4 15.5V18.5" stroke="{glow}" stroke-width=".85"/>
  <path d="M13 8L15 5M16 8L18 5M19 8L21 5" stroke="#08040c" stroke-width="2.3"/>
  <path d="M13 8L15 5M16 8L18 5M19 8L21 5" stroke="{highlight}" stroke-width="1.1"/>
</g>
<g transform="translate(0 {shift})" fill="none" stroke-linejoin="round" stroke-linecap="round">
  <path d="{path}" stroke="{color}" stroke-opacity="{.47 if hover else .26}" stroke-width="{glyphwidth+5.1}"/>
  <path d="{path}" stroke="#090511" stroke-width="{glyphwidth+1.8}"/>
  <path d="{path}" stroke="url(#type)" stroke-width="{glyphwidth}"/>
  <path d="{path}" stroke="{glow}" stroke-width=".84" stroke-opacity=".82"/>
</g>'''
    # A horizontal SVG path with zero height needs a solid paint.
    if role=='minimize': art=art.replace('stroke="url(#type)"',f'stroke="{bright}"')
    return svg(34,34,f'{role} • {state}',defs,art)

def ignition():
    """An offset stack of three individual microprism lamps. No embedded bitmap."""
    defs=gradient('bezel',[(0,'#866073'),(.2,'#331326'),(.23,'#0d090e'),(.61,'#351222'),(.67,'#e24865'),(.92,'#250d16'),(1,'#650f25')],'x2=".8" y2=".29"')
    defs+=gradient('casing',[(0,'#423346',0),(.27,'#382a38',.7),(.4,'#06040c'),(.63,'#120c17'),(1,'#64152a',.2)],'x2="1" y2=".15"')
    defs+=gradient('laser',[(0,'#56081e'),(.19,'#bd0b3a'),(.48,'#fa153f'),(.78,'#93062e'),(1,'#480921')])
    defs+=gradient('core',[(0,'#ff3562',.02),(.28,'#ff4d76',.65),(.43,'#fff7fa',.95),(.67,'#ff7291',.71),(.84,'#ff093b',.53),(1,'#f90132',.02)])
    defs+=gradient('trace',[(0,'#521931',0),(.28,'#b43b54',.7),(.5,'#ff95a4',.97),(.73,'#d21543',.7),(1,'#ff3a55',0)],'x2="1" y2="0"')
    defs+='''<radialGradient id="aura">
  <stop stop-color="#f50a43" stop-opacity=".56"/>
  <stop offset=".76" stop-color="#cf002f" stop-opacity=".18"/>
  <stop offset="1" stop-color="#b70028" stop-opacity="0"/>
</radialGradient>
'''
    art='''<ellipse cx="132" cy="85" rx="95" ry="77" fill="url(#aura)"/>
<path d="M0 131H53L68 117H84L133 32H204V43L149 139H74L65 147H0Z" fill="url(#casing)"/>
<g fill="none" stroke="url(#trace)">
  <path d="M0 122H28L37 113H68L84 97 117 38 134 21H221M0 126H35L44 117H72L86 103 122 40 136 26H197M0 132H66L76 122"/>
  <path d="M76 144H149L161 132 194 74 212 56M32 149H157L171 135 201 83 210 74"/>
  <path d="M59 101H66L72 95 105 37 120 22H129M89 56L106 25 118 13H156L162 7H188" stroke-width=".7"/>
</g>
<g fill="#f65472"><circle cx="59" cy="101" r="1.3"/><circle cx="89" cy="56" r="1.2"/><circle cx="157" cy="149" r="1.2"/><circle cx="28" cy="122" r="1.2"/></g>
<path d="M68 138H151L157 132 209 41 204 31H133L124 40Z" fill="#08060f" stroke="url(#bezel)" stroke-width="2"/>
'''
    for i in range(3):
        art+=f'''<g transform="translate({78+25*i} 130) skewX(-30)">
  <rect x="0" y="-93" width="22" height="95" rx="4" fill="#050308" stroke="url(#bezel)" stroke-width="1.5"/>
  <rect x="3" y="-90" width="16" height="88" rx="2" fill="url(#laser)"/>
  <path d="M5 -88V-3M17 -88V-3" stroke="url(#core)" stroke-width="2"/>
  <path d="M3 -87L15 -90 10 -3H4Z" fill="#fff8ff" opacity=".085"/>
'''
        for j in range(17):
            y=-88+j*5
            art+=f'''  <path d="M4 {y}h14l-1.5 2.75h-11Z" fill="#52031b" opacity=".68"/>
  <path d="M5 {y}h13l-3 1.4H6Z" fill="#ffe0e8" opacity="{.26+(8-abs(j-8))*.055:.2f}"/>
'''
        art+='''  <rect x="4" y="-89" width="14" height="87" rx="1.5" fill="none" stroke="url(#core)" stroke-width="1.6"/>
  <path d="M2 -90L11 -94H18L8 -89Z" fill="#ffd9e9" opacity=".5"/>
</g>
'''
    art+='''<path d="M40 137H60L63 134H72M158 143L166 135 187 99M77 103L99 65" stroke="url(#trace)" fill="none"/>'''
    return svg(210,152,'Ignition • three light guides',defs,'<g opacity=".64">\n'+art+'\n</g>')


def materials():
    result={}
    # Sub-pixel edge reflections sit behind the content. Do not alter the GTK hit boxes.
    glass=gradient('laser',[(0,'#7d042c'),(.21,'#ff1f53'),(.56,'#ffddb7'),(.74,'#ff3151'),(1,'#d00a37')])
    glass+=gradient('flash',[(0,'#ff2e6a',0),(.36,'#ff476e',.57),(.69,'#ffebf4'),(.94,'#ff124f',.58),(1,'#ef0457',0)],'x2="1" y2="0"')
    slots=''
    for n in range(3):
        slots+=f'''<g transform="translate({n*7} 0)">
  <path d="M3 6L8 1" stroke="#190510" stroke-width="5.1"/>
  <path d="M3 6L8 1" stroke="url(#laser)" stroke-width="2.89"/>
  <path d="M2 6L7 1" stroke="url(#laser)" stroke-width=".85"/>
</g>
'''
    result['vents']=svg(26,8,'Three recessed lamps',glass,slots)
    lines='''<path d="M0 2H31L38 9H67L74 2H118L125 9H154L161 2H192" stroke="#04040b" stroke-width="3" fill="none"/>
<path d="M0 2.5H31L38 9.5H67L74 2.5H118L125 9.5H154L161 2.5H192" stroke="url(#flash)" stroke-opacity=".47" fill="none"/>
<path d="M38 3H68L64 7H42ZM124 3H154L150 7H128Z" fill="#de1642" opacity=".3"/>
<path d="M40 4.5H66M126 4.5H152" stroke="url(#flash)" stroke-opacity=".62"/>
<path d="M76 5.5H116M0 5.5H29M163 5.5H192" stroke="#d7c0d3" stroke-opacity=".27"/>
<path d="M80 3H113L111 5H82Z" fill="#ce0c3c" opacity=".43"/>'''
    result['engraving']=svg(192,11,'Twin etched returns',glass,lines)
    for vertical in (False,True):
        art='<path d="M.5 0V6" stroke="#160314" stroke-opacity=".86"/><path d="M1.5 0V6" stroke="#fff1ef" stroke-opacity=".46"/><path d="M5 .5H11M14 .5H20" stroke="#fff3f5" stroke-opacity=".42"/><path d="M8 6L10 3M16 6L18 3" stroke="#24010b" stroke-opacity=".49"/>'
        if vertical: art='<g transform="translate(6 0) rotate(90)">'+art+'</g>'
        result['ruler-v' if vertical else 'ruler']=svg(*( (6,24) if vertical else (24,6) ),'Meter divisions',glass,art)
    defs=gradient('silver',['#fff8ff','#ccd4dc','#fff7f9','#fff8fa','#afa2b8','#ebe7f2'])
    defs+=gradient('edge',['#fff4fa','#887e8d','#362a3f','#c5a9bf','#fff0f6'])
    result['thumb']=svg(20,20,'Machined thumb',defs,'''<circle cx="10" cy="10" r="9.25" fill="url(#silver)" stroke="url(#edge)"/>
<circle cx="10" cy="10" r="7.35" fill="none" stroke="#64566d" stroke-opacity=".66" stroke-width=".8"/>
<circle cx="10" cy="10" r="6.45" fill="none" stroke="#ffffff" stroke-opacity=".94" stroke-width=".8"/>
<path d="M5 12.5L8 7.5M8.5 12.5L11.5 7.5M12 12.5L15 7.5" stroke="#fff" stroke-width="2"/>
<path d="M5 12L8 7M8.5 12L11.5 7M12 12L15 7" stroke="#6a203a" stroke-width="1.3"/>''')
    result['inlay']=svg(130,12,'Panel edge etch',glass,'''<path d="M0 1H42L48 7H78L84 1H130" stroke="#08070f" stroke-width="3" fill="none"/>
<path d="M0 1.5H42L48 7.5H78L84 1.5H130" stroke="url(#flash)" fill="none" opacity=".7"/>
<path d="M48 1H78L74 5H52Z" fill="#d9003d" opacity=".58"/>
<path d="M50 2.5H76" stroke="url(#flash)"/>''')
    return result

def grain():
    defs=gradient('brushed',[(0,'#efd9e6',0),(.14,'#ecd8e6',.089),(.28,'#abd6e5',.04),(.4,'#eabfde',.09),(.84,'#ffdede',.035),(1,'#bfbada',0)],'x2="1" y2="0"')
    art=''
    for j in range(32):
        x=(j*47)%113
        opacity=(.17,.5,.25,.04,.59,.28,.48,.32,.31,.2,.63)[j%11]
        for k in (x,x-113):
            art+=f'<rect x="{k}" y="{j}" width="113" height="1" fill="url(#brushed)" opacity="{opacity}"/>\n'
    return svg(113,32,'Graphite brush',defs,art)

def selection():
    defs=gradient('reflection',[(0,'#fff4f7',0),(.32,'#fffafe',.2),(.46,'#ffc9d7',.1),(.64,'#ffa5ba',.5),(.79,'#fff0ff',.69),(1,'#fff5f8',0)],'x2="1" y2="0"')
    defs+=gradient('ribbon',[(0,'#fb1e56',.12),(.6,'#ff8da4',.055),(.61,'#ffafbf',.13),(.91,'#ff6886',.025),(1,'#ffcddd',0)],'x2="1" y2=".35"')
    art='''<path d="M0 0H200V3C130 9 83 30 0 21Z" fill="url(#ribbon)"/>
<path d="M0 23C76 24 118 10 200 2C131 10 75 26 0 23Z" fill="url(#reflection)" opacity=".27"/>
<path d="M96 34Q134 34 200 16Q140 36 96 34Z" fill="url(#reflection)" opacity=".4"/>
<path d="M112 35H188L202 19Q170 35 112 35Z" fill="url(#ribbon)"/>
<path d="M128 1H169L148 35H107Z" fill="#ffeff5" opacity=".033"/>
<path d="M173 1H177L156 35H152Z" fill="#ffc0cc" opacity=".044"/>'''
    art+='''
<path d="M0 3H62L67 8H104L109 3H200M0 31H120L125 26H158L163 31H200" fill="none" stroke="url(#reflection)" stroke-opacity=".48"/>
<path d="M92 2H125L105 34H72Z" fill="#ffb5d5" opacity=".06"/>
<path d="M85 3H106L103 6H82Z" fill="#ff7e9d" opacity=".28"/>'''
    return svg(200,36,'Brushed ruby ribbon',defs,art).replace('<svg ','<svg preserveAspectRatio="none" ',1)

# Shared declarations add paint only. Metrics and icon sources stay native.
COMMON="""
/* A satin graphite sidebar and an etched reflection of the Ignition lights. */
.sidebar:not(separator), .navigation-sidebar {
  background-color: #101116;
  background-image: url("blackout/ignition.svg"), url("blackout/brushed.svg"),
      linear-gradient(112deg, rgba(113,89,107,.09), rgba(54,42,58,.025) 31%, transparent 31.3%, transparent 74%, rgba(5,4,11,.25)),
      linear-gradient(to right, rgba(127,127,158,.04), transparent 1.5%, transparent 90%, rgba(1,1,6,.16));
  background-size: 210px 152px, 113px 32px, 100% 100%, 100% 100%;
  background-position: right bottom, left top, center, center;
  background-repeat: no-repeat, repeat, no-repeat, no-repeat;
}
.sidebar .navigation-sidebar, .sidebar .sidebar:not(separator) {
  background-color: transparent;
  background-image: none;
}
.sidebar:not(separator):backdrop, .navigation-sidebar:backdrop {
  background-image: linear-gradient(to bottom, rgba(15,15,22,.32), rgba(15,15,22,.52)),
     url("blackout/ignition.svg"), url("blackout/brushed.svg");
  background-size: 100% 100%, 210px 152px, 113px 32px;
  background-position: center, right bottom, left top;
  background-repeat: no-repeat, no-repeat, repeat;
}
.sidebar .navigation-sidebar:backdrop, .sidebar .sidebar:not(separator):backdrop { background-image: none; }
/* Dim only the occupied line of an engraving, preserving the open tail. */
.navigation-sidebar > row:not(:selected):not(:hover):not(:active):not(.sidebar-placeholder-row):not(:drop(active)),
.sidebar row:not(:selected):not(:hover):not(:active):not(.sidebar-placeholder-row):not(:drop(active)) {
  background-image: linear-gradient(to bottom, rgba(19,19,26,.68),
    rgba(19,19,26,.935) 20%,rgba(19,19,26,.935) 80%,rgba(19,19,26,.68));
}
.navigation-sidebar > row:not(:selected):not(:disabled) label,
.sidebar row:not(:selected):not(:disabled) label {
  text-shadow: 0 0 2px #090911, 0 1px 2px #090911;
}
.navigation-sidebar > row:hover:not(:selected):not(:disabled),
.sidebar row:hover:not(:selected):not(:disabled) {
  background-color: #261622;
  background-image: linear-gradient(to bottom,#352331,#261823 50%,#20151f);
  box-shadow: inset 0 1px rgba(255,196,222,.18), inset 0 -1px rgba(255,83,127,.24);
  color: #ff9aad;
}
.navigation-sidebar > row:selected:not(:backdrop):not(:disabled),
.sidebar row:selected:not(:backdrop):not(:disabled) {
  background-color: #531026;
  background-image: url("blackout/ribbon.svg"),
      linear-gradient(to bottom, rgba(255,100,141,.15), transparent 30%, rgba(8,3,13,.21) 86%, rgba(254,30,93,.06)),
      linear-gradient(to right, #861031, #610c2b 26%, #400e20);
  background-size: 100% 100%;
  background-repeat: no-repeat;
  box-shadow: inset 3px 0 #ff235b, inset 6px 0 7px rgba(245,8,78,.34),
      inset 0 0 0 1px rgba(255,65,117,.54), inset 0 1px #ff99af, inset 0 -1px #9b1a43, 0 1px 2px rgba(2,2,5,.5);
  color: #fffafa;
  text-shadow: 0 1px 2px rgba(41,2,14,.67);
}
.navigation-sidebar > row:selected:dir(rtl):not(:backdrop):not(:disabled),
.sidebar row:selected:dir(rtl):not(:backdrop):not(:disabled) {
  background-image: url("blackout/ribbon.svg"),
      linear-gradient(to bottom, rgba(255,100,141,.15), transparent 30%, rgba(8,3,13,.21) 86%, rgba(254,30,93,.06)),
      linear-gradient(to left, #861031, #610c2b 26%, #400e20);
  box-shadow: inset -3px 0 #ff235b, inset -6px 0 7px rgba(245,8,78,.34),
      inset 0 0 0 1px rgba(255,65,117,.54), inset 0 1px #ff99af, inset 0 -1px #9b1a43, 0 1px 2px rgba(2,2,5,.5);
}
.navigation-sidebar > row:selected:not(:backdrop) image, .sidebar row:selected:not(:backdrop) image {
  color: #ffd8e3;
  -gtk-icon-shadow: 0 0 3px rgba(255,52,112,.68);
}
.navigation-sidebar > row:selected:backdrop, .sidebar row:selected:backdrop {
  background-image: linear-gradient(to bottom,#383140,#211c29);
  box-shadow: inset 3px 0 #ad778c, inset 0 1px #60495c;
  color: #dedeea;
}
.navigation-sidebar > row:selected:backdrop:dir(rtl), .sidebar row:selected:backdrop:dir(rtl) {
  box-shadow: inset -3px 0 #ad778c, inset 0 1px #60495c;
}
.navigation-sidebar > row:selected:hover:not(:disabled):not(:backdrop),
.sidebar row:selected:hover:not(:disabled):not(:backdrop) {
  background-image: url("blackout/ribbon.svg"), linear-gradient(to bottom,#841137,#5c0f2c);
}
.navigation-sidebar > separator, .sidebar separator {
  background-color: transparent;
  background-image: linear-gradient(to right,transparent,#632338 19%,#473040 69%,transparent);
}

/* Glazed location bar, including the native Nautilus 51 class. */
headerbar .nautilus-pathbar, headerbar .path-bar, headerbar .path-bar-box, headerbar .location-bar {
  background-color: #16141c;
  background-image: linear-gradient(116deg,rgba(255,49,109,.1),transparent 25%,
    rgba(212,210,241,.025) 62%,rgba(212,210,241,.085) 62.4%,transparent 75%,
    rgba(255,247,255,.042) 76%,transparent 77%),
    linear-gradient(to bottom,#291824,#241822 48%,#1c121f 50%,#15111a 89%,#361422);
  box-shadow: inset 0 0 0 1px rgba(221,105,145,.43),inset 0 2px 4px rgba(7,1,7,.85),
              inset 0 -1px #8b2d4b, 0 1px rgba(242,191,222,.13);
}
headerbar .nautilus-path-button.current-dir { color: #fff7fa; text-shadow: 0 1px #0d060c; }
headerbar .nautilus-path-button.current-dir image { color: #ffa9bc; }
headerbar .nautilus-pathbar:backdrop, headerbar .path-bar:backdrop {
  background-image: linear-gradient(to bottom,#211e28,#191820);
  box-shadow: inset 0 0 0 1px #413c49, inset 0 2px 3px rgba(2,3,9,.6);
}
headerbar .title, headerbar .window-title, .titlebar .title {
  color: #ff5774;
  text-shadow: 0 1px #0e020a,0 0 6px rgba(255,6,81,.35);
}
headerbar button.flat:hover:not(.close):not(.maximize):not(.minimize):not(.titlebutton):not(:checked):not(:disabled):not(.suggested-action):not(.destructive-action) {
  background-image: linear-gradient(to bottom,#462434,#2b1621 74%,#331928);
  box-shadow: inset 0 1px #804055, inset 0 -1px #d53660;
}
headerbar button.flat:checked:not(.titlebutton):not(:disabled):not(.suggested-action):not(.destructive-action) {
  background-image: linear-gradient(to bottom,#690f2a,#430c20);
  box-shadow: inset 0 -2px #ff3670,inset 0 1px #be3758;
}
headerbar separator { background-color: transparent; background-image: linear-gradient(to bottom,transparent,#6b4c63 33%,#764962 72%,transparent); }
headerbar button.flat:not(:disabled):not(.titlebutton):not(:checked) image {
  -gtk-icon-shadow: 0 1px 2px rgba(1,1,5,.84);
}

/* Inputs and keys have opposite depth cues. Preserve semantic error states. */
entry:not(:disabled):not(.error):not(.warning), searchentry:not(:disabled):not(.error):not(.warning) {
  color: #fff8fa;
  background-color: #0c0b12;
  background-image: linear-gradient(to bottom,#09070e,#100c14 50%,#18101b);
  border-color: #4b2b3e;
  box-shadow: inset 0 0 0 1px #59344a, inset 0 2px 4px #07050a, 0 1px rgba(235,193,226,.13);
  caret-color: #ff6891;
}
entry:FOCUS_ENTRY:not(:disabled):not(.error):not(.warning), searchentry:FOCUS_ENTRY:not(:disabled):not(.error):not(.warning) {
  border-color: #ff4272;
  box-shadow: inset 0 0 0 1px #ff6891, inset 0 -2px #ff0051, 0 0 0 2px rgba(255,23,84,.26);
}
button.text-button:not(.flat):not(.suggested-action):not(.destructive-action):not(:disabled):not(:checked):not(:active) {
  background-color: #1a141f;
  background-image: linear-gradient(115deg,rgba(251,220,246,.08),transparent 58%,
    rgba(237,231,255,.055) 59%,transparent 82%),linear-gradient(to bottom,#39303e,#211c27 43%,#191620 53%,#18131b 90%,#241723);
  box-shadow: inset 0 0 0 1px rgba(226,200,218,.18),inset 0 1px #736373,
    inset 0 -1px #482d3e,0 1px 2px rgba(0,0,0,.58);
  color: #ff829b;
  border-color: #090710;
}
button.text-button:not(.flat):not(.suggested-action):not(.destructive-action):hover:not(:disabled):not(:checked):not(:active) {
  background-image: linear-gradient(to bottom,#503045,#291627 58%,#301529);
  box-shadow: inset 0 0 0 1px #a93458,inset 0 1px #f27395,0 1px 4px rgba(20,0,9,.65);
  color: #ffb4c4;
}
button.suggested-action:not(.flat):not(:disabled) {
  background-color: #9f0c3c;
  background-image: url("blackout/ribbon.svg"),linear-gradient(to bottom,#c31041,#a30a38 46%,#87032d 64%,#940734 90%,#b40b44);
  background-size: 100% 100%;
  background-repeat: no-repeat;
  border-color: #59031e;
  color: #fffafb;
  box-shadow: inset 0 0 0 1px rgba(255,75,121,.75),inset 0 1px #ffcfdb,inset 0 -1px #ff4270,0 1px 3px rgba(0,0,0,.5);
  text-shadow: 0 1px 1px #790226;
}
button.suggested-action:hover:not(.flat):not(:disabled) {
  background-image: url("blackout/ribbon.svg"), linear-gradient(to bottom,#cf0846,#ae0536 52%,#950431);
  box-shadow: inset 0 0 0 1px #ff6b90,inset 0 1px #ffe4ef,0 0 5px rgba(255,27,102,.46);
}
button.suggested-action:active:not(.flat):not(:disabled),
button.text-button:not(.flat):not(.destructive-action):active:not(:disabled) {
  background-image: linear-gradient(to bottom,#41071d,#80082e);
  box-shadow: inset 0 2px 4px rgba(24,0,7,.84), inset 0 -1px #f94d7b;
  color: #fff8fa;
}

/* Ruby tracks with polished porcelain thumbs. Keep native checked glyphs and scale marks. */
switch:not(:disabled):not(:checked) {
  background-image: linear-gradient(to bottom,#070911,#17151f 52%,#31202d);
  box-shadow: inset 0 0 0 1px #b86381,0 1px rgba(225,226,255,.13);
  border-color: #a95370;
  color: #ffa6bc;
}
switch:checked:not(:disabled) {
  background-image: linear-gradient(118deg,transparent 44%,rgba(255,202,217,.16) 45%,transparent 61%),
    linear-gradient(to bottom,#710127,#db0041 44%,#ec0c4e 71%,#a60d3e);
  box-shadow: inset 0 0 0 1px #ff5a8a, inset 0 2px 4px #4c081e,inset 0 -1px #ff9db4,0 0 5px rgba(255,0,81,.3);
  border-color: #e2154d;
}
switch:hover:not(:disabled) { border-color: #ff7596; }
switch:not(:disabled) > slider, switch:checked:not(:disabled) > slider,
scale:not(.color):not(.marks-before):not(.marks-after) slider:not(:disabled) {
  background-color: #fff7fa;
  background-image: linear-gradient(123deg,transparent 30%,rgba(255,255,255,.45) 32%,transparent 62%),
    linear-gradient(to bottom,#fffafe,#fff8fa 28%,#f3e7ef 48%,#c6b2c5 61%,#f1dce6 87%,#a88492);
  border-color: #fff4fa;
  box-shadow: inset 0 0 0 1px #fff3f8,0 0 0 1px #4b1227,0 1px 3px 1px rgba(3,2,11,.78);
}
switch:hover:not(:disabled) > slider, switch:hover:checked:not(:disabled) > slider {
  background-image: linear-gradient(to bottom,#fff,#fff8fc 62%,#facedc);
  box-shadow: 0 0 0 1px #fa92ac,0 0 4px rgba(236,59,110,.64);
}
scale:not(.color) trough:not(:disabled), progressbar trough:not(:disabled) {
  background-image: linear-gradient(to bottom,#161322,#44344a);
  box-shadow: inset 0 1px 2px #020207, 0 1px rgba(255,234,246,.15);
}
scale:not(.color) trough highlight:not(:disabled), progressbar trough progress:not(:disabled) {
  background-image: linear-gradient(to bottom,#ffb8cb,#ff4474 22%,#ff0051 58%,#cf0038 76%,#ff3463);
  box-shadow: 0 0 4px rgba(255,0,73,.4);
}
scale.vertical:not(.color) trough highlight:not(:disabled), progressbar.vertical trough progress:not(:disabled) {
  background-image: linear-gradient(to right,#ffb8cb,#ff4474 22%,#ff0051 58%,#cf0038 76%,#ff3463);
}
scale:not(.color):not(.marks-before):not(.marks-after) slider:not(:disabled) {
  box-shadow: inset 0 0 0 1px #fff4fb, 0 0 0 1px #4e0623, 0 0 0 2px #ff2e63, 0 1px 4px 2px rgba(30,0,11,.71);
}
scale:not(.color):not(.marks-before):not(.marks-after) slider:hover:not(:disabled) {
  box-shadow: inset 0 0 0 1px #fff4fb, 0 0 0 2px #ff6f96, 0 0 0 6px rgba(240,22,109,.25);
}
check:not(:disabled):not(:checked):not(:indeterminate), radio:not(:disabled):not(:checked):not(:indeterminate) {
  background-image: linear-gradient(to bottom,#06070d,#211521);
  border-color: #bc6582;
  box-shadow: inset 0 0 0 1.25px #bf647e,0 1px rgba(245,214,238,.1);
}
check:checked:not(:disabled), radio:checked:not(:disabled),
check:indeterminate:not(:disabled), radio:indeterminate:not(:disabled) {
  color: #ffffff;
  background-image: linear-gradient(117deg,rgba(255,214,244,.16),transparent 50%),
     linear-gradient(to bottom,#e70048,#bd073b 49%,#990631 65%,#b8053c);
  border-color: #ff7292;
  box-shadow: inset 0 0 0 1px #ff517b, inset 0 1px #ffb4c9,0 0 3px rgba(213,18,81,.4);
}
button:FOCUS_VISIBLE:not(:disabled):not(.titlebutton), switch:FOCUS_VISIBLE:not(:disabled),
checkbutton:FOCUS_VISIBLE:not(:disabled), row:FOCUS_VISIBLE:not(:disabled),
scale:FOCUS_VISIBLE:not(:disabled) trough, notebook tab:FOCUS_VISIBLE {
  outline: 2px solid #ffb1c6;
  outline-offset: -2px;
}
scale:FOCUS_VISIBLE:not(:disabled) trough, switch:FOCUS_VISIBLE:not(:disabled),
checkbutton:FOCUS_VISIBLE:not(:disabled) { outline-offset: 2px; }

popover > contents, menu {
  background-color: #13121b;
  background-image: linear-gradient(140deg,#231c28,#13121b 27%,#100e16);
  box-shadow: inset 0 1px #805166, 0 0 0 1px #9a2047, 0 0 9px rgba(255,0,81,.23),0 6px 16px rgba(0,0,0,.48);
}
popover.menu modelbutton:hover, menu menuitem:hover:not(:disabled) {
  background-color: #59122a;
  background-image: linear-gradient(to bottom,#651732,#431024);
  color: #fff8fb;
  box-shadow: inset 0 1px rgba(255,132,167,.29),inset 0 -1px rgba(255,28,94,.46);
}
notebook > header > tabs > tab:checked {
  background-image: linear-gradient(to bottom,rgba(180,60,109,.03),rgba(218,29,88,.15));
  box-shadow: inset 0 -2px #ff3369, inset 0 -3px #841637;
}
/* Prism • fixed optical details beside the adaptive center of each selection. */
.navigation-sidebar > row:selected:not(:backdrop):not(:disabled):not(:active),
.sidebar row:selected:not(:backdrop):not(:disabled):not(:active) {
  background-image: url("blackout/vents.svg"), url("blackout/ribbon.svg"),
      linear-gradient(119deg, #8b0a33, #570a24 50%, #330d20 51%, #670924);
  background-position: 94% 100%, center, center;
  background-size: 26px 8px, 100% 100%, 100% 100%;
  background-repeat: no-repeat;
}
.navigation-sidebar > row:selected:dir(rtl):not(:backdrop):not(:disabled):not(:active),
.sidebar row:selected:dir(rtl):not(:backdrop):not(:disabled):not(:active) {
  background-position: 6% 100%, center, center;
}
.navigation-sidebar > row:selected:hover:not(:backdrop):not(:disabled),
.sidebar row:selected:hover:not(:backdrop):not(:disabled) {
  box-shadow: inset 0 0 0 1px #ff98ba, inset 0 -2px #ff3564, 0 0 6px rgba(219,10,61,.41);
}
.navigation-sidebar > row:active:not(:disabled), .sidebar row:active:not(:disabled) {
  background-image: linear-gradient(to bottom,#3e071c,#80092b);
  box-shadow: inset 0 3px 5px #140611, inset 0 -1px #ff7c9b;
  color: white;
}
.sidebar row:not(:selected):not(:disabled) image, .navigation-sidebar > row:not(:disabled):not(:selected) image {
  -gtk-icon-shadow: 0 1px 1px #03030a, 0 0 4px rgba(242,60,114,.22);
}
.sidebar separator, .navigation-sidebar > separator {
  background-image: linear-gradient(to right,transparent,#8d2744 12%,#ff3162 13%,#540f24 17%,#4e3043 49%,#6a4048 82%,transparent);
}
headerbar .nautilus-pathbar:not(:backdrop), headerbar .path-bar:not(:backdrop),
headerbar .path-bar-box:not(:backdrop), headerbar .location-bar:not(:backdrop) {
  background-image: url("blackout/inlay.svg"), url("blackout/brushed.svg"),
    linear-gradient(118deg,rgba(207,10,55,.23),transparent 35%,rgba(244,179,216,.085) 35.3%,transparent 54%,rgba(202,215,233,.09) 55%,transparent 74%),
    linear-gradient(to bottom,#190a12,#1d141c 44%,#100d16 48%,#110e15 80%,#301423);
  background-repeat: no-repeat, repeat, no-repeat, no-repeat;
  background-position: center top, left top, center, center;
  background-size: 130px 12px, 113px 32px, 100% 100%, 100% 100%;
  box-shadow: inset 0 0 0 1px #a03957,inset 0 2px 4px #090610,inset 0 -1px #ff395a,0 1px #040309;
}
headerbar button.flat:not(.titlebutton):not(.close):not(.maximize):not(.minimize):not(:disabled):not(.destructive-action):not(.suggested-action):not(:active):not(:hover):not(:checked) {
  background-image: linear-gradient(to bottom,rgba(224,211,237,.078),rgba(159,152,172,.025) 48%,rgba(5,3,9,.19) 49%,rgba(5,3,9,.38));
  box-shadow: inset 0 1px rgba(255,229,248,.2), inset 0 -1px rgba(230,75,121,.28);
}
headerbar button.flat:not(.titlebutton):not(.close):not(.maximize):not(.minimize):not(:disabled):not(.destructive-action):not(.suggested-action):active {
  background-image: linear-gradient(to bottom,#2c0917,#700326);
  box-shadow: inset 0 2px 4px #09050c, inset 0 -1px #ff9bb6;
}
headerbar .title:not(:backdrop), headerbar .window-title:not(:backdrop) {
  color: #ff7393;
  text-shadow: 0 1px #100309,0 0 6px rgba(255,11,64,.45);
}
/* The lower inlay stays below the baseline and the native clear icon. */
entry:not(:disabled):not(.error):not(.warning), searchentry:not(:disabled):not(.error):not(.warning) {
  background-image: linear-gradient(119deg,rgba(142,51,95,.16),transparent 22%,transparent 59%,rgba(218,215,244,.05) 59.4%,transparent 76%),
                    linear-gradient(to bottom,#06060a,#11101b 59%,#221521);
  box-shadow: inset 0 0 0 1px #ac6681, inset 0 3px 5px #060309, 0 1px rgba(255,202,241,.15);
}
entry:hover:not(:disabled):not(.error):not(.warning), searchentry:hover:not(:disabled):not(.error):not(.warning) {
  box-shadow: inset 0 0 0 1px #f584a1, inset 0 3px 5px #060309;
}
entry:FOCUS_ENTRY:not(:disabled):not(.error):not(.warning), searchentry:FOCUS_ENTRY:not(:disabled):not(.error):not(.warning) {
  background-image: url("blackout/ruler.svg"),linear-gradient(119deg,rgba(230,0,75,.08),transparent 48%,rgba(225,200,248,.06) 49%,transparent 72%),
                    linear-gradient(to bottom,#06050a,#140d18 60%,#320a1c);
  background-size: 24px 4px, 100% 100%, 100% 100%;
  background-position: left bottom, center, center;
  background-repeat: repeat-x, no-repeat, no-repeat;
  box-shadow: inset 0 0 0 1px #ff93af, inset 0 -2px #ff0c4a, 0 0 0 1px #f50042,0 0 6px rgba(248,0,61,.46);
}
button.suggested-action:not(.flat):not(:disabled):not(:active) {
  background-image: url("blackout/ribbon.svg"),url("blackout/brushed.svg"),
      linear-gradient(to bottom,#a4002e,#ab022f 44%,#820225 49%,#740529 77%,#93092e);
  background-size: 100% 100%,113px 32px,100% 100%;
  background-repeat: no-repeat,repeat,no-repeat;
}
button.suggested-action:hover:not(.flat):not(:disabled):not(:active) {
  box-shadow: inset 0 0 0 1px #ff97af,inset 0 -2px #fa144b,0 0 8px rgba(236,14,76,.58);
}
button.destructive-action:not(.flat):not(:disabled):not(:active) {
  color: #fff9f5;
  background-image: linear-gradient(to bottom,#9c321f,#842421 44%,#6d1819 49%,#801b23);
  box-shadow: inset 0 0 0 1px #ed5845, inset 0 1px #ff9178, 0 1px 3px rgba(0,0,0,.6);
}
button.destructive-action:hover:not(.flat):not(:disabled):not(:active) {
  box-shadow: inset 0 0 0 1px #ffbc9b, inset 0 -2px #ff7855, 0 0 6px rgba(255,78,34,.39);
}
button.destructive-action:active:not(.flat):not(:disabled) {
  color: #ffffff;
  background-image: linear-gradient(to bottom,#3a110a,#8a2516);
  box-shadow: inset 0 2px 5px #290b08, inset 0 -1px #ff9271;
}
/* Matching metal thumbs, illuminated tracks and engraved scales. */
switch:not(:disabled):not(:checked), switch:checked:not(:disabled) {
  background-image: linear-gradient(115deg,transparent 34%,rgba(215,181,202,.13) 35%,transparent 62%),linear-gradient(to bottom,#06060e,#211825 55%,#413040);
  background-size: 100% 100%,100% 100%;
  background-position: center;
  background-repeat: repeat-x, no-repeat;
}
switch:checked:not(:disabled) {
  background-image: linear-gradient(113deg,transparent 29%,rgba(255,194,218,.18) 30%,transparent 44%,rgba(255,187,211,.24) 46%,transparent 62%),linear-gradient(to bottom,#68011c,#d50239 43%,#f4124c 61%,#870d30);
}
switch:not(:disabled) > slider, switch:checked:not(:disabled) > slider,
scale:not(.color):not(.marks-before):not(.marks-after) slider:not(:disabled) {
  background-image: url("blackout/thumb.svg");
  background-size: 100% 100%;
  background-position: center;
  background-repeat: no-repeat;
}
switch:hover:not(:disabled) > slider, switch:hover:checked:not(:disabled) > slider,
scale:not(.color):not(.marks-before):not(.marks-after) slider:hover:not(:disabled) {
  background-image: url("blackout/thumb.svg");
  box-shadow: 0 0 0 1px #ffccda, 0 0 0 2px #ff1351, 0 0 7px 2px rgba(247,21,92,.56);
}
switch:active:not(:disabled) > slider, switch:active:checked:not(:disabled) > slider,
scale:not(.color):not(.marks-before):not(.marks-after) slider:active:not(:disabled) {
  box-shadow: 0 0 0 1px #fff1f4, 0 0 0 2px #f90835,inset 0 2px 4px #480923;
}
scale.horizontal:not(.color) trough highlight:not(:disabled), progressbar.horizontal trough progress:not(:disabled) {
  background-image: url("blackout/ruler.svg"),linear-gradient(to bottom,#ffc0cf,#ff6482 28%,#ff0051 48%,#e6003c 80%,#ff5676);
  background-size: 24px 100%,100% 100%;
  background-repeat: repeat-x,no-repeat;
}
scale.vertical:not(.color) trough highlight:not(:disabled), progressbar.vertical trough progress:not(:disabled) {
  background-image: url("blackout/ruler-v.svg"),linear-gradient(to right,#ffc0cf,#ff6482 28%,#ff0051 48%,#e6003c 80%,#ff5676);
  background-size: 100% 24px,100% 100%;
  background-repeat: repeat-y,no-repeat;
}
check:not(:disabled):not(:checked):not(:indeterminate), radio:not(:disabled):not(:checked):not(:indeterminate) {
  background-image: linear-gradient(130deg,#351124,#090913 37%,#1d1622 68%,#38202b);
  box-shadow: inset 0 0 0 1.5px #df819d, 0 1px #080810;
}
check:checked:not(:disabled), check:indeterminate:not(:disabled), radio:checked:not(:disabled), radio:indeterminate:not(:disabled) {
  background-image: linear-gradient(120deg,transparent 28%,rgba(248,231,244,.18) 29%,transparent 42%),
     linear-gradient(to bottom,#e51a4d,#bd0034 40%,#840729 51%,#9e0c39 90%,#d2003b);
  box-shadow: inset 0 0 0 1px #ff90aa,inset 0 2px #ff3662, inset 0 -2px #e90d41, 0 0 4px rgba(224,12,62,.36);
}
checkbutton:hover:not(:disabled) check:not(:disabled), checkbutton:hover:not(:disabled) radio:not(:disabled), radiobutton:hover:not(:disabled) radio:not(:disabled) {
  box-shadow: inset 0 0 0 1.5px #ffccda, 0 0 0 1px #e52456,0 0 6px rgba(255,24,87,.65);
}
checkbutton:active:not(:disabled) check:not(:disabled), checkbutton:active:not(:disabled) radio:not(:disabled), radiobutton:active:not(:disabled) radio:not(:disabled) {
  background-image: linear-gradient(to bottom,#400419,#940a31);
  box-shadow: inset 0 2px 3px #350413, inset 0 -1px #ffacc0;
}
scrollbar slider:not(:disabled) {
  background-image: linear-gradient(to bottom,#c74d72,#a81b45 12%,#d43161 50%,#a61143 85%,#db5576);
}
scrollbar slider:hover:not(:disabled) {
  background-image: linear-gradient(to bottom,#ff8eab,#f1194d 20%,#ff5273 50%,#f1194d 80%,#ff8eab);
}
scrollbar slider:active:not(:disabled) { background-image: linear-gradient(to bottom,#ffd1dd,#ff6391); }
notebook > header > tabs > tab:hover:not(:checked):not(:disabled), tabbar tab:hover:not(:selected):not(:disabled) {
  color: #ffadc3;
  background-image: linear-gradient(to bottom,#3d202c,#1c141f);
  box-shadow: inset 0 1px #86435e,inset 0 -1px #d23161;
}
notebook > header > tabs > tab:checked, tabbar tab:selected {
  color: #fff6fa;
  background-image: url("blackout/inlay.svg"),linear-gradient(to bottom,#530d22,#380e1f 49%,#260916 51%,#491122);
  background-repeat: no-repeat,no-repeat;
  background-size: 130px 12px,100% 100%;
  background-position: center top, center;
  box-shadow: inset 0 0 0 1px #a12649, inset 0 -2px #ff3564, inset 0 1px #ed7195;
}
headerbar:backdrop .title, headerbar:backdrop .window-title, headerbar:backdrop windowtitle {
  color: #ea8599;
  opacity: 1;
  text-shadow: 0 1px #03040a;
}
headerbar:backdrop windowcontrols > button.image-button, headerbar:backdrop button.titlebutton { opacity: 1; }
switch:not(:checked):not(:disabled) {
  box-shadow: inset 0 0 0 1.35px #d0839b, 0 1px rgba(225,226,255,.14);
}
switch:not(:checked):hover:not(:disabled) {
  box-shadow: inset 0 0 0 1.5px #ffcdde, 0 0 4px rgba(233,44,94,.55);
}
"""
MODERN="""
entry > text > placeholder, searchentry > text > placeholder {
  color: #c7b7c8;
  opacity: 1;
}

gridview.view > child:selected:not(:backdrop):not(:disabled), listview.view > row:selected:not(:backdrop):not(:disabled) {
  background-color: #791031;
  background-image: linear-gradient(120deg,rgba(255,110,162,.11),transparent 42%,rgba(237,127,157,.11) 43%,transparent 62%),
      linear-gradient(to bottom,#800c31,#520e29);
  box-shadow: inset 0 0 0 1px #cd235d, inset 0 1px #f05b86;
  color: #fff8fa;
}
gridview.view > child:focus-visible, listview.view > row:focus-visible {
  outline: 2px solid #ffb1c6;
  outline-offset: -2px;
}
windowcontrols > button.image-button:focus-visible { outline: 2px solid #ffc1cb; outline-offset: -1px; }
.boxed-list, .card {
  box-shadow: 0 0 0 1px rgba(7,6,12,.75),inset 0 1px rgba(255,201,233,.18),inset 0 -1px rgba(200,54,104,.14),0 2px 5px rgba(0,0,0,.18);
}
.boxed-list > row.activatable:hover:not(:selected):not(:disabled) {
  background-color: #28202e;
  background-image: linear-gradient(to bottom,#352333,#261b2b);
}

/* Settings groups, preferences and the file browser. Leave semantic rows alone. */
preferencesgroup > box > box > label.heading, preferencesgroup > box > box > box > label.heading {
  color: #ff809a;
  text-shadow: 0 1px #08030a, 0 0 4px rgba(255,24,71,.31);
}
list.boxed-list:not(.transparent), list.boxed-list-separate > row:not(:selected):not(.error):not(.warning):not(.success), preferencesgroup .card:not(.flat):not(button) {
  background-color: #14131b;
  background-image: url("blackout/inlay.svg"),url("blackout/brushed.svg"),
    linear-gradient(119deg,rgba(157,46,82,.1),transparent 34%,rgba(174,155,180,.039) 34.2%,transparent 49%),
    linear-gradient(to bottom,#1e1821,#14121a 48%,#121118);
  background-size: 130px 12px,113px 32px,100% 100%,100% 100%;
  background-repeat: no-repeat,repeat,no-repeat,no-repeat;
  background-position: center top, left top, center, center;
  box-shadow: 0 0 0 1px #07060c, inset 0 0 0 1px #563345,
    inset 0 1px #a8586d, inset 0 -1px #392334,0 2px 4px rgba(0,0,0,.44);
}
list.boxed-list:not(.transparent):backdrop, list.boxed-list-separate > row:backdrop:not(:selected):not(.error):not(.warning):not(.success), preferencesgroup .card:not(.flat):not(button):backdrop {
  background-image: linear-gradient(to bottom,#201d26,#15141b);
  box-shadow: inset 0 0 0 1px #483744, 0 1px 2px rgba(0,0,0,.33);
}
list.boxed-list-separate > row:not(:selected):not(:disabled):not(.error):not(.warning):not(.success) .title,
.boxed-list > row:not(:selected):not(:disabled):not(.error):not(.warning):not(.success) .title {
  color: #ff7794;
}
list.boxed-list-separate > row:not(:selected):not(:disabled):not(.error):not(.warning):not(.success) .subtitle,
.boxed-list > row:not(:selected):not(:disabled):not(.error):not(.warning):not(.success) .subtitle {
  color: #cec1d1;
}
.boxed-list > row:not(:last-child):not(:selected):not(:disabled) {
  border-bottom-color: #493443;
}
list.boxed-list-separate > row.activatable:hover:not(:selected):not(:disabled):not(.error):not(.warning):not(.success),
.boxed-list > row.activatable:hover:not(:selected):not(:disabled):not(.error):not(.warning):not(.success) {
  background-image: linear-gradient(118deg,rgba(255,32,92,.07),transparent 42%,rgba(255,200,248,.05) 42.3%,transparent 57%),
    linear-gradient(to bottom,#392432,#261925);
  box-shadow: inset 0 0 0 1px #7b3652, inset 0 1px #db6183, inset 0 -1px #a7254b;
}
list.boxed-list-separate > row.activatable:active:not(:selected):not(:disabled):not(.error):not(.warning):not(.success),
.boxed-list > row.activatable:active:not(:selected):not(:disabled):not(.error):not(.warning):not(.success) {
  background-image: linear-gradient(to bottom,#230812,#601021);
  box-shadow: inset 0 2px 4px #0c0206, inset 0 -1px #ff4978;
}
list.boxed-list-separate > row.activatable:active:not(:selected):not(:disabled):not(.error):not(.warning):not(.success) .title,
.boxed-list > row.activatable:active:not(:selected):not(:disabled):not(.error):not(.warning):not(.success) .title { color: #fff8fb; }
list.boxed-list-separate > row:focus-visible:not(:disabled),
.boxed-list > row:focus-visible:not(:disabled), tabbar tab:focus-visible:not(:disabled) {
  outline: 2px solid #ffb6ca;
  outline-offset: -2px;
}
gridview.view > child:hover:not(:disabled):not(:selected), listview.view > row:hover:not(:disabled):not(:selected) {
  color: #ff839d;
  background-image: linear-gradient(to bottom,#2f1b29,#1c121b);
  box-shadow: inset 0 0 0 1px #9f284d,inset 0 1px #fc80a8;
}
gridview.view > child:selected:not(:backdrop):not(:disabled), listview.view > row:selected:not(:backdrop):not(:disabled) {
  background-image: url("blackout/inlay.svg"),url("blackout/ribbon.svg"),linear-gradient(to bottom,#71092d,#490e20);
  background-position: center top, center, center;
  background-repeat: no-repeat;
  background-size: 130px 12px, 100% 100%, 100% 100%;
  box-shadow: inset 0 0 0 1px #db3459,inset 0 1px #ffadbe,inset 0 -2px #f91149;
}
gridview.view > child:active:not(:disabled), listview.view > row:active:not(:disabled) {
  background-image: linear-gradient(to bottom,#390d1c,#60061f);
  color: #fff8fb;
  box-shadow: inset 0 2px 4px #100309,inset 0 -1px #ff6d91;
}
/* GTK can dim a title twice. Keep labels legible on inactive panes while the
   separate inactive lamps, bevels and dividers soften the window chrome. */
headerbar:backdrop > windowhandle,
toolbarview > .top-bar:backdrop > windowhandle {
  filter: none;
}
/* Secondary status values in Settings (such as an app's notification state). */
list.boxed-list > row:not(:disabled):not(.error):not(.warning):not(.success) label.dim-label,
list.boxed-list > row:not(:disabled):not(.error):not(.warning):not(.success) label.dimmed,
list.boxed-list-separate > row:not(:disabled):not(.error):not(.warning):not(.success) label.dim-label,
list.boxed-list-separate > row:not(:disabled):not(.error):not(.warning):not(.success) label.dimmed {
  color: #d4bdca;
  opacity: 1;
}
"""

def header(rail,active):
    """Use all original selectors, including the high-specificity CSD exceptions."""
    if active:
        base='#3a212e,#1b151e 26%,#17151e 46%,#0a090f 48%,#0e0d13 73%,#2e0b1c'
        sweep='rgba(244,32,90,.155),transparent 21%,rgba(250,234,255,.019) 46%,rgba(249,233,255,.11) 46.3%,transparent 59%,rgba(246,226,255,.053) 59.3%,transparent 61%,rgba(242,217,244,.015) 87%,rgba(246,25,97,.068)'
    else:
        base='#25222d,#181721 36%,#14131c 52%,#0d0e15 79%,#18151e'
        sweep='rgba(219,198,225,.04),transparent 35%,transparent 46%,rgba(249,233,255,.038) 46.3%,transparent 61%'
    prefix=rail.split('header-')[0]
    engraving=f'url("{prefix}engraving.svg")' if active else 'none'
    return f'''  background-image: url("{rail}"), {engraving}, url("{prefix}brushed.svg"),
      linear-gradient(116deg,{sweep}),
      linear-gradient(to bottom,{base});
  background-position: center bottom, center top, left top, center, center;
  background-size: 32px 10px, 192px 11px, 113px 32px, 100% 100%, 100% 100%;
  background-repeat: repeat-x, repeat-x, repeat, no-repeat, no-repeat;'''

MARKER='/* Scarlet Protocol 10.8 • Prism */'
END='/* end Prism */'
import switchgear
COMMON += switchgear.COMMON
MODERN += switchgear.MODERN

def build_style(path):
    src=path.read_text()
    src=src.replace('/* Scarlet Protocol 10.7 • Ruby Glass */',MARKER).replace('/* end Ruby Glass */',END)
    src=re.sub(re.escape(MARKER)+'.*?'+re.escape(END)+'\n?','',src,flags=re.DOTALL)
    isgtk3=path.parent.name=='gtk-3.0'
    rule=r'(?m)^([ \t]*)background-image: url\("([^"\n]*header-(?:slit|rail)-(active|inactive)\.svg)"\)[^;]+;(?:\n[ \t]*background-(?:position|repeat|size): [^;]*;)*'
    def material(m):
        paint=header(m[2],m[3]=='active')
        return '\n'.join(m[1]+line[2:] for line in paint.splitlines())
    src,n=re.subn(rule,material,src)
    # Nested @media declarations can have deeper indentation. Each rule must
    # specify exactly five matching layer sizes, positions and repeat styles.
    for block in re.findall(r'\{([^{}]*header-(?:slit|rail)-[^{}]*)\}',src):
        for prop in ('size','position','repeat'):
            values=re.findall('background-'+prop+r':([^;]+);',block)
            if len(values)!=1 or len(values[0].split(','))!=5:
                raise ValueError(f'Incomplete header background-{prop} in {path}')
    if n<2: raise ValueError(f'Unrecognized header rules in {path}')
    if path.name=='frame-gtk4.css':
        return src.replace('Afterglow Classic Slits','Prism Classic Slits').replace('Ruby Glass Classic Slits','Prism Classic Slits')
    if isgtk3:
        css=COMMON.replace('FOCUS_VISIBLE','focus').replace('FOCUS_ENTRY','focus')
        css=css.replace('url("blackout/','url("../gtk-4.0/blackout/')
        css+='''headerbar button.titlebutton:focus { outline: 2px solid #ffc1cb; outline-offset: -1px; }
'''
    else:
        css='@media (not (prefers-contrast: more)) {\n'+COMMON.replace('FOCUS_VISIBLE','focus-visible').replace('FOCUS_ENTRY','focus-within')+MODERN+'}\n'
    return src.rstrip()+'\n\n'+MARKER+'\n'+css+END+'\n'

def build(root):
    if root.is_symlink(): raise ValueError('Expected a standalone staging directory')
    gtk3=root/'gtk-3.0'
    gtk4=root/'gtk-4.0'
    art=gtk4/'blackout'
    keys=gtk4/'controls'
    for directory in [gtk3,gtk4,art,keys]:
        if not directory.is_dir() or directory.is_symlink():
            raise ValueError(f'Expected a standalone staging directory at {directory}')
    out={}
    for css in (gtk3/'gtk.css',gtk4/'gtk.css',gtk4/'libadwaita.css',art/'frame-gtk4.css'):
        out[css]=build_style(css)
    for state in ('active','inactive'):
        for kind in ('frame','slit','rail'):
            label='frame' if kind=='frame' else 'header-'+kind
            out[art/f'{label}-{state}.svg']=edge(state,kind)
    for role in ('close','maximize','minimize','restore'):
        for state in ('active','inactive','hover','pressed'):
            out[keys/f'{role}-{state}.svg']=control(role,state)
    for name,content in materials().items(): out[art/(name+'.svg')]=content
    for name,content in switchgear.surfaces().items(): out[art/(name+'.svg')]=content
    out[art/'brushed.svg']=grain()
    out[art/'ignition.svg']=ignition()
    out[art/'ribbon.svg']=selection()
    for path in out:
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink!=1)):
            raise ValueError(f'Unsafe staging target {path}')
    touched=0
    for path,content in out.items():
        if not path.exists() or path.read_text()!=content:
            path.write_text(content)
            touched+=1
    print(f'Prism • {len(out)} source files, {touched} changed')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('theme',type=Path,help='Path to staged Scarlet-Protocol-10-GNOME theme')
    build(parser.parse_args().theme)
