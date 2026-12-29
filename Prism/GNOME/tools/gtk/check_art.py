#!/usr/bin/python3
"""Verify staged Prism artwork at 1× and 2× and reject layout or icon changes."""
from pathlib import Path
import gi
gi.require_version('Gtk','4.0')
from gi.repository import Gtk,Gio
from io import BytesIO
from PIL import Image
import hashlib,re,subprocess,sys
import numpy as np
from xml.etree import ElementTree as ET
theme=Path(sys.argv[1])
gtk=theme/'gtk-4.0'
files=sorted((gtk/'blackout').glob('*.svg'))+sorted((gtk/'controls').glob('*.svg'))
assets=set()
referenced=set()
energy={}
extra_sizes={'toggle-on':(52,26),'toggle-off':(52,26),'thumb-off':(20,20),'thumb':(20,20),'ruler':(24,6),'ruler-v':(6,24),'inlay':(130,12),
             'vents':(26,8),'engraving':(192,11),'brushed':(113,32),
             'ribbon':(200,36),'ignition':(210,152)}
extra_sizes.update({'panel-lens':(512,36),'panel-light':(512,36),'panel-weave':(32,32)})
assert len(files)==37,len(files)
for f in files:
    text=f.read_text()
    assert 'http:' not in text.replace('http://www.w3.org/2000/svg','')
    root=ET.fromstring(text)
    dimensions=tuple(int(root.get(i)) for i in ('width','height'))
    assert 'Prism |' in text, f
    assert not re.search(r'<(?:image|script|foreignObject)\b|(?:xlink:)?href=',text),f
    if f.stem in extra_sizes:
        assert dimensions==extra_sizes[f.stem],(f,dimensions)
    ids={node.get('id') for node in root.iter() if node.get('id')}
    assert all(i in ids for i in re.findall(r'url\(#([\w.-]+)\)',text))
    for k in (1,2):
        proc=subprocess.run(['/usr/bin/rsvg-convert','-z',str(k),str(f)],capture_output=True,check=True)
        assert not proc.stderr,(f,proc.stderr)
        im=Image.open(BytesIO(proc.stdout)).convert('RGBA')
        assert im.size==tuple(i*k for i in dimensions)
        pix=np.asarray(im)
        assert pix[:,:,3].max()>0
        h=hashlib.sha256(proc.stdout).hexdigest()
        if f.parent.name=='controls':
            assert dimensions==(34,34),(f,dimensions)
            assert not pix[0,0,3] and pix[17*k,17*k,3]>220,(f,k)
            assert h not in assets,(f,k,'duplicate control')
            assets.add(h)
        if f.stem.endswith(('-inactive','-active')):
            energy[(f.stem,k)]=np.sum(pix[:,:,:3].astype(float)*pix[:,:,3,None])
        if f.stem=='vents':
            lamps=pix[4*k,:,0].astype(float)*pix[4*k,:,3]>25500
            assert np.count_nonzero(lamps & ~np.roll(lamps,1))==3,(f,k,lamps)
        if f.stem=='ignition':
            lit=pix[77*k,:,0].astype(float)*pix[77*k,:,3]>19000
            # The fine edge traces also light up. Only count full-width lenses.
            edges=np.flatnonzero(np.diff(np.r_[False,lit,False]))
            widths=edges[1::2]-edges[::2]
            assert np.count_nonzero(widths>=12*k)==3,(f,k,widths)
        if f.stem.startswith('frame'):
            assert dimensions==(72,72)
            assert not pix[20*k:52*k,20*k:52*k,3].any()
            for j in range(4):
                side=np.rot90(pix,j)
                assert np.all(side[:9*k,35*k:37*k,:3]==[2,3,7]),(f,k,j)
                assert np.all(side[:9*k,35*k:37*k,3]==255),(f,k,j)
                if 'active' in f.stem and 'inactive' not in f.stem:
                    assert side[0,22*k,0]>=243 and side[0,22*k,1]<=60,(f,k,j)
        if f.stem.startswith('header'):
            assert dimensions==(32,10)
            assert np.all(pix[k:9*k,15*k:17*k,:3]==[2,3,7]),(f,k)
    print(f.name,'1× 2× OK')
for (name,k),value in energy.items():
    if name.endswith('-inactive'):
        assert value<energy[(name.replace('-inactive','-active'),k)],(name,k)
print('37 GTK materials, 74 native librsvg raster checks OK')
print('Three distinct lamp openings and brighter active artwork at both scales')
for f in [theme/'gtk-3.0/gtk.css',gtk/'gtk.css',gtk/'libadwaita.css',gtk/'blackout/frame-gtk4.css']:
    css=f.read_text()
    if f.name!='frame-gtk4.css':
        marker='/* Scarlet Protocol 10.8 • Prism */'
        assert css.count(marker)==1 and css.count('/* end Prism */')==1,f
        paint=css.split(marker)[1].split('/* end Prism */')[0]
        assert not re.search(r'(?m)(?:^|[;{])\s*(?:min-(?:width|height)|padding|margin|border-width|font-size|-gtk-icon-source)(?:-\w+)?\s*:',paint),f
        if f.parent.name=='gtk-4.0':
            assert paint.lstrip().startswith('@media (not (prefers-contrast: more)) {'),f
    headers=re.findall(r'\{([^{}]*header-(?:slit|rail)-[^{}]*)\}',css)
    assert len(headers)==({'gtk-3.0':8,'gtk-4.0':4,'blackout':4}[f.parent.name]),f
    for block in headers:
        for prop in ('position','size','repeat'):
            assert block.count('background-'+prop+':')==1
            assert len(re.search('background-'+prop+':([^;]*);',block)[1].split(','))== (3 if 'panel-lens.svg' in block else 4 if 'panel-weave.svg' in block else 5)
    print(f.relative_to(theme),len(headers),'header blocks, clean')
    for asset in re.findall(r'url\("([^"]+\.svg)"\)',css):
        if asset.startswith('resource:///'):
            assert Gio.File.new_for_uri(asset).query_exists(None),(f,asset)
        else:
            assert (f.parent/asset).is_file(),(f,asset)
            referenced.add((f.parent/asset).resolve())
assert all(f.resolve() in referenced for f in files),'A Prism material is unused'
print('All SVG references resolve and all 37 drawings are used')
