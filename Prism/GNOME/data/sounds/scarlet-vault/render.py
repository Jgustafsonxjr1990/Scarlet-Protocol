"""Offline Scarlet Vault renderer. Python 3, NumPy, SciPy, libsndfile."""
import ctypes as c
from pathlib import Path
import zlib
import numpy as np
from scipy.signal import butter, sosfilt

root = Path(__file__).resolve().parent
R = 48000
tau = 2*np.pi
lib = c.CDLL("libsndfile.so.1")
class Info(c.Structure):
    _fields_ = [('frames',c.c_int64)] + [(k,c.c_int) for k in 'rate channels fmt sections seekable'.split()]

lib.sf_open.restype = c.c_void_p
def audio(path, samples=None):
    write = samples is not None
    fmt = 0x200060 if path.suffix == '.oga' else 0x10002
    info = Info(0,R,2,fmt) if write else Info()
    h = c.c_void_p(lib.sf_open(bytes(path),32 if write else 16,c.byref(info)))
    if not h: raise IOError(path)
    try:
        if write:
            samples = np.ascontiguousarray(samples,np.float32)
        else:
            assert (info.rate,info.channels,info.fmt)==(R,2,fmt)
            samples = np.empty((info.frames,2),np.float32)
        fn = lib.sf_writef_float if write else lib.sf_readf_float
        n = fn(h,c.c_void_p(samples.ctypes.data),c.c_int64(len(samples)))
        if n != len(samples): raise IOError(path)
    finally:
        if lib.sf_close(h): raise IOError(path)
    return samples

# body decay, crystal, hammer, air, pitch travel, attack, reflection send
voices = {
 'tactile':(.016,.22,1.3,.05,.04,.002,.055),
 'glide':(.036,.29,.65,.38,.17,.006,.09),
 'latch':(.042,.45,1.2,.16,.07,.002,.104),
 'link':(.069,.67,.75,.12,.03,.004,.115),
 'glass':(.119,.93,.47,.045,.012,.006,.143),
 'beacon':(.135,.76,.55,.09,.025,.008,.13),
 'warning':(.091,.38,.91,.15,.06,.005,.09),
 'velvet':(.31,.51,.41,.23,.026,.029,.175),
}

def pan(x,p):
    return x[:,None]*np.sqrt([1-p,1+p])

