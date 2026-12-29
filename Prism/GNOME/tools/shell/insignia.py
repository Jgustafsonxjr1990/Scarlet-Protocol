#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Scarlet Protocol 10.8 Activities, launcher, page indicators and dock trim."""
from pathlib import Path
from ruby_shell import finish, oval, line, path, group, grad, use, flare, rect

def draw(folder):
    folder.mkdir(parents=True,exist_ok=True)
    defs=grad('chrome',['#ffe1ea','#ac8394','#442c43','#1e1622','#725266','#fde2ea'],'d')
    defs+=grad('ruby',[(0,'#fff3fc'),(.11,'#ff8caa'),(.35,'#ff215a'),(.66,'#ea0039'),(.94,'#97072c'),(1,'#fe3456')])
    defs+=grad('frost',['#fff9ff','#ffeff5','#ffabc9','#ff3c74','#fff4f8'])
    defs+=grad('metal',['#48354a','#1f1828','#100d17','#0a070f','#261522'])
    defs+=grad('shine',[(0,'#fff5f7',.34),(.55,'#ffedfa',.09),(1,'#ff9dce',0)])
    defs+=grad('light',['#650527','#f50044','#fffaff','#fb175a','#6c0327'],'h')
    defs+=flare('heat','#fa003c',.94)
    for lit in (False,True):
        style=use('frost' if lit else 'ruby')
        hot='#ffbbd3' if lit else '#ff174d'
        mark=oval(22,12,22,12,use('heat'),.9 if lit else .47)
        # Edges follow the rake of the louvres, clear all 36 px panel rails.
        mark+=path('M2 20L10 4H42L34 20Z','#08060d')
        for i in range(3):
            x=i*9
            blade=path('M4 21L13 3H20L11 21Z','#05030a')
            blade+=path('M5 20L13 4H19L11 20Z',style)
            blade+=line('M5.5 19.5L13 4.5H18','#ffdbeb',1)
            blade+=line('M11 20L18.5 5','#ff104e',.65)
            for n in range(4):
                blade+=line(f'M{7+n*1.5} {17-n*3}h4','#60052b',.67,.74)
                blade+=line(f'M{7.5+n*1.5} {16-n*3}h4','#ffd2dd',.56,.63)
            mark+=group(blade,transform=f'translate({x} 0)')
        mark+=line('M1.5 16.5L8 3.5H10M33 20.5H35L42 7.5',hot,1.3)
        mark+=line('M4 11.5L7.5 4.5M37.5 15.5L40.5 9.5','#ffc4d4',.85)
        finish(folder,'badge-lit' if lit else 'badge',44,24,defs,mark)
        # An open-work S in a beveled hexagonal launch key.
        outline='M32 2L56 13L60 20V41L54 49L32 62L10 49L4 41V20L8 13Z'
        seal=path(outline,'#0b0712')+line(outline,'#0b0610',3.3)
        seal+=line(outline,use('chrome'),1.9)
        seal+=path('M32 5L54 15L57 21V40L52 47L32 58L12 47L7 40V21L10 15Z',use('metal'))
        seal+=oval(32,34,26,26,use('heat'),.76 if lit else .35)
        seal+=line('M8 24V20L11 15L32 5L53 15L56 20V24M8 36V40L13 47L32 58L51 47L56 40V36',hot,2)
        seal+=line('M10 19L12 16L30 7M35 55L50 46L54 40','#ffe6f1',1.2)
        seal+=line('M10 21V33M54 30V41','#b13b59',.8)
        for flip in (False,True):
            stroke=path('M16 29L24 16H51L46 24H29L27 27L42 30L39 34Z',style)
            stroke+=line('M16 29L24 16H51L46 24H29L27 27L42 30L39 34Z','#140915',1.1)
            stroke+=line('M18 28L24.7 17H49M30 23H45','#ffc3dd',1.15)
            stroke+=line('M27 21H38','#fff5f7',.8,.86)
            seal+=group(stroke,transform='rotate(180 32 32)' if flip else 'translate(0 0)')
        seal+=path('M8 26V21L12 16L32 6L52 16L56 22L54 23Q34 19 20 28L9 33Z',use('shine'))
        for k in range(3):
            seal+=path(f'M{26+4*k} 53l2-4h2l-2 4Z','#fff4f6' if lit else '#ff487c')
        seal+=line('M5 25V35M59 25V35','#ff0858',1.8)
        seal+=line('M5 26V31M59 28V34','#fff8fb',.85)
        finish(folder,'launch-lit' if lit else 'launch',64,64,defs,seal)
    page=oval(9,5,9,5,use('heat'),.92)
    for x in (0,5,10):
        page+=path(f'M{x} 9l4-8h4l-4 8Z',use('ruby'))
        page+=line(f'M{x+1} 8l3.5-6.8h3','#fff2f9',.91)
    finish(folder,'page',18,10,defs,page)
    # Dock running lamp, where the Shell uses a native running indicator.
    active=rect(0,0,16,4,'#450620',1)
    for x in (0,5,10):
        active+=path(f'M{x} 4l2-4h4l-2 4Z',use('ruby'))
        active+=line(f'M{x+2} 1h2.9','#ffe8f0',.87)
    finish(folder,'running',16,4,defs,active)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path,help='GNOME Shell ruby asset directory')
    draw(p.parse_args().folder)
