#!/usr/bin/env python3
"""Generate the native GNOME Shell textures for Scarlet Protocol 10.8."""
import argparse
from pathlib import Path
from xml.etree import ElementTree as ET

def num(x):
    return f'{x:.3f}'.rstrip('0').rstrip('.') if isinstance(x,float) else str(x)

def attrs(**kw):
    return ''.join(f' {k.replace("_","-")}="{num(v)}"' for k,v in kw.items() if v is not None)
def rect(x,y,w,h,c,r=0,a=1,**extra):
    return f'<rect{attrs(x=x,y=y,width=w,height=h,rx=r or None,fill=c,opacity=a if a!=1 else None,**extra)}/>'
def path(d,c,a=1):
    return f'<path{attrs(d=d,fill=c,opacity=a if a!=1 else None)}/>'
def line(d,c,w=1,a=1,**kw):
    return f'<path{attrs(d=d,stroke=c,stroke_width=w,opacity=a if a!=1 else None,**kw)} fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
def oval(x,y,rx,ry,c,a=1):
    return f'<ellipse{attrs(cx=x,cy=y,rx=rx,ry=ry,fill=c,opacity=a if a!=1 else None)}/>'
def use(name):
    return f'url(#{name})'
def group(s,**kw):
    return f'<g{attrs(**kw)}>{s}</g>'
def grad(name,stops,angle='v',**kw):
    kind='linearGradient'
    if angle=='r':kind='radialGradient'
    elif angle=='h':kw.update(x1=0,y1=0,x2=1,y2=0)
    elif angle=='d':kw.update(x1=0,y1=0,x2=1,y2=1)
    elif angle=='v':kw.update(x1=0,y1=0,x2=0,y2=1)
    s=f'<{kind} id="{name}"{attrs(**kw)}>'
    for i,stop in enumerate(stops):
        if isinstance(stop,str):stop=(i/(len(stops)-1),stop)
        t,c,*o=stop
        s+=f'<stop{attrs(offset=t,stop_color=c,stop_opacity=o[0] if o else None)}/>'
    return s+f'</{kind}>'
def flare(name,c='#ff0047',strength=.9):
    return grad(name,[(0,c,strength),(.38,c,strength*.56),(1,c,0)],'r')
def finish(folder,name,w,h,defs,s):
    data=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
          f'<title>Scarlet Protocol 10.8 • Prism • {name}</title>\n'
          f'<defs>{defs}</defs>\n{s}\n</svg>\n')
    ET.fromstring(data)
    (folder/(name+'.svg')).write_text(data,encoding='utf-8')

def slits(x,y,z=1,lit=True):
    """Alternating bright and occluded cuts in the same shape as the lamps."""
    a=''
    for i in range(3):
        a+=path(f'M{4*i+3} 0 h3 l-3 7 h-3Z','#09030b')
        a+=line(f'M{4*i+1.52} 5.95l2.14 -4.9','#ff2156' if lit else '#9e748c',1.64)
        a+=line(f'M{4*i+3.1} 2.3l.55 -1.25','#fff9fc' if lit else '#e9cdcd',.78)
        a+=line(f'M{4*i+.58} 6.54h2.2','#ff6276' if lit else '#4d3943',.62)
    return group(a,transform=f'translate({x} {y}) scale({z})')

def polished(x,y,left=True):
    relief=path('M0 7 L7 0 H20L17 3H9L3 9V17L0 20Z','#0a050d',.92)
    relief+=line('M.8 18V7.8L7.8 .8H18','#ffe6e9',1.55,.73)
    relief+=line('M2.4 15.5V9L9 2.4H15.5','#ff1748',1.32)
    relief+=path('M4.6 10L10 4.6H14L4.6 14Z','#ff7995',.86)
    relief+=line('M5 12L12 5','#ffebf2',.72)
    return group(relief,transform=f'translate({x} {y}) scale({1 if left else -1} 1)')