def synth(name,family,ms,direction,notes):
    rng = np.random.default_rng(zlib.crc32(name.encode()))
    decay,crystal,hit,air,bend,attack,room = voices[family]
    t = np.arange(ms*48)/R
    mix = np.zeros((len(t),2))
    def brush(low,high):
        b = sosfilt(butter(2,[low,high],fs=R,btype='bandpass',output='sos'),rng.normal(size=len(t)))
        return b/b.std()
    # Two bands crossfade as the shell moves. Independent side texture.
    u = t/t[-1]
    a = u if direction>=0 else 1-u
    for side in [-.68,.68]:
        breath = brush(350,1070)*(1-a)+brush(1340,3260)*a
        mix += pan(.19*air*breath*np.sin(np.pi*u)**2*(1-u)**2,side)
    grain = brush(920,4400)
    for i,note in enumerate(notes):
        start,key = map(int,note.split(':'))
        j = start*48
        x = t[:len(t)-j]
        f = 440*2**((key-69)/12)
        pos = .39*direction*(2*i/max(1,len(notes)-1)-1) if len(notes)>1 else .12
        d = min(decay,x[-1]/4.2)
        def env(rise,tail):
            return -np.expm1(-x/rise)*np.exp(-x/tail)
        phase = tau*f*(x+direction*bend*(x+.045*np.expm1(-x/.045)))
        # Pitched felt mallet with a short falling bass transient.
        bass = 72+f*.095
        knock = np.sin(tau*(bass*x-.62*np.expm1(-x/.007)))
        contact = grain[j:]*env(.0009,.004)*.13
        layer = pan(hit*(.93*knock*env(.002,min(.027,d))+contact),pos*.19)
        body = np.sin(phase+.21*np.sin(phase*2.01)*np.exp(-x/.019))
        if family=='warning':
            body += .29*np.sin(phase*1.059)*np.exp(-x/.08)
        if family=='velvet':
            body += .43*np.sin(phase*.501)+.22*np.sin(phase*1.501)
        layer += pan(body*env(attack,d),pos)
        # Split glass doublet, plate and much shorter high pin resonance.
        plate = 2.71 if family in ('latch','tactile','warning') else 2.998
        for ratio,level,tail,p in [(2.001,.31,.82,-.49),(1.993,.26,.89,.49),
                                   (plate,.24,.55,.32),(4.184,.108,.23,-.62),
                                   (6.33,.064,.13,.51)]:
            ring = np.sin(phase*ratio*rng.uniform(.999,1.001))
            layer += pan(crystal*level*ring*env(.0018,d*tail),p+pos*.48)
        mix[j:] += layer*(.89**i)
    dry = mix.copy()
    for delay,l,r in [(7,.9,.24),(13,.28,.81),(23,.52,.15),(31,.11,.37),(49,.24,.2)]:
        k = delay*48
        mix[k:] += dry[:-k,::-1]*room*[l,r]
    mix = sosfilt(butter(2,[44,7600],btype='bandpass',fs=R,output='sos'),mix,axis=0)
    mix *= (np.sin(np.minimum(t/.002,1)*tau/4)**2 *
            np.sin(np.minimum(t[::-1]/min(.14,t[-1]*.24),1)*tau/4)**2)[:,None]
    return mix/np.max(abs(mix))

def db(v):
    return 20*np.log10(v)

clips = {}
rows = ['event,family,frames,seconds,peak_dBFS,rms_dBFS']
def audit(name,family,path,frames):
    y = audio(path)
    peak = db(abs(y).max())
    assert len(y)==frames and -35<peak<-14 and np.isfinite(y).all(), name
    assert np.std(y[:,0]-y[:,1])>.01*np.std(y),name
    rows.append(f'{name},{family},{frames},{frames/R:.3f},{peak:.2f},{db(np.sqrt(np.mean(y*y))):.2f}')
    return y

for line in (root/'score.txt').read_text().splitlines():
    if not line or line.startswith('#'): continue
    name,voice,ms,level,move,*notes = line.split()
    path = root/'stereo'/(name+'.oga')
    ms = int(ms)
    src = synth(name,voice,ms,int(move),notes)
    gain = float(level)
    for _ in range(3):
        audio(path,src*10**(gain/20))
        error = float(level)-db(abs(audio(path)).max())
        if abs(error)<.3: break
        gain += error
    clips[name] = audit(name,voice,path,48*ms)
    label = path.with_suffix('.sound')
    if not label.exists():
        label.write_text('[Sound Data]\nDisplayName='+name.replace('-',' ').capitalize()+'\n')
assert len(clips)==62 and len({zlib.crc32(y.tobytes()) for y in clips.values()})==62
playlist = """desktop-login button-pressed button-released window-focus window-open window-close
panel-open panel-close launcher-open core-open screen-capture device-added device-removed
message-new-instant message-new-email dialog-warning outcome-success desktop-screen-lock desktop-logout"""
parts = []
timeline = []
for name in playlist.split():
    timeline.append(f'{sum(map(len,parts))/R:.3f} {name}')
    parts.extend([clips[name],np.zeros((48*175,2))])
reel = root.parent/'sample-reel.wav'
track = np.concatenate(parts)
audio(reel,track)
audit(reel.stem,'reel',reel,len(track))
reel.with_suffix('.txt').write_text('\n'.join(timeline)+'\n')
(root.parent/'validation.csv').write_text('\n'.join(rows)+'\n')
print(rows[-1])
