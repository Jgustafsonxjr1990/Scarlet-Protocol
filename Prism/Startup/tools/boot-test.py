#!/usr/bin/python3
"""Diskless visual tests. Only private temporary UEFI vars or a throwaway RAM disk."""
import json,sys,shutil,subprocess as sp,tempfile,time,os,select
from pathlib import Path
from PIL import Image,ImageChops
P=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=True,parents=True)
os.umask(0o077)
class VM:
    def __init__(self,*args):
        self.p=sp.Popen(['qemu-system-x86_64','-machine','q35,accel=kvm:tcg','-m','384','-nic','none','-vga','std','-display','none','-no-reboot','-monitor','none','-qmp','stdio',*args],stdin=sp.PIPE,stdout=sp.PIPE,bufsize=0)
        self.read()
        self.call('qmp_capabilities')
    def read(self):
        if not select.select([self.p.stdout],[],[],25)[0]: raise TimeoutError('monitor')
        message=self.p.stdout.readline()
        if not message:raise RuntimeError('QEMU exited')
        return json.loads(message)
    def call(self,name,**args):
        self.p.stdin.write((json.dumps({'execute':name,'arguments':args})+'\r\n').encode())
        self.p.stdin.flush()
        while True:
            reply=self.read()
            if 'return' in reply:return reply['return']
            if 'error' in reply:raise RuntimeError(reply)
    def shot(self,filename):
        result=out/(filename+'.png')
        self.call('screendump',filename=str(result),format='png')
        im=Image.open(result).convert('RGB')
        print(filename,im.size,flush=True)
        return im
    def key(self,k):
        self.call('human-monitor-command',**{'command-line':'sendkey '+k})
        time.sleep(.28)
    def done(self):
        if self.p.poll() is None:
            self.p.terminate()
            try:self.p.wait(6)
            except sp.TimeoutExpired:self.p.kill(); self.p.wait()

def grub(tmp,mode):
    D=Path('/boot/grub/themes/scarlet-afterglow') if sys.argv[2]=='grub-installed' else P/'system'/('compact' if sys.argv[2]=='grub-compact' else 'grub')
    boot=tmp/'esp/EFI/BOOT'; boot.mkdir(parents=True)
    cfg=tmp/'menu.cfg'
    path='(memdisk)/boot/grub/themes/afterglow'
    text='''insmod all_video
insmod gfxterm
insmod gfxmenu
insmod png
loadfont (memdisk)/boot/grub/fonts/unicode.pf2
set gfxmode='''+mode+''',auto
terminal_output gfxterm
'''
    for file in sorted(D.glob('*.pf2')):text+='loadfont '+path+'/'+file.name+'\n'
    text+='set theme='+path+'/theme.txt\nexport theme\nset timeout=5\nset default=0\n'
    for entry in ['Kali GNU/Linux','Advanced options for Kali GNU/Linux','Windows Boot Manager (on /dev/nvme0n1p1)','UEFI Firmware Settings']:
        text+="menuentry '"+entry+"' {\n  echo 'QA - menu only'\n  sleep 3\n}\n"
    cfg.write_text(text)
    sp.run(['grub-script-check',cfg],check=True)
    sp.run(['grub-mkstandalone','-O','x86_64-efi','--locales=','--themes=','--fonts=unicode','-o',boot/'BOOTX64.EFI','boot/grub/grub.cfg='+str(cfg)]+['boot/grub/themes/afterglow/'+x.name+'='+str(x) for x in D.glob('*')],check=True)
    shutil.copyfile('/usr/share/OVMF/OVMF_VARS_4M.fd',tmp/'vars.fd')
    vm=VM('-drive','if=pflash,unit=0,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd','-drive','if=pflash,unit=1,format=raw,file='+str(tmp/'vars.fd'),'-drive','if=none,id=esp,format=raw,readonly=on,file=fat:'+str(tmp/'esp'),'-device','virtio-blk-pci,drive=esp,bootindex=1')
    try:
        tag='grub-'+mode
        for _ in range(58):
            time.sleep(.48)
            a=vm.shot(tag)
            r,g,b=a.getpixel((int(a.width*.10),int(a.height*.35)))
            if r>75 and r>g*2 and r>b:break
        time.sleep(.18)
        a=vm.shot(tag)
        time.sleep(1.28)
        later=vm.shot(tag+'-charge')
        change=ImageChops.difference(a,later)
        print('Timeout change',change.getbbox(),flush=True)
        zone=(int(a.width*.065),int(a.height*.81),int(a.width*.51),int(a.height*.81)+16)
        assert change.crop(zone).getbbox(), 'No moving countdown strip'
        assert not change.crop((0,0,a.width,int(a.height*.74))).getbbox(), 'Unexpected region changed' 
        vm.key('down');time.sleep(.65)
        b=vm.shot(tag+'-down')
        print('selection moved',ImageChops.difference(a,b).getbbox())
        vm.key('down');time.sleep(.4);vm.shot(tag+'-third');vm.key('up');vm.key('up');time.sleep(.37)
        c=vm.shot(tag+'-up')
        dif=ImageChops.difference(b,c).getbbox()
        if not dif or (dif[2]-dif[0])<a.width*.3: raise ValueError('selection did not move')
    finally:vm.done()
if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='scarlet-boot-') as scratch:
        tmp=Path(scratch)
        if sys.argv[2] in ('grub','grub-installed','grub-compact'):grub(tmp,sys.argv[3])