def panel(folder):
    w,h=512,36
    defs=grad('graphite',[(0,'#531128'),(.12,'#200c18'),(.18,'#28202a'),(.36,'#15121b'),
                           (.51,'#100e14'),(.53,'#0c0b11'),(.75,'#0e0b12'),(.89,'#26101d'),(1,'#600522')])
    defs+=grad('prism',['#820127','#ed0039','#ff2f60','#ff86a2','#ff244f','#e10045','#630428'],'h')
    defs+=grad('filament',[(0,'#ff3b68'),(.16,'#ff8ba0'),(.29,'#ffe9ed'),(.44,'#ff688e'),(.78,'#ff3561'),(1,'#ffa6b9')],'h')
    defs+=grad('metal',['#08070c','#978b9e','#1d1623','#16121d','#615668','#0e0b11'])
    defs+=flare('hot','#ff074e',.58)+flare('silver','#e3d7e5',.35)
    defs+=grad('film',[(0,'#fbb3ca',0),(.37,'#ffc9df',.09),(.44,'#6d5b69',.08),(1,'#b58b9d',0)],'h')
    s=rect(0,0,w,h,use('graphite'))
    s+=path('M0 6 H512 V13 C405 8 350 21 242 16 S95 9 0 13Z',use('film'))
    for k in range(6):
        s+=line(f'M-1 {21+k*1.3:g} C170 {27+k*.7:g} 267 {15+k*1.8:g} 513 {21+k*1.3:g}',use('film'),.55,.64)
    s+=oval(167,8,155,8,use('silver'),.26)+oval(380,30,121,14,use('hot'),.13)
    for i in range(1,5):
        s+=line(f'M{60+i*4} 11 L{46+i*4} 24','#edf1ff',.5,.032)
    defs+=grad('trace',[(0,'#ff2659',0),(.19,'#ff1b52',.26),(.47,'#ff7092',.43),
                       (.65,'#f52b5a',.23),(1,'#f00e51',0)],'h')
    for k in range(5):
        s+=line(f'M92 {29-k*.85:g} C216 {26-k*.24:g} 240 {9+k*.68:g} 389 {7+k*1.18:g}',use('trace'),.81,.66-k*.04)
        s+=line(f'M301 {28-k*.9:g} Q366 {28-k*1.3:g} 463 {15-k*2.5:g}',use('trace'),.68,.38)
    s+=oval(259,14,40,3,use('hot'),.16)+oval(391,23,52,2.5,use('silver'),.27)
    # Tensioned carbon weave below the smoked top lens.
    defs+='''<pattern id="carbon" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(28)"><path d="M0 1h4M4 5h4" stroke="#c9b4c3" stroke-width="1.6" opacity=".62"/><path d="M0 3h4M4 7h4" stroke="#040207" stroke-width="2"/></pattern>'''
    s+=rect(0,7,512,22,use('carbon'),a=.085)
    for x in range(0,512,128):
        # Inset trapezoidal titanium tabs, each with a recessed red core.
        a=path('M0 3H86L80 9H45L43 11H22L20 9H6Z','#08060d',.93)
        a+=line('M0 4L5 9H19L21 11H43L45 9H80L85 4','#9f6178',.8,.48)
        a+=line('M22 9H41','#ff1148',1.2,.91)
        a+=line('M23 9H32','#ffe3eb',.68,.9)
        for i in range(3):
            a+=line(f'M{53+i*4} 8l2-3','#bb7a90',.94,.73)
        s+=group(a,transform=f'translate({x+21} 0)')
        s+=group(a,transform=f'translate({x+107} 36) scale(-1 -1)')
    # A bright edge is uninterrupted by buttons. Cuts recur every 32 logical px.
    edge=rect(0,0,w,1,'#52051c')+rect(0,1,w,3,'#260010')
    edge+=rect(0,4,w,1,'#050409')+rect(0,5,w,1,'#ff7484',a=.12)
    for x in range(0,w,32):
        edge+=rect(x+1,1,30,2.4,use('prism'),1)
        edge+=rect(x+1.6,1,28.8,.84,use('filament'),.4)
        edge+=rect(x+2.25,2.1,27.5,.8,'#ff0042',.36)
        edge+=rect(x+1,3.1,30,.8,'#ff0347',.4,.76)
        edge+=rect(x-1,0,2,7,'#030407',.6)+rect(x+1,2,1,5,use('metal'),.3)
        edge+=line(f'M{x+2.5} 4.5 l2 2 h22 l2 -2','#07050d',.85)
        edge+=line(f'M{x+3.5} 4.8 l1.4 1.4 h21.3 l1.3 -1.4','#ff637e',.66,.38)
        edge+=line(f'M{x+5} 5.4 h9','#ff2149',.64,.41)
        for j in range(3):
            edge+=line(f'M{x+21+j*2.65} 4.8l1.8-3.4','#710023',.95,.9)
            edge+=line(f'M{x+21.6+j*2.65} 4.2l1.46-2.6','#ffb6c4',.58,.92)
        edge+=line(f'M{x+20} 5.2 h5','#ffe3e9',.55,.24)
    for x in (78,311,440):
        edge+=oval(x,2,49,7,use('hot'),.62)+oval(x,1.4,18,1.45,use('silver'))
    # The slot is through the lens. An optical flare must never fill its core.
    for x in range(0,w,32):
        edge+=rect(x-1,0,2,7,'#030407')
    edge+=rect(w-1,0,1,7,'#030407')
    s+=edge+group(edge,transform='translate(0 36) scale(1 -1)')
    finish(folder,'panel',w,h,defs,s)
    for focus in (False,True):
        # Ends stay clear of date, time and indicators even with long clock formats.
        d=grad('rim',['#170712','#9a435d','#251224','#210819','#9c1a44','#14020b'])
        d+=grad('well',['#020207','#131017','#0c0b11','#100e16','#23101c'])
        d+=grad('cover',[(0,'#fff4fd',.20),(.55,'#ffe9f0',.047),(1,'#fff0f6',.083)])
        d+=grad('strip',['#ffb4c4','#ff0b4a','#c00036','#ff3056'])
        d+=flare('hot')+flare('ice','#ffdcec')
        b=rect(0,.55,112,26.9,'#050409',11)+rect(.75,1.2,110.5,25.5,use('rim'),10.1)
        b+=rect(2,2.1,108,23.6,use('well'),9)+rect(3.5,3.45,105,21.1,'#880332' if focus else '#09080f',8)
        b+=path('M4 10 Q5 4 11 4 H101 Q107 4 108 10 C85 6 45 19 4 13Z',use('cover'))
        b+=line('M13 2.6 H99','#fff1f6',.54,.43)
        b+=line('M17 24.5 H95','#ff174d',.7,.58)
        b+=oval(56,24.5,31,2.3,use('hot'),.48)
        b+=oval(48,2.45,24,1.25,use('ice'),.6)
        end=oval(11,14,13,11,use('hot'),.32)
        for i in range(3):
            x=5.6+i*3.15
            end+=line(f'M{x} 17.4 l3.2 -6.8','#050306',3.4)
            end+=line(f'M{x} 17.4 l3.2 -6.8',use('strip'),1.78,.96-i*.09)
            end+=line(f'M{x+2.33} 12.35 l.73 -1.55','#ffe7f2',.79,.88)
        b+=end+group(end,transform='translate(112 0) scale(-1 1)')
        collar=path('M19 3H26L22 10V18L26 25H19L16 19V9Z','#040208',.64)
        collar+=line('M24 3L20 10V18L24 25','#c87087',.8,.74)
        collar+=line('M21 5l-3 5v8l3 5','#ff0043',1.1,.92)
        collar+=oval(19.2,14,1.6,5.7,use('hot'),.68)
        b+=collar+group(collar,transform='translate(112 0) scale(-1 1)')
        finish(folder,'time-active' if focus else 'time',112,28,d,b)


