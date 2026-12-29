#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Prism sliding controls shared by GTK and Shell. The toolkits still own input."""
from pathlib import Path

def surfaces():
    art={}
    for on in [False,True]:
        state='on' if on else 'off'
        hue='#ff0044' if on else '#9c869d'
        hot='#ffafc1' if on else '#e3d2e1'
        metal='#fa416a' if on else '#514055'
        glow='#b90539' if on else '#4c3347'
        def ramp(name,shades,horiz=False):
            axis='x2="1" y2="0"' if horiz else 'x2="0" y2="1"'
            stops=''.join(f'<stop offset="{i/(len(shades)-1):.3f}" stop-color="{color}"/>' for i,color in enumerate(shades))
            return f'<linearGradient id="{name}" {axis}>{stops}</linearGradient>'
        defs=ramp('steel',['#fff3ff','#b295ab','#503c51','#130f1d','#716174','#f7d4e2'])
        defs+=ramp('face',['#67556a','#292130','#15121b','#06060e','#15111e','#3f2d3b'])
        defs+=ramp('seat',['#05050b','#090711','#211b29','#3a1e31','#0a0710'])
        defs+=ramp('rail',['#5e132d',metal,hot,hue,'#540525'],True)
        defs+=ramp('lamps',['#fff2fa',hot,hue,glow,hue,hot])
        defs+=ramp('power',['#400b23','#ad0634','#ff0646','#c00037','#65102c'] if on else
                   ['#100d19','#201828','#151320','#090811','#261826'])
        def save(stem,w,h,body):
            art[stem]=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" preserveAspectRatio="none">\n<title>Prism | {stem}</title>\n<defs>{defs}</defs>\n{body}\n</svg>\n'
        def path(d,c):return f'<path d="{d}" fill="{c}"/>'
        def line(d,c,w=1,a=1):
            return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{a}" stroke-linejoin="round" stroke-linecap="round"/>'
        track=path('M0 6L6 0H46L52 6V20L46 26H6L0 20Z','#05040a')
        track+=line('M1 6L6 1H46L51 6V20L46 25H6L1 20Z','url(#steel)',1.6)
        track+=path('M2 7L7 2H45L50 7V19L45 24H7L2 19Z','url(#seat)')
        track+=path('M3 9L7 5H45L49 9V17L45 21H7L3 17Z','url(#power)')
        track+=line('M4 8L7 5H45L48 8 M4 18L7 21H45L48 18',hue,1.1,.85)
        track+=line('M10 3H42M10 23H42','url(#rail)',1.4)
        for x in range(7,47,4):
            track+=line(f'M{x} 19l5-12','#130414',1.3,.39)
            track+=line(f'M{x+1.5} 18.5l4.7-11.1',hot,.7,.29)
        track+=line('M3 11V15M49 11V15',hot,1.25)
        track+=line('M8 6H43M6 19H42','#ffe9f0',.55,.44)
        if on:track+=line('M8 13H44','#ffcbdb',.85,.64)
        save('toggle-'+state,52,26,track)
        body=path('M0 5L5 0H15L20 5V15L15 20H5L0 15Z','#06050c')
        body+=line('M1 5L5 1H15L19 5V15L15 19H5L1 15Z','url(#steel)',1.65)
        body+=path('M2 5.5L5.5 2H14.5L18 5.5V14.5L14.5 18H5.5L2 14.5Z','url(#face)')
        body+=line('M2 7V5L5 2H15L18 5V7M18 13V15L15 18H5L2 15V13',hue,.9,.98)
        body+=line('M4 4H14M6 16H16','url(#rail)',.9)
        for x in [3,7,11]:
            s=f'M{x} 14l3-8h2.8l-3 8Z'
            body+=line(s,'#05040d',1.35)
            body+=path(s,'url(#lamps)')
            body+=line(f'M{x+.46} 13.4l2.65-7.1',hot,.8,.95)
            if on: body+=line(f'M{x+.95} 13.1l2.4-6.4','#ffe8f2',.76,.94)
        body+=line('M6 1H13M1 6V10M19 10V14','#fff4fa',.8,.72)
        save('thumb' if on else 'thumb-off',20,20,body)
    return art

