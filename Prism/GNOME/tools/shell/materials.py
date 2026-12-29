#!/usr/bin/python3 -I
from pathlib import Path
import re,sys,subprocess,io
import numpy as np
import hashlib,xml.etree.ElementTree as ET
from PIL import Image
s=Path(sys.argv[1])
palette={'on':'#ffffff','off':'#ff7894','hot':'#ffffff','hover':'#ffffff'}
def lum(rgb):
    c=np.asarray(rgb)/255
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4) @ np.array([.2126,.7152,.0722])
def surface(f,factor):
    img=subprocess.run(['rsvg-convert','-z',str(factor),f],capture_output=True,check=True)
    assert not img.stderr,(f,img.stderr)
    return np.asarray(Image.open(io.BytesIO(img.stdout)).convert('RGBA'))
refs=set()
for css in s.glob('*.css'):
    for ref in re.findall(r'url\("([^"]+)"\)',css.read_text()):
        if ref.startswith('resource:///'):
            assets=subprocess.check_output(['gresource','list','/usr/share/gnome-shell/gnome-shell-theme.gresource'],text=True)
            assert ref.removeprefix('resource://') in assets.splitlines(),(css,ref)
            continue
        refs.add(ref)
        assert (s/ref).is_file(),(css,ref)
figures=sorted((s/'ruby').glob('*.svg'))
assert all('ruby/'+p.name in refs for p in figures),[p.name for p in figures if 'ruby/'+p.name not in refs]
for f in figures:
    xml=ET.fromstring(f.read_bytes())
    w,h=int(xml.attrib['width']),int(xml.attrib['height'])
    assert all(k in set(x.get('id') for x in xml.iter()) for k in re.findall(r'url\(#(.*?)\)',f.read_text())),f
    assert not re.search(r'<(script|image|text)\b|href=|file:|/home/', f.read_text()),f
    for factor in [1,2]:
        pix=surface(f,factor)
        assert pix.shape[:2]==(factor*h,factor*w),f
        if f.name.startswith('arrow-'):
            # The arrow plate overlays the quick key. Its transparent center
            # must reveal the key state. GNOME supplies the opaque arrow.
            assert pix[0,0,3]==0 and np.max(pix[:,:,3])>80 and 32<pix[h*factor//2,w*factor//2,3]<255, f
        else:
            assert np.max(pix[:,:,3])==255, f
        if f.name=='panel.svg':
            for y in [2,h-3]:
                a=pix[y*factor,:,0].astype(int)
                assert all(a[32*i*factor]<40 and a[(32*i+12)*factor]>=220 for i in range(16))
    if f.name.startswith('tile-') and 'rtl' not in f.name:
        a=surface(f,1)
        b=surface(f.with_name(f.stem+'-rtl.svg'),1)
        assert np.mean(np.abs(a.astype(int)-b[:,::-1]))<.25
        mode=f.stem[5:]
        for region,t,b,fg in [('two rows',9,39,palette[mode]),('line',17,32,palette[mode])]:
            luminance=lum(a[t:b,44:144,:3])
            ratio=(lum(list(bytes.fromhex(fg[1:])))+.05)/(luminance+.05)
            assert np.min(ratio)>=4.5, (f,region,np.min(ratio))
            print(f.stem,region, 'low / 5th / median', np.round(np.percentile(ratio,[0,5,50]),2))
print(len(figures), 'Shell materials,',len(figures)*2,'native renders and all CSS references checked.')