def panel_feedback(folder):
    for on in [False,True]:
        d=grad('core',['#ff91a8','#be0d47','#8a0733','#780527','#e70844'] if on else
                      ['#af617b','#411f32','#281526','#301123','#a62a4d'])
        d+=grad('lip',['#ff9fb8','#ed124d','#95062f','#ff5375'] if on else
                ['#ce6482','#753347','#590e30','#ad3f5e'])
        d+=grad('sheen',[(0,'#fff5fb',.16),(.68,'#fff4fa',.025),(1,'#fff5fb',.075)])
        d+=flare('hot','#ff004c')+flare('white','#fff7f9')
        s=rect(1,3.4,126,29.2,'#05030a',11)
        s+=rect(1.85,4.15,124.3,27.7,use('lip'),10.25)
        s+=rect(2.85,5.15,122.3,25.7,use('core'),9.25)
        s+=path('M4 15Q4 6 14 6H115Q122 6 124 11Q84 9 34 15Q13 17 4 15Z',use('sheen'))
        s+=oval(68,29,40,3,use('hot'),.5)+oval(34,5,19,1.2,use('white'),.65)
        s+=line('M23 29Q64 31 107 29','#ff7995',.81,.61)
        for i in range(3):
            s+=line(f'M{9+i*3.5} 28l1.8-3.5 M{119-i*3.5} 8l-1.8 3.5','#fff4f8' if on else '#ff3561',1.55,.78)
        finish(folder,'panel-pressed' if on else 'panel-hover',128,36,d,s)