COMMON="""
/* Native switch positions and input. Cut titanium replaces the white disc. */
switch:not(:disabled):not(:checked), switch:checked:not(:disabled), switch:disabled {
  background-color: transparent;
  background-image: url("blackout/toggle-off.svg");
  background-size: 100% 100%;
  background-position: center;
  background-repeat: no-repeat;
  background-origin: border-box;
  border-radius: 6px;
  border-color: transparent;
  box-shadow: 0 1px 2px rgba(0,0,0,.85);
}
switch:checked:not(:disabled), switch:checked:disabled {
  background-image: url("blackout/toggle-on.svg");
  box-shadow: 0 0 6px rgba(255,0,65,.44), 0 1px #2a0917;
}
switch:not(:disabled):not(:checked):hover, switch:checked:not(:disabled):hover {
  box-shadow: 0 0 0 1px #ff91ac, 0 0 6px rgba(255,14,82,.58);
}
switch:not(:disabled):not(:checked) > slider, switch:checked:not(:disabled) > slider,
switch:disabled > slider, switch:active:checked:not(:disabled) > slider,
switch:hover:checked:not(:disabled) > slider, switch:active:not(:disabled) > slider,
switch:hover:not(:disabled) > slider,
scale:not(.color):not(.marks-before):not(.marks-after) slider:not(:disabled) {
  background-color: transparent;
  background-image: url("blackout/thumb.svg");
  background-size: 100% 100%;
  background-repeat: no-repeat;
  background-origin: border-box;
  background-position: center;
  border-color: transparent;
  border-radius: 4px;
  box-shadow: 0 1px 2px 1px rgba(1,1,6,.88);
}
switch:not(:checked):not(:disabled) > slider, switch:not(:checked):disabled > slider,
switch:hover:not(:checked):not(:disabled) > slider, switch:active:not(:checked):not(:disabled) > slider {
  background-image: url("blackout/thumb-off.svg");
}
switch:disabled > slider, switch:disabled { opacity: .68; }
switch:hover:not(:disabled) > slider, switch:hover:checked:not(:disabled) > slider,
scale:not(.color):not(.marks-before):not(.marks-after) slider:hover:not(:disabled) {
  box-shadow: 0 0 0 1px #ffd9e3,0 0 5px #ff003f;
}
switch:active:not(:disabled) > slider, switch:active:checked:not(:disabled) > slider {
  box-shadow: inset 0 2px 3px #0c050b,0 0 0 1px #ffb0c0;
}
entry:not(:disabled):not(.error):not(.warning), entry:FOCUS_ENTRY:not(:disabled):not(.error):not(.warning),
searchentry:not(:disabled):not(.error):not(.warning), searchentry:FOCUS_ENTRY:not(:disabled):not(.error):not(.warning) {
  color: #ff5673;
  caret-color: #ff365d;
}
entry selection, searchentry selection {
  color: #fff3f7;
  background-color: #95052f;
}
"""
MODERN="""
entry:not(:disabled):not(.error):not(.warning) > text,
searchentry:not(:disabled) > text, searchentry:not(:disabled) entry text {
  color: #ff5673;
  caret-color: #ff365d;
}
preferencesgroup > box > box label.dim-label, preferencesgroup > box > box label.dimmed,
preferencesgroup > box > box label.description, preferencesgroup > box > label.dim-label {
  color: #dfc9d4;
  opacity: 1;
}
spinbutton button:not(:disabled) {
  color: #ffb3c1;
  background-image: linear-gradient(to bottom,#4a2938,#221321 48%,#0a0911 49%,#341626);
  border-radius: 7px;
  box-shadow: inset 0 0 0 1px #794054, inset 0 2px #a57489;
}
spinbutton button:hover:not(:disabled) {
  color: #fff4f6;
  box-shadow: inset 0 0 0 1px #fd3061, inset 0 2px #ff94ad,0 0 4px #ff0041;
}
spinbutton button:active:not(:disabled) {
  background-image: linear-gradient(to bottom,#540726,#bd003c);
}
/* Keep GNOME Calendar's event colors, busy dots and focus ring native. */
monthcell:not(:selected) {
  background-image: linear-gradient(131deg,rgba(187,129,166,.045),transparent 42%),
                    linear-gradient(to bottom,rgba(90,48,82,.055),transparent);
}
monthcell:not(:selected) label.day-label, datechooser .weekday { color: #ff8ba0; }
monthcell:not(:selected) label.first-day, datechooser button.day.today,
monthcell.today label.day-label, monthcell.today:not(:selected) label.day-label {
  background-image: linear-gradient(to bottom,#ab0838,#84072e 54%,#ad0633);
  color: #fff8fa;
  box-shadow: inset 0 1px #ff9caf,inset 0 0 0 1px #ff2758,0 0 4px #73051c;
}
monthcell.today {
  background-image: url("blackout/inlay.svg"),linear-gradient(to bottom,rgba(180,0,48,.2),rgba(64,14,42,.11));
  background-size: 90px 8px,100% 100%;
  background-repeat: no-repeat;
  background-position: center bottom,center;
  box-shadow: inset 0 0 0 1px #d42c55, inset 0 2px #ff3e60;
}
monthcell:selected label.day-label, datechooser button.day:selected {
  color: #fff4f6;
  background-color: #97032f;
}
label.month-name { color: #ff6c87; }
datechooser navigator button:not(:disabled) { color: #ff859a; }
"""
def shell(folder):
    for key,value in surfaces().items():
        (folder/'ruby'/(key+'.svg')).write_text(value)
if __name__=='__main__':
    import sys
    shell(Path(sys.argv[1]))
