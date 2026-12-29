#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Extend the exact top rail material across large surfaces and keys. Run after the other generators."""
import re, sys
from pathlib import Path
theme=Path(sys.argv[1])
shell=theme/'gnome-shell/ruby'
panel=(shell/'panel.svg').read_text()
defs=panel.split('<defs>')[1].split('</defs>')[0]
body=panel.split('</defs>')[1].split('</svg>')[0].strip()
carbon=re.search('<pattern id="carbon".*?</pattern>',defs).group()
film=body.split('fill="url(#carbon)"')[0].rsplit('<rect',1)[0]
film=film[film.index('/>')+2:]
def names(s):
    return re.sub(r'(id="|url\(#)([A-Za-z][-A-Za-z0-9_]*)',r'\1toprail-\2',s)
def write(p,src):
    if not p.exists() or src!=p.read_text():p.write_text(src)
for p in sorted(shell.glob('*.svg')):
    if p.stem not in ('surface','dock','tray','time','time-active','search','caption','date','month','today-plate','square-off','square-on','square-hover','square-hot','selected','focus','overview','scale','toggle-off','toggle-on','running','charge-off','charge-hover','chime') and not p.stem.startswith(('tile-','action-','cal-')):continue
    s=p.read_text().split('<!-- panel finish -->')[0].split('</svg>')[0].rstrip()
    w,h=map(int,re.search(r'width="(\d+)" height="(\d+)"',s).groups())
    big=h>70
    r=13 if big else min(9,h*.21)
    inset=3 if big else 2
    tall=h>w*2
    x,y=(h,w) if tall else (w,h)
    rot=f'translate({w} 0) rotate(90)' if tall else ''
    mask=f'<rect x="{inset}" y="{inset}" width="{w-2*inset}" height="{h-2*inset}" rx="{r}"/>'
    layer=f'<defs>{defs}<clipPath id="panel-inset">{mask}</clipPath></defs><g clip-path="url(#panel-inset)"><g transform="{rot}">'
    layer+=f'<rect width="{x}" height="{y}" fill="url(#carbon)" opacity=".12"/>'
    layer+=f'<g transform="scale({x/512:.5f} {y/36:.5f})" opacity="{.68 if big else .92}">{film}</g>'
    if p.stem.startswith('tile-off'):
        layer=layer.replace('opacity="0.92"','opacity=".22"').replace('opacity=".12"','opacity=".065"')
    if big:
        for trans in ('',f'translate(0 {y}) scale(1 -1)'):
            layer+=f'<g transform="{trans}"><g transform="scale({x/512:.5f} .94)" opacity=".64">{body}</g></g>'
    if p.stem.startswith('tile-'):
        layer+=f'<rect width="{x}" height="{y}" fill="#0b020c" opacity=".16"/>'
    layer+='</g></g>'
    if p.stem.endswith('-rtl'):
        layer=layer.replace('</defs>',f'</defs><g transform="translate({w} 0) scale(-1 1)">')+'</g>'
    write(p,s+'\n<!-- panel finish -->\n'+names(layer)+'\n</svg>\n')