def optical_key(folder,kind,state):
    """A single face crosses the whole quick key. GNOME draws its text, icon and arrow."""
    w,h,r={'tile':(186,48,13),'square':(40,40,12),'action':(164,43,12),
           'check':(22,22,7),'charge':(84,39,12),'toggle':(46,26,13)}[kind]
    on=state in ('on','hot')
    over=state in ('hover','hot')
    small=kind in ('check','toggle')
    body={
        'on':['#ff6887','#d51852','#b50841','#a20439','#860027','#7b032e','#e20743'],
        'hot':['#ffb1c4','#e12c59','#ca104d','#ae003e','#a80337','#a10839','#fa0a50'],
        'off':['#514153','#2a222e','#1e1b24','#18151f','#14121b','#19131d','#38202c'],
        'hover':['#795061','#472737','#381b2c','#2d1424','#2a1226','#3c0b24','#962044']
    }[state]
    d=grad('body',list(zip((0,.14,.35,.54,.8,.91,1),body)))
    d+=grad('lip',['#fff5f8','#ff6a88','#ff1449','#a90040','#620325','#ff366b'] if on or over else
               ['#dfcad9','#816a78','#53414f','#37303e','#141119','#635364'])
    d+=grad('lens',[(0,'#fff8fe',.33 if on else .24),(.3,'#fff4f4',.107),(.91,'#e9d2ee',.033),(1,'#fffcfe',.075)])
    d+=grad('sheen',[(0,'#fff5fb',0),(.25,'#fff4fa',.06),(.5,'#fff5fa',.17),(.51,'#fff4fa',0),(1,'#fff5fb',0)],'d')
    d+=grad('bevel',['#06050b','#3a2030' if on else '#16131d','#040309'])
    d+=flare('light','#ff0036' if on else '#b61750',.96)+flare('ice','#fff1ff',.83)
    d+=f'<clipPath id="op">{rect(2.45,2.22,w-4.9,h-5.45,"#fff",r-2.25)}</clipPath>'
    s=rect(0,.2,w,h-.2,'#030308',r)
    s+=rect(.8,.75,w-1.6,h-1.88,use('lip'),r-.8)
    s+=rect(1.7,1.73,w-3.4,h-3.83,use('bevel'),r-1.4)
    s+=rect(2.38,2.12,w-4.76,h-5.34,use('body'),r-2.2)
    g=oval(w*.72,h-3,w*.47,h*.25,use('light'),.57 if on else .22)
    g+=oval(2,h*.29,w*.4,h*.4,use('ice'),.105)
    if not small:
        # The engraved lines stop below the labels and rise into the outside bevel.
        for i in range(4):
            g+=line(f'M{w*.28:.2f} {h-2+i} Q{w*.77:.2f} {h-2.5+i} {w+3} {h*.44+3.1*i:.2f}',
                    '#ff92ac' if on else '#f093b6',.65,.38 if on else .15)
        g+=path(f'M0 {h*.53:.2f} Q{w*.45:.2f} {h*.39:.2f} {w} {h*.58:.2f} L{w} {h} H0Z','#06030a',.088)
        if kind=='tile':
            # Recessed optical channel under the symbol. No separate fake button.
            g+=oval(20,24,27,27,use('light'),.32)
            g+=path('M0 0H38 C33 15 44 33 34 48 H0Z','#180513',.14)
            g+=line('M37 5 C34 18 42 29 35 43','#080611',.9,.55)
            g+=line('M38 5 C35 18 43 29 36 43','#ffdded',.71,.33)
            g+=oval(21.5,24,16.7,16.7,'#10020e',.23)
            g+=line('M8.2 16 A15.8 15.8 0 0 1 34.7 15.6','#0e050e',1.25,.46)
            g+=line('M8.9 32 A15.4 15.4 0 0 0 34 32','#ffd4e0',.93,.37)
            g+=oval(21.2,40.1,13,4,use('light'),.85 if on else .4)
            g+=line('M15.5 39Q21.5 41.5 27.5 39','#ff92ae' if on else '#987584',1.3)
            g+=line('M18.5 40Q21.5 40.8 24.5 40','#fff5f7' if on else '#b997ab',1)
        if w>70:
            g+=path(f'M{w-50} 0H{w-1}L{w-29} {h}H{w-82}Z',use('sheen'),.58)
            g+=path(f'M{w-47} 0H{w-44}L{w-76} {h}H{w-79}Z','#f4e6fa',.045)
    # Curved front glass.
    g+=path(f'M0 0 H{w} V{h*.21:.2f} C{w*.71:.2f} {h*.1:.2f} {w*.66:.2f} {h*.52:.2f} 0 {h*.36:.2f}Z',use('lens'))
    g+=oval(w*.28,2.7,w*.25,1.28,use('ice'),.88)
    g+=oval(w*.68,h-3.5,w*.25,1.8,use('ice'),.63 if on else .22)
    g+=line(f'M2 {h*.69:.2f}Q3 {h-3} {r} {h-3}H{w-r}Q{w-3} {h-3} {w-2} {h*.69:.2f}',
             '#ff5a79' if on or over else '#827488',.9,.62)
    if kind=='tile':
        # Absorbing band under both the title and subtitle, inside the clear rim.
        density=.22 if state=='off' else .115 if state=='hot' else .055
        d+=grad('mask',[(0,'#090411',0),(.16,'#090411',density),(.75,'#090411',density),(1,'#090411',0)])
        g+=rect(38,2.1,146,42.6,use('mask'),9)
    if kind=='tile':
        # Turn the icon recess into a cut fibre-optic ring. A bright outer
        # arc is the state cue. Dark text beds remain free of glints.
        g+=line('M7 27A14.5 14.5 0 0 1 27 10.8M34.5 20A14.5 14.5 0 0 1 15 37.2','#09030b',2.7,.84)
        g+=line('M7 27A14.5 14.5 0 0 1 27 10.8M34.5 20A14.5 14.5 0 0 1 15 37.2',
            '#ffc0cc' if on else '#aa7f95',1.03,.94 if on else .73)
        g+=line('M7 25A14 14 0 0 1 18 10.1M35 22A14 14 0 0 1 28 36','#fff5f7' if on else '#e01249',1.54,.85)
        for a in (36,48,60,216,228,240):
            g+=group(line('M21 7v2.5','#ffe6ea' if on else '#ff5a83',1.18,.96),
                transform=f'rotate({a} 21 24)')
        g+=path('M47 43H126L132 39H150L143 45H46Z','#100713',.49)
        g+=line('M49 43.4H122L127 40.5H144','#ff95ac' if on else '#99516a',.7,.65)
        g+=slits(131,39,.8,on)
        g+=line('M42 3.2H130l3 2.3h15','#ffd7e2',.91,.44)
    elif kind in ('action','charge','square'):
        for j in range(3):
            x=w*.5-5.3+4*j
            g+=line(f'M{x} {h-4.4}l1.9-2.5','#ffcbda' if over or on else '#cf5477',1.4,.82)
        g+=line(f'M4 15V10L10 4H18 M{w-4} {h-15}v5l-6 6h-7','#fff1f5' if on else '#e289aa',.77,.82)
    elif kind=='toggle':
        g+=slits(6 if on else 27,10,.94,on)
    elif kind=='check':
        g+=line('M4.7 10V6L7 3.7H14','#ffe7f2',.8,.74)
    s+=group(g,clip_path=use('op'))
    s+=line(f'M{r} 1.6 H{w-r}', '#fff7f9', .73, .60 if on else .36)
    s+=line(f'M{r} {h-1.65} H{w-r}', '#ff275a' if on else '#765369',.76,.75 if on else .54)
    if state=='hover' or state=='hot':
        s+=rect(.92,.92,w-1.84,h-2.15,'none',r-1,stroke='#ffb5c9' if on else '#ff4774',stroke_width=1.35)
    finish(folder,kind+'-'+state,w,h,d,s)
    if kind=='tile':
        finish(folder,kind+'-'+state+'-rtl',w,h,d,group(s,transform=f'translate({w} 0) scale(-1 1)'))

