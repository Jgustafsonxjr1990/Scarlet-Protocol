#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Cut titanium fins for Shell and toolkit navigation. Run after controls.py."""
from pathlib import Path
import sys, subprocess,re
D=Path(sys.argv[1])
theme=D/'themes/Scarlet-Protocol-10-GNOME'
shell=theme/'gnome-shell'
icons=D/'icons/ScarletProtocol10GNOME'
blade='M10 6H16L27 17 16 28H10L21 17Z'
tail='M5 10H8L15 17 8 24H5L12 17Z'
def fin(angle,state,mask=False,frame=True):
    high,low,edge={'active':('#f3fcff','#82b9d9','#5798ba'),'hover':('#ffffff','#bceaff','#8ad9ff'),'pressed':('#c4e8fb','#589fc7','#8ec9e8')}[state]
    out='<svg xmlns="http://www.w3.org/2000/svg" width="34" height="34" viewBox="0 0 34 34">'
    if mask:
        return out+f'<g transform="rotate({angle} 17 17)"><path fill="#000000" d="{blade} {tail}"/></g></svg>'
    out+=f'<defs><linearGradient id="ice" x2="0" y2="1"><stop stop-color="{high}"/><stop offset=".5" stop-color="{low}"/><stop offset=".51" stop-color="{edge}"/><stop offset="1" stop-color="{high}"/></linearGradient></defs>'
    if frame:
        out+=f'<path d="M9 2H25L32 9V25L25 32H9L2 25V9Z" fill="#0a111e" stroke="{edge}" stroke-width="1.2"/><path d="M4 11V9L10 4H22M30 23V25L24 30H12" fill="none" stroke="{high}" opacity=".62"/>'
    out+=f'<g transform="rotate({angle} 17 17)"><path d="{tail}" fill="{low}" opacity=".87"/><path d="{blade}" fill="url(#ice)" stroke="{high}" stroke-width=".65"/><path d="M13 7H16L26 17" fill="none" stroke="{high}"/></g></svg>\n'
    return out
for k,a in [('right',0),('left',180),('down',90)]:
    for state in ['active','hover','pressed']:
        (shell/'ruby'/f'key-{k}-{state}.svg').write_text(fin(a,state))
css=shell/'controls.css'
css.write_text(css.read_text().split('/* Titanium navigation */')[0].rstrip()+"""
/* Titanium navigation */
.page-navigation-arrow StIcon, .app-folder-dialog .page-navigation-arrow StIcon,
.popup-menu-arrow, .popup-sub-menu-item .popup-menu-arrow, .quick-settings .popup-menu-arrow,
.calendar-month-header .calendar-change-month-back, .calendar-month-header .calendar-change-month-forward {
  color: #c4e6fc;
  icon-shadow: 0 1px 2px #030916;
}
""")
angles={'pan-start':180,'pan-end':0,'pan-down':90,'pan-up':270,'go-next':0,'go-previous':180,'go-up':270,'go-down':90,'go-back':180,'go-forward':0}
catalog=icons/'SOURCES.tsv'
rows=catalog.read_text().splitlines()
count=0
for i,row in enumerate(rows[1:],1):
    group,name,method,source=row.split('\t')
    key=name.removeprefix('xsi-').replace('-rtl','').replace('-symbolic','')
    if group!='actions' or key not in angles:continue
    a=angles[key]
    if '-rtl' in name and a in [0,180]:a=180-a
    for tier,pixels in [('small',48),('scalable',96)]:
        f=icons/group/tier/(name+'.svg')
        if f.is_symlink():raise ValueError(f)
        f.write_text(fin(a,'active',False,False))
        if '-symbolic' in name:
            png=f.with_suffix('.symbolic.png')
            if png.is_symlink():raise ValueError(png)
            png.write_bytes(subprocess.run(['rsvg-convert','-w',str(pixels),'-h',str(pixels)],input=fin(a,'active',True).encode(),capture_output=True,check=True).stdout)
    rows[i]='\t'.join((group,name,'control','draw:titanium-'+name))
    count+=1
catalog.write_text('\n'.join(rows)+'\n')
print(count,'navigation icons')