dir4=theme/'gtk-4.0/blackout'
def tile(name,w,h,source):
    write(dir4/(name+'.svg'),f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title>Prism | {name}</title><defs>{defs}</defs>{source}</svg>\n')
tile('panel-lens',512,36,body)
tile('panel-light',512,36,f'<g opacity=".74">{film}</g>')
# Integer tile vectors keep the twill continuous in repeated backgrounds.
weave=carbon.replace('rotate(28)','matrix(.8 .4 -.4 .8 0 0)')
write(dir4/'panel-weave.svg',f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32"><title>Prism | panel-weave</title><defs>{weave}</defs><rect width="32" height="32" fill="url(#carbon)" opacity=".104"/></svg>\n')
css="""
/* Prism panel material. Keep text, selection, warning states and window controls independent. */
window.background headerbar, window.background headerbar.titlebar, window headerbar.titlebar,
window headerbar, headerbar.titlebar, headerbar, .titlebar:not(headerbar), .toolbar-view > .top-bar {
  background-image: url("blackout/header-rail-active.svg"), url("blackout/panel-weave.svg"), url("blackout/panel-lens.svg");
  background-size: 100% 7px, 32px 32px, 512px 100%;
  background-position: center bottom, left top, center;
  background-repeat: no-repeat, repeat, repeat-x;
}
window.background headerbar:backdrop, window headerbar.titlebar:backdrop, headerbar:backdrop, .titlebar:backdrop {
  background-image: url("blackout/header-rail-inactive.svg"), url("blackout/panel-weave.svg"), url("blackout/panel-light.svg"), linear-gradient(to bottom,#29202b,#100e16 54%,#1c121e);
  background-size: 100% 6px, 32px 32px, 512px 100%,100% 100%;
  background-position: center bottom, left top, center,center;
  background-repeat: no-repeat,repeat,repeat-x,no-repeat;
}
window.background:not(.transparent):not(.csd-off) > box.vertical,
.nautilus-window gridview.view, .nautilus-window listview.view,
window.background .navigation-view .view.content-view,
.navigation-sidebar, list.navigation-sidebar, .sidebar:not(.view), placessidebar,
preferencespage, preferencespage > scrolledwindow > viewport, .preferences-page,
dialog.background, .dialog-page, .background .view.sidebar {
  background-image: url("blackout/panel-weave.svg"), url("blackout/panel-light.svg"),linear-gradient(128deg,#1c131f,#100f16 48%,#190d18);
  background-position: left top,center top,center;
  background-size: 32px 32px, 100% 186px,100% 100%;
  background-repeat: repeat,no-repeat,no-repeat;
}
window.background list.boxed-list:not(.transparent), list.boxed-list:not(.transparent),
list.boxed-list-separate > row:not(:selected):not(.error):not(.warning):not(:hover),
.card:not(.error):not(.warning), popover.background > contents, popover > contents, menu, menubar,
.calendar, calendar, .osd, actionbar > revealer > box, searchbar > revealer > box, notebook > header {
  background-image: url("blackout/inlay.svg"),url("blackout/panel-weave.svg"),url("blackout/panel-light.svg"),
    linear-gradient(to bottom,#43172a,#251c28 9%,#19151e 27%,#13111a 52%,#100e16 53%,#160e18 91%,#350d1c);
  background-repeat: no-repeat,repeat,no-repeat,no-repeat;
  background-position: center top,left top,center,center;
  background-size: 130px 12px,32px 32px,100% 100%,100% 100%;
}
button.text-button:not(.flat):not(.suggested-action):not(.destructive-action):not(:checked):not(:hover):not(:disabled):not(:active),
entry:not(.error):not(.warning):not(:disabled):not(:focus), spinbutton:not(:focus):not(:disabled),
button.combo:not(:checked):not(:active):not(:hover), dropdown > button:not(:checked):not(:hover),
notebook > header > tabs > tab:checked, .navigation-sidebar > row:selected:not(:backdrop) {
  background-image: url("blackout/panel-weave.svg"),url("blackout/panel-light.svg"),linear-gradient(to bottom,#45162b,#221924 24%,#15121c 49%,#0f0c15 52%,#2d0c1d 96%,#7d1431);
  background-size: 32px 32px,100% 100%,100% 100%;
  background-repeat: repeat,no-repeat,no-repeat;
  background-position: left top,center,center;
}
.navigation-sidebar > row:selected:not(:backdrop) {
  background-image: url("blackout/panel-weave.svg"),url("blackout/panel-light.svg"),linear-gradient(to bottom,#910730,#690a27 52%,#aa0037);
}
"""
css+="""
arrow:not(:disabled), expander title > arrow:not(:disabled), combobox arrow:not(:disabled), menuitem arrow:not(:disabled), menubutton arrow:not(:disabled), dropdown arrow:not(:disabled),
button.back image:not(:disabled), button.forward image:not(:disabled), button.sidebar-button arrow, .navigation-view arrow, row image.expander-row-arrow, row image.go-next {
  color: #c2e3f7;
  -gtk-icon-shadow: 0 1px 1px #030915;
}
button:hover:not(:disabled) arrow, menuitem:hover arrow, arrow:hover { color: #f2fbff; }
"""
for rel in ('gtk-3.0/gtk.css','gtk-4.0/gtk.css','gtk-4.0/libadwaita.css'):
    f=theme/rel
    append=css.replace('url("blackout/', 'url("../gtk-4.0/blackout/') if '3.0' in rel else css
    if '4.0' in rel:
        append=append.replace('independent. */','independent. */\n@media (not (prefers-contrast: more)) {')+'}\n'
    write(f,f.read_text().split('/* Prism panel material.')[0].rstrip()+'\n'+append)
# A calibrated outer rail remains visible without the optional repaint hook.
plate=shell/'scale.svg'
s=plate.read_text().split('<!-- calibration -->')[0].split('</svg>')[0].rstrip()
ticks=[]
for i in range(41):
    x=16+i*7.75
    major=i%5==0
    color='#d7f0ff' if major else '#ff527e'
    h=4 if major else 2.1
    ticks.append(f'<path d="M{x} 3.6v{h}M{x} 28.4v-{h}" stroke="{color}" stroke-width="{1.5 if major else .9}" opacity="{.96 if major else .78}"/>')
ticks.append('<path d="M4 12L8 16 4 20M338 12L334 16 338 20" fill="none" stroke="#bde9ff" stroke-width="1.6"/>')
write(plate,s+'\n<!-- calibration -->\n'+''.join(ticks)+'</svg>\n')
f=shell.parent/'prism.css'
write(f,f.read_text().split('/* Calibrated rails */')[0].rstrip()+"""
/* Calibrated rails */
.quick-settings .quick-slider .slider-bin, .quick-settings .quick-slider .slider-bin:focus {
  border-image: url("ruby/scale.svg") 0;
  padding: 9px 11px;
  box-shadow: none;
  background-image: url("ruby/scale.svg");
  background-repeat: no-repeat;
  background-size: contain;
}
.quick-settings .quick-slider .slider, .quick-settings .quick-slider .slider-bin .slider {
  -barlevel-height: 10px;
  -slider-handle-radius: 10px;
  -barlevel-active-background-color: #ff174b;
  -barlevel-background-color: #374354;
  -barlevel-overdrive-color: #ffad45;
  color: #b4dcf6;
}
.quick-settings .quick-slider .slider:hover, .quick-settings .quick-slider .slider-bin .slider:hover,
.quick-settings .quick-slider .slider-bin .slider:focus { color: #f7fdff; }
""")