def slider(folder):
    d=grad('lip',['#0c0910','#302832','#100f14','#8f727e'])
    d+=grad('well',['#030206','#08070d','#100e14','#1e1521'])
    d+=grad('surface',[(0,'#fff8ff',.07),(1,'#ffe5ee',.003)])
    d+=flare('ruby','#ff0048',.8)+flare('pearl','#fff0f4')
    d+=grad('pip',['#af0a3c','#ff5d87','#f4134e'])
    s=rect(.35,.15,341.3,31.4,use('lip'),12)
    s+=rect(1,1,340,29.5,'#050407',11)
    s+=rect(2.15,2.1,337.7,27.1,use('well'),10)
    s+=path('M3 14 Q3 3 12 3 H330 Q338 3 339 12 C245 2 113 16 3 14Z',use('surface'))
    for x in [6.9,335.1]:
        s+=oval(x,16,6.7,12,use('ruby'),.62)
        s+=rect(x-.76,11,1.52,10,use('pip'),.73)
        s+=oval(x,15,1,4.5,use('pearl'),.53)
    for i in range(41):
        x=18+306*i/40
        height=3.65 if i%10==0 else 2.68 if i%5==0 else 1.25
        s+=line(f'M{x} 27.4 v-{height}','#07060a',1.96)
        s+=line(f'M{x} 27.1 v-{height}','#ff6b89' if not i%10 else '#c4a9bc',1.1,.96 if not i%5 else .58)
    s+=line('M12 2.5 H330','#522b3e',.83,.65)
    s+=oval(102,30.45,74,1,use('pearl'),.51)
    for i in range(10):
        x=18+30.6*i
        s+=path(f'M{x:.2f} 6l2-2h27l-2 2z','#ff2a5b' if i in (0,9) else '#b26884',.65 if i in (0,9) else .29)
    s+=line('M168 4H174L171 7.3Z','#ff3462',.8,.87)
    finish(folder,'scale',342,32,d,s)
    d=grad('pearl',['#fff8fc','#ffd6e0','#aa919e','#fce8f2','#fffaff'])
    d+=grad('ring',['#fffafc','#ff819f','#902341','#550824','#f84870'])
    d+=flare('gloss','#ffffff')
    s=oval(10,10,10,10,'#120512')+oval(10,10,9.65,9.65,use('ring'))
    s+=oval(10,10,8.6,8.6,use('pearl'))+oval(9,5.7,7,3.8,use('gloss'))
    s+=line('M4 11 Q5.3 16.5 11 16.4','#fff4f9',.76,.83)
    s+=line('M7.3 16 A6.1 6.1 0 0 0 15 13.8','#b35578',.56,.85)
    s+=slits(4.6,7.35,.75,False)
    finish(folder,'thumb',20,20,d,s)
    for state in ('off','on','hover','focus'):
        c='#fe7193' if state=='on' else '#b9a4bb'
        d=grad('edge',[(0,c,.36),(.4,'#ffffff',.09),(1,c,.37)])
        d+=grad('lens',[(0,'#fffaff',.25),(.4,'#fffaff',.015),(.8,'#080212',.12),(1,'#ff5272',.31)])
        d+=flare('lit','#ff597f',.7)
        s=rect(.3,.5,34.4,42.5,'#1a0510' if state=='on' else '#0b0810',10,.28)
        s+=rect(.65,.8,33.7,42.2,use('lens'),10,stroke=use('edge'),stroke_width=.95)
        s+=oval(17.5,38,17,5,use('lit'),.3 if state=='on' else .15)
        if state in ('focus','hover'):
            s+=rect(1.25,1.25,32.5,41.5,'#d8054b',9.5,.96 if state=='focus' else .65,
                    stroke='#fff6fb' if state=='focus' else '#ff8aa9',stroke_width=2 if state=='focus' else 1)
        s+=line('M9.5 4H26M9.5 40H26','#ff808e' if state!='off' else '#a47b91',1.02,.87)
        for x in [13,17,21]:
            s+=line(f'M{x} 38l1.1-2.1','#ffe8ee' if state!='off' else '#be6d8b',1.2,.91)
        finish(folder,'arrow-'+state,35,44,d,s)


