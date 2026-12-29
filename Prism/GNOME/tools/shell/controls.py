#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Use the exact GTK control drawing for Shell close buttons and its matching directional set."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'gtk'))
from ruby_gtk import control
from ruby_shell import grad, use, oval, finish, line, rect, path, group, flare

def write(root):
    out=root / 'ruby'
    text=['/* Prism buttons use the same three active states as GTK window controls. */']
    def rule(names,decl):
        for name in names:
            text.append(name+' {\n  '+decl.replace('; ',';\n  ')+'\n}')
    groups={
        'close': ['.message-header .message-close-button','.message-list .message .message-close-button',
                  '.notification-banner .message-close-button','#calendarArea .message-list .message-header .message-close-button',
                  '.window-close','.screenshot-ui-close-button','.app-folder-dialog .close-button','.message-notification-group .message-close-button'],
        'down': ['.message-header .message-expand-button','.notification-banner .message-expand-button',
                 '#calendarArea .message-list .message-header .message-expand-button'],
        'left': ['#calendarArea .calendar .calendar-change-month-back:ltr',
                 '#calendarArea .calendar .calendar-change-month-forward:rtl'],
        'right': ['#calendarArea .calendar .calendar-change-month-forward:ltr',
                  '#calendarArea .calendar .calendar-change-month-back:rtl'],
    }
    states={'active':[''],'hover':[':hover',':focus'],'pressed':[':active']}
    for kind,targets in groups.items():
        rule(targets,'background-color: transparent; border-color: transparent; box-shadow: none; color: transparent;')
        rule([x+' StIcon' for x in targets],'color: transparent; icon-shadow: none;')
        for state,pseudo in states.items():
            data=control(kind,state)
            if kind=='close':
                gtk=root.parent/'gtk-4.0'/'controls'/f'close-{state}.svg'
                if data.encode()!=gtk.read_bytes():
                    raise ValueError('Shell and GTK must use the same close drawing')
            name=f'key-{kind}-{state}.svg'
            (out/name).write_text(data)
            rule([t+p for t in targets for p in pseudo],f'border-image: url("ruby/{name}") 0; background-color: transparent; color: transparent;')
    rule(groups['close'][:4]+groups['down'], 'padding: 0; width: 34px; height: 34px; min-width: 34px; min-height: 34px;')
    # A neutral full-size surround for GNOME's directional glyph. Shell selects
    # the correct direction even on the last page or with right-to-left layout.
    nav=['.page-navigation-arrow','.app-folder-dialog .page-navigation-arrow']
    for state,pseudo in states.items():
        data=control('right',state).split('<g transform="translate(0 ')[0]+'</svg>\n'
        name=f'key-scroll-{state}.svg'
        (out/name).write_text(data)
        rule([t+p for t in nav for p in pseudo],f'border-image: url("ruby/{name}") 0; color: #fff1f4;')
    rule(['.page-navigation-arrow StIcon','.app-folder-dialog .page-navigation-arrow StIcon'],'icon-size: 26px; color: #fff2f5;')
    # Keep split menus and the audio device switcher separately targetable.
    for direction,lang in [('right','ltr'),('left','rtl')]:
        buttons=['.quick-settings .quick-toggle-has-menu .quick-toggle-menu-button.icon-button:'+lang,
                 '.quick-settings .quick-slider .icon-button.flat:last-child:'+lang]
        rule([x+' StIcon' for x in buttons], 'color: transparent; icon-shadow: none;')
        for state,pseudo in states.items():
            rule([x+p+' StIcon' for x in buttons for p in pseudo],
                 f'background-image: url("ruby/key-{direction}-{state}.svg"); background-size: contain; icon-size: 24px;')
    rule(['#calendarArea .message-header .message-close-button:focus', '#calendarArea .message-header .message-expand-button:focus', '.page-navigation-arrow:focus'],
         'box-shadow: inset 0 0 0 1px #fff3f7;')
    (root/'controls.css').write_text('\n'.join(text)+'\n')
    d=grad('edge',['#fff3fa','#ff1141','#780623','#49051b','#fa1556','#fff0f7'])
    d+=grad('metal',['#deacbb','#3a1d2e','#1a141e','#0a080e','#3a2433','#d9c8d3'])
    d+=flare('fire','#ff0949',.64)
    cap=path('M16 0H9L0 9V27L9 36H16V31H12L6 25V11L12 5H16Z','#08060b')
    cap+=line('M16 1H10L1 10V26L10 35H16',use('metal'),2)
    cap+=line('M16 3H11L3 11V25L11 33H16',use('edge'),2)
    cap+=line('M16 2H11L3 10 M4 26L11 33H16','#ffa9c3',.83)
    cap+=line('M3 11V25','#f30850',2.7)
    cap+=line('M3 14V22','#fff1f8',.95)
    cap+=line('M6 13V23','#a70d3d',1)
    cap+=oval(4,18,3.8,10,use('fire'),.58)
    cap+=line('M16 6H13L8 11 M8 25L13 30H16','#ffc7d5',.68,.85)
    finish(out,'rail-caps',100,36,d,cap+group(cap,transform='translate(100 0) scale(-1 1)'))

if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('shell',type=Path,help='gnome-shell theme folder')
    write(args.parse_args().shell)
