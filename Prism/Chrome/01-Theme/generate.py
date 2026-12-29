#!/usr/bin/env python3
"""Draw the original 32 px Scarlet Protocol recesses on Black Glass.
Static frame textures only. Chrome clips the toolbar texture to the active tab.
"""
from pathlib import Path
from math import exp
from subprocess import run

OUT = Path(__file__).resolve().parent / 'images'
WIDTH, HEIGHT, PITCH = 1920, 128, 32
BASE = (16,17,22)
SCARLET = (228,25,81)
LIGHT = (255,0,81)

def mix(a,b,t):
    return tuple(round(x+(y-x)*min(1,max(0,t))) for x,y in zip(a,b))

def rect(x,y,w,h,color,opacity=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" opacity="{opacity}"/>'

def recess(px, y, depth, gain):
    # Same cuts as 10.1. Do not stretch them to fit the browser window.
    return (rect(px,y,4,depth,'#07060d',.95)
            + rect(px,y,1,depth-2,'#ff0051',.82*gain)
            + rect(px+3,y+1,1,depth-1,'#fff4fa',.43*gain)
            + rect(px+1,y+depth,2,1,'#c5baca',.34*gain))

def texture(kind,dim=False,private=False):
    gain=(.60 if dim else 1.)*(.86 if private else 1.)
    lip={'frame':16,'tabs':22,'toolbar':22,'window-controls':0}[kind]
    depth=5 if kind in ('tabs','toolbar') else 7
    # X11 uses y=16 at the frame, 22 at tab tops, 49 at the active
    # tab's lower edge and 100 just above the page. Include a fallback
    # near zero for other frame offsets. Keep the glyph band neutral.
    rows=[]
    for y in range(HEIGHT):
        def glow(p,r):return exp(-abs(y-p)/r)
        if kind=='toolbar':
            k=max(glow(1,3.7),glow(22,3.45),glow(23,3.45),
                  .88*glow(49,3.35),glow(100,2.95))
        elif kind=='tabs':
            k=max(.70*glow(1,2.7),.72*glow(22,2.9),.16*glow(49,2.8))
        elif kind=='frame':
            k=max(.76*glow(16,3.1),.26*glow(18,5.0),.65*glow(1,3))
        else:
            k=.56*glow(0,2.7)
        if kind in ('tabs','toolbar') and 30<=y<=43:
            k=min(.013,k)
        rows.append(rect(0,y,WIDTH,1,'#'+bytes(mix(BASE,mix(SCARLET,LIGHT,k),k*gain)).hex()))
    defs=('<linearGradient id="fire" x2="1" y2="0"><stop stop-color="#a90935"/>'
          '<stop offset=".24" stop-color="#ff0051"/><stop offset=".42" stop-color="#ffafbd"/>'
          '<stop offset=".56" stop-color="#ff2158"/><stop offset="1" stop-color="#a90935"/></linearGradient>'
          '<radialGradient id="halo"><stop stop-color="#ff0051" stop-opacity=".74"/>'
          '<stop offset=".48" stop-color="#ff0051" stop-opacity=".26"/>'
          '<stop offset="1" stop-color="#ff0051" stop-opacity="0"/></radialGradient>')
    strength={'toolbar':1,'frame':.78,'tabs':.53,'window-controls':.56}[kind]*gain
    for x in range(0,WIDTH,3*PITCH):
        for offset in (16,48,80):
            px=x+offset
            rows.append(f'<ellipse cx="{px}" cy="{lip+1}" rx="15" ry="7" fill="url(#halo)" opacity="{strength}"/>')
        rows.append(rect(x,lip,96,1,'url(#fire)',strength))
        rows.append(rect(x,lip+1,96,1,'#ff678c',strength*.44))
        rows.append(rect(x,lip+2,96,1,'#a1002f',strength*.34))
        if kind=='toolbar':
            rows.append(rect(x,49,96,1,'url(#fire)',.73*gain))
            rows.append(rect(x,100,96,1,'url(#fire)',.79*gain))
        for offset in (16,48,80):
            rows.append(recess(x+offset-2,lip,depth,gain))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}">'
            f'<defs>{defs}</defs>'+''.join(rows)+'</svg>')

def build():
    OUT.mkdir(exist_ok=True)
    for kind in ('frame','tabs','toolbar','window-controls'):
        variants=[(False,False)]
        if kind in ('frame','tabs'):
            variants += [(True,False),(False,True),(True,True)]
        for dim,private in variants:
            filename=kind+('-private' if private else '')+('-inactive' if dim else '')+'.png'
            run(['rsvg-convert','-o',str(OUT/filename)],input=texture(kind,dim,private).encode(),check=True)

if __name__=='__main__':
    build()