def panels(folder):
    # A thin bright core through four return surfaces. Keep the cuts within
    # each corner cap and let the inner perimeter follow GNOME's allocation.
    for name,w,h,r in (('surface',318,262,16),('dock',88,448,16),
                       ('tray',246,128,13),('selected',236,48,10),
                       ('focus',236,48,10),('date',288,70,12),
                       ('caption',170,32,10),('search',388,42,15),('halo',60,60,16)):
        outer=name in ('surface','dock')
        highlight=name in ('selected','focus','date','halo')
        menu=name=='surface'
        dock=name=='dock'
        d=grad('face',[(0,'#30222e'),(.09,'#1d1822'),(.34,'#121117'),(.69,'#0f0e15'),(1,'#1b101d')]
            if outer else ['#551129','#391122','#2a0d1c','#340f21'] if highlight else
            ['#19131d','#100f17','#0c0b12','#110e16'])
        d+=grad('edge',['#ffe0e8','#ff2c64','#9f0d3a','#ff2258','#ff6789'] if outer or highlight else
                ['#5d4659','#362a3a','#221c2a','#4c394b'])
        d+=grad('cut',['#1d0d1a','#a795a5','#494154','#15121a','#514251','#272330','#958295'])
        d+=grad('inner',['#ff9db8','#900132','#700b28','#8b1232','#ff3b68'])
        d+=grad('hemi',[(0,'#fff6fe',.087),(.44,'#fff3fe',.021),(1,'#ffcddd',0)])
        d+=grad('wash',[(0,'#fffafa',0),(.3,'#ffc0d1',.05),(.5,'#e899ae',.018),(1,'#fffaff',0)],'h')
        d+=grad('lit',[(0,'#ff0051',0),(.38,'#ff3768',.61),(.57,'#ffa4bc',1),(1,'#e10040',.04)],'h')
        d+=flare('glow','#ff0047',.72)+flare('glint','#fff1f1',.78)
        d+=f'<clipPath id="inside">{rect(3,3,w-6,h-6,"#fff",r-3)}</clipPath>'
        s=rect(.25,.25,w-.5,h-.5,'#050409',r)
        def rim(inset,color,width=1,a=1):
            return rect(inset,inset,w-2*inset,h-2*inset,'none',r-inset,a,stroke=color,stroke_width=width)
        s+=rim(1.1,use('edge'),1.2)
        s+=rect(1.8,1.8,w-3.6,h-3.6,use('face'),r-1.65)
        g=''
        if outer:
            g+=rim(3.75,'#ff0040',5,.28)+rim(5.6,'#ff0046',7,.064)
            g+=rim(4.15,'#07050b',1.6,.96)+rim(5.62,use('cut'),.85,.56)
            g+=rim(6.5,'#03040a',1,.94)+rim(7.43,'#ffeefa',.76,.095)
            g+=oval(w*.12,1,w*.55,52,use('glow'),.34)
            g+=oval(w*.96,h,w*.56,h*.36,use('glow'),.24)
            if menu:
                g+=path('M8 7H310V31 Q224 10 8 57Z',use('hemi'))
                g+=path('M208 5H305L80 257H7Z',use('wash'),.69)
            # A bank of reflected arcs along the glass, clear of central labels.
            for k in range(8):
                startx=w*(.07+.051*k)
                curve=f'M{startx:.2f} {h-3} Q{w-14-k} {h-9} {w-2} {h*.58+k*h*.029:.2f}'
                g+=line(curve,'#ff4a71',.64,.14+.014*k)
            g+=oval(w*.5,h-5,w*.43,8,use('glow'),.33)
            if dock:
                for y in range(30,h-24,32):
                    g+=line(f'M5 {y}h3.5M{w-5} {y}h-3.5','#ff6d89',.84,.72)
                    g+=rect(0,y-1,4.5,2,'#05050c')+rect(w-4.5,y-1,4.5,2,'#05050c')
        else:
            g+=oval(w*.07,1,w*.52,h*.73,use('glow'),.22 if highlight else .065)
            g+=oval(w*.97,h,w*.30,h*.7,use('glow'),.46 if highlight else .15)
            g+=path(f'M2 3H{w-2}V{h*.23:.2f}Q{w*.32:.2f} {h*.1:.2f} 3 {h*.51:.2f}Z',use('hemi'))
            if name in ('date','tray','search','selected','focus','caption'):
                for k in range(6):
                    curve=f'M{w*(.39+.06*k):.2f} {h-2} Q{w*.9:.2f} {h-5} {w+4} {h*.36+k*h*.06:.2f}'
                    g+=line(curve,'#ff6f92',.72,.18 if highlight else .095)
                g+=line(f'M{w-68} 3l-37 {h-5} M{w-62} 3l-37 {h-5}','#fe9eb8',1.25,.033)
        s+=group(g,clip_path=use('inside'))
        if outer:
            s+=rim(1.96,'#fb0043',1.68)+rim(2.87,use('inner'),.88)
            s+=rim(.83,'#ff5279',.60,.88)
            s+=line(f'M{r} 1.55H{w-r}',use('lit'),1.05)
            # Thin moulded ends make each corner distinct on wide and small menus.
            for dx,dy in ((0,0),(w,0),(0,h),(w,h)):
                t=line('M1.35 18Q1.15 2.65 15 1.55H26','#ffafc3',.91,.82)
                t+=line('M4.2 17Q4 4.2 17 4.2H23','#530122',1.16,.94)
                t+=line('M7 19Q6.4 7.5 17 7.2H27','#ff3962',.94,.87)
                t+=line('M7.9 13.4Q8.8 10.5 12.4 9.1','#ffdfeb',.89,.78)
                t+=path('M20 0h2v6l-1 1-1-1Z M0 20v2h6l1-1-1-1Z','#05040a')
                t+=line('M22.45 0.6V5.6M.5 22.45H5.5','#f7bdde',.7,.85)
                t+=oval(10,4.5,5.2,2.7,use('glint'),.46)
                t+=oval(2,12,1.7,6.4,use('glow'),.63)
                s+=group(t,transform=f'translate({dx} {dy}) scale({-1 if dx else 1} {-1 if dy else 1})')
            s+=oval(w*.38,1.4,w*.21,1.32,use('glint'))
            s+=oval(w*.7,h-1.5,w*.18,1.2,use('glint'),.66)
        if name in ('selected','focus','date','halo'):
            s+=line(f'M{r} 2.2H{w-r}',use('lit'),.9,.82)
            s+=rect(2,h*.21,2.4,h*.58,'#ff0051',1.2)
            s+=line(f'M3.4 {h*.34:.2f}V{h*.66:.2f}','#ffbbcb',.78)
            if name=='focus':
                s+=rim(1.2,'#ffadbe',1.92)
                s+=rim(2.4,'#ff3163',.7)
        if name=='search':
            s+=line(f'M{r} {h-2}H{w-r}',use('lit'),.9,.92)
        if outer:
            for x,y in [(0,0),(0,h)]:
                parts=polished(3,3)+polished(w-3,3,False)
                parts+=line(f'M22 5H{w*.36:g}l4 3h{w*.28-8:g}l4-3H{w-22}', '#08040b',3.6,.96)
                parts+=line(f'M22 5H{w*.36:g}l4 3h{w*.28-8:g}l4-3H{w-22}', '#92324c',1.27)
                parts+=line(f'M{w*.36+4:g} 7.9h{w*.28-8:g}',use('lit'),1.65,.99)
                parts+=line(f'M{w*.41:g} 7.4H{w*.54:g}', '#ffe0ed',.64,.87)
                s+=group(parts,transform=f'translate(0 {y}) scale(1 {-1 if y else 1})')
            count=15 if dock else 9
            for i in range(count):
                y=25+i*(h-50)/(count-1)
                bank=''
                for k in range(3):
                    bank+=line(f'M3 {y-4+k*4:.2f}l3-2','#ff94ab',1.17,.84)
                s+=bank+group(bank,transform=f'translate({w} 0) scale(-1 1)')
        elif name=='halo':
            for x,y in [(0,0),(0,h)]:
                s+=group(polished(1,1)+polished(w-1,1,False),transform=f'translate(0 {y}) scale(1 {-1 if y else 1})')
        else:
            s+=line(f'M{r+1} {h-3}H{w-r-1}',use('lit'),1.24,.77)
            s+=line(f'M2 {h-r}v-4M{w-2} {r}v4','#ff4770',1.2,.87)
        finish(folder,name,w,h,d,s)

