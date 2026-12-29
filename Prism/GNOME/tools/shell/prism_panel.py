#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Generate the clock, status and calendar details for GNOME Shell 51."""
import argparse
from pathlib import Path
from ruby_shell import finish, rect, line, path, oval, grad, flare, group, use, slits

def build(folder):
    folder.mkdir(parents=True,exist_ok=True)
    d = grad('edge',['#875365','#2e1e2d','#1d0b16','#85304c'])
    d += grad('surface',['#281c2b','#110d16','#090910','#190e18'])
    d += grad('lid',[(0,'#fffbff',.2),(.32,'#ffe1ea',.04),(1,'#ffffff',0)])
    d += grad('milky',['#880728','#ff4870','#fff5f7','#ff255e','#7d1236'],'h')
    d += grad('glass',['#ff869c','#fa1a4b','#a90535','#550422'])
    d += flare('heat','#fc0041',.62)
    # Reflections under live counters. No artificial data or extra actors.
    for active in (False,True):
        shell = rect(.5,.6,73,22.8,'#08050b',7.6)
        shell += rect(1.2,1,71.6,22,use('milky' if active else 'edge'),7)
        shell += rect(2.1,2,69.8,20,'#49071e' if active else use('surface'),6)
        shell += path('M3 11V8Q3 3 8 3H66Q69 3 71 7L69 8Q44 5 31 10Q13 14 3 11Z',use('lid'))
        shell += line('M9 2H49 M34 22H62','#ff99ac',.52,.66)
        shell += line('M3 10V15 M71 10V15','#ff3a67',1.4,.97)
        shell += oval(20,21.3,14,1.9,use('heat'))
        shell += line('M12 21h19',use('milky'),.87,.86)
        finish(folder,'counter-on' if active else 'counter',74,24,d,shell)
    for i in ('day','holiday','other','selected','today'):
        fill={'day':'#14111b','holiday':'#26131e','other':'#0a0910',
              'selected':'#430f28','today':use('glass')}[i]
        hi=i in ('today','selected')
        edge=use('milky') if hi else '#613043' if i=='holiday' else '#392635'
        key=rect(1.1,1.1,35.8,35.8,'#09060e',9)
        key+=rect(1.65,1.55,34.7,34.7,edge,8.1,.92 if hi else .54)
        key+=rect(2.45,2.35,33.1,33.1,fill,7.4)
        key+=path('M3 17V10Q3 3 10 3H28Q35 3 35 10L35 13Q20 10 3 17Z',use('lid'),.8 if hi else .24)
        if i!='other':
            key+=line('M4.5 12V9Q4.5 4.5 10 4.5H16 M34 25V29Q34 34 29 34H25',
                '#ffd7df' if hi else '#db6379',1,.99 if hi else .27)
        if hi:
            key+=line('M11 3h16 M3 16v7 M35 16v7',use('milky'),1.22)
        if i=='today':
            key+=slits(14,3.6,.65)
        finish(folder,'cal-'+i,38,38,d,key)
    header=rect(0,2,248,32,use('surface'),8)
    header+=line('M8 3H240 M8 33H240',use('milky'),1,.46)
    for flip in (False,True):
        cap=line('M5 18H27l5-4h9','#85485d',.78)
        cap+=line('M5 19H25','#f32a54',1.2)
        cap+=line('M8 20h14','#ffcfdb',.6)
        cap+=slits(34,15,.7,False)
        header+=group(cap,transform='translate(248 0) scale(-1 1)' if flip else 'translate(0 0)')
    finish(folder,'month',248,36,d,header)
    today=rect(.45,.5,319,72.9,'#08070d',13)
    today+=rect(1.1,1.3,317.8,71,use('edge'),12)
    today+=rect(2,2.3,316,69.3,use('surface'),11.5)
    today+=oval(247,27,82,52,use('heat'),.37)
    today+=path('M4 41V13Q4 4 14 4H309Q317 4 316 14L308 12Q260 8 192 26L165 38Z',use('lid'),.62)
    for x in (259,272,285):
        today+=path(f'M{x-17} 58l23-43h10l-23 43Z','#0a0610')
        today+=path(f'M{x-15} 56l21-39h6l-21 39Z',use('glass'))
        for k in range(8):
            today+=line(f'M{x-14+2.4*k:.1f} {54-4.5*k}l5-.1','#fff0f3',.66,.45)
    today+=line('M4 16V54M12 3H154 M90 71H300',use('milky'),1.6)
    today+=line('M4 40V53','#ffe3ec',1.1)
    finish(folder,'today-plate',320,74,d,today)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    build(parser.parse_args().output)