def calendar(folder):
    # GNOME supplies the actual empty-state bell. Light is confined to its rim.
    d=grad('ring',['#ffcad5','#c50340','#e83f69','#490724','#ff5076'],'d')
    d+=grad('optic',['#b69aad','#2a222e','#16141c','#6d556d','#221a2b'])
    d+=flare('halo','#e40048',.37)+flare('glint','#ffd9ec',.85)
    d+=grad('black',['#231623','#0c0c15','#150e18'])
    s=oval(92,92,92,92,use('halo'),.86)
    for k in range(3):
        a=61+k*5
        spin=19*k-15
        s+=group(oval(92,92,a,a-14,'none').replace('fill="none"',f'fill="none" stroke="#fd4676" stroke-width=".73" opacity=".{31+k*4}"'),
                 transform=f'rotate({spin} 92 92)')
    for rad,col in ((54,'#050409'),(53,use('ring')),(52,'#03030b'),(50,use('optic')),(48,use('black'))):
        s+=oval(92,92,rad,rad,col)
    s+=oval(92,109,44,31,use('halo'))
    for i in range(60):
        h=4.6 if i%5==0 else 1.8
        stroke='#ff7f98' if i%5==0 else '#998296'
        s+=group(line(f'M92 46v{h}',stroke,1.4 if i%5==0 else .72,.83),transform=f'rotate({i*6} 92 92)')
    s+=line('M57.5 75A38.5 38.5 0 0 1 124 70.5 M127 108A38.5 38.5 0 0 1 61 115',use('ring'),1.14)
    s+=oval(92,39,18,1.7,use('glint'))
    for angle in (-24,151):
        s+=group(oval(92,39,10,3,use('glint'))+oval(92,39,2.2,1.5,'#fff6fb'),transform=f'rotate({angle} 92 92)')
    for a in (0,120,240):
        s+=group(slits(82,28,1.4),transform=f'rotate({a} 92 92)')
    finish(folder,'chime',184,184,d,s)


def overview(folder):
    # Screen-wide treatment with dark envelopes behind the search results and icons.
    d=grad('void',['#0d0a10','#08090e','#0d0a12','#0b080e'])
    d+=flare('nebula','#e30042',.7)+flare('haze','#6a445b',.7)
    d+=grad('spark',[(0,'#ff0950',0),(.24,'#d70941',.46),(.4,'#ff3a62',.8),
                     (.49,'#ffdce4',1),(.54,'#ff546c',.84),(.77,'#ea0a4d',.41),(1,'#af0235',0)],'h')
    d+=grad('scarlet',[(0,'#ff0044',0),(.15,'#ef093d',.97),(.37,'#eb114b',.4),
                       (.7,'#fe0b49',.21),(.88,'#ff2856',.8),(1,'#d90838',.78)],'h')
    d+=grad('dim',[(0,'#06050a',.06),(.38,'#09070e',.42),(.79,'#08050a',.2),(1,'#07050d',0)])
    d+=grad('shade',[(0,'#0a080d',.02),(.38,'#09070e',.52),(.8,'#090710',.37),(1,'#09080d',0)],'h')
    s=rect(0,0,1920,1080,use('void'))
    s+=oval(1825,940,980,480,use('nebula'),.42)+oval(100,125,750,470,use('nebula'),.27)
    s+=oval(1460,60,1240,790,use('haze'),.33)+oval(176,819,630,610,use('haze'),.24)
    for k in range(2):
        curve=''
        for i in range(22):
            p=f'M-50 {820+i*14} C510 {1170+i*11} 1280 {1165-10*i} 2040 {545-14*i}'
            curve+=line(p,use('scarlet'),1 if i%6 else 1.7,.12+abs(11-i)*.017)
        for i in range(3):
            p=f'M-65 {912+i*36} C705 {1217+i*7} 1400 {1116-23*i} 2040 {361-39*i}'
            for width,a in ((39,.047),(19,.085),(9,.12),(4,.25),(1.6,.8)):
                curve+=line(p,use('scarlet'),width,a)
            curve+=line(p,use('spark'),.96,.82)
            p=f'M94 {993+i*8} Q1160 {1207-39*i} 1980 {537-i*64}'
            curve+=line(p,use('scarlet'),.96,.42)
        curve+=oval(1443,868,426,71,use('nebula'),.2)
        curve+=oval(1618,1089,712,211,use('nebula'),.18)
        if k:curve=group(curve,transform='translate(1920 1035) scale(-.91 -.92)',opacity=.63)
        s+=curve
    # Grazing angular reflections. Stay below the contrast of the icon labels.
    for i in range(3):
        x=1200+116*i
        s+=path(f'M{x} 1100 L{x+430} 382 H{x+500} L{x+70} 1100Z',use('dim'),.74)
        s+=line(f'M{x+5} 1100 l430 -720','#ff427a',1.04,.15)
        s+=line(f'M{x+73} 1100 l430 -720','#ff2d68',.9,.16)
    s+=rect(0,0,1920,1080,use('dim'))+rect(0,0,1920,1080,use('shade'))
    for flip in (False,True):
        lights=''
        for j in range(3):
            x=24+j*46
            lights+=path(f'M{x-100} 430l205-354h32l-205 354Z',use('scarlet'),.55)
            for k in range(28):
                lights+=line(f'M{x-95+k*7} {425-k*12}l27-1.8','#130312',2.8,.62)
        s+=group(lights,transform='translate(1920 1080) scale(-1 -1)' if flip else 'translate(0 0)',opacity=.47)
    finish(folder,'overview',1920,1080,d,s)

def build(folder):
    folder.mkdir(parents=True,exist_ok=True)
    panel(folder)
    panel_feedback(folder)
    panels(folder)
    calendar(folder)
    slider(folder)
    overview(folder)
    states={'tile':('on','off','hot','hover'),'square':('on','off','hot','hover'),
            'action':('on','off','hot','hover'),'check':('on','off'),
            'charge':('off','hover'),'toggle':('off','on')}
    for kind,modes in states.items():
        for state in modes:
            optical_key(folder,kind,state)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path,help='destination directory for ruby/*.svg')
    build(parser.parse_args().output)

