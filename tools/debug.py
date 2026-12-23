"""Isolated Flycast controller, window capture and guest framebuffer reader."""
from disc import *
import argparse, os, time, subprocess, shutil, uuid
import numpy as np
from PIL import Image
EMU=WORK/'emulator/flycast'
EXE=EMU/'flycast.exe'
PORT=int(os.environ.get('ES_GDB_PORT','32763'))
CABLES={'vga':0,'rgb':2,'tv':3}
BUTTONS={'a':4,'b':2,'x':1024,'y':512,'start':8,'up':16,'down':32,'left':64,'right':128}
def gdi(folder,n):
    names=[next(folder.glob(f'*{i}).bin')).name for i in range(1,4)]
    p=folder/f'Es Disc {n}.gdi'
    p.write_text(f'3\n1 0 4 2352 "{names[0]}" 0\n2 450 0 2352 "{names[1]}" 352800\n3 45000 4 2352 "{names[2]}" 0\n')
    return p
def instance():
    import psutil
    for p in psutil.process_iter(['exe']):
        if p.info['exe'] and Path(p.info['exe'])==EXE:return p
def start(folder,n,gdb=False,framebuffer=False,cable='tv'):
    if instance():raise ValueError('Project Flycast already active')
    disc=gdi(folder,n)
    (EMU/'emu.cfg').write_text(f"""[audio]
volume = 0
VmuSound = no
[config]
Debug.GDBEnabled = {'yes' if gdb else 'no'}
Debug.GDBPort = {PORT}
Debug.GDBWaitForConnection = no
UseReios = yes
Dreamcast.Cable = {CABLES[cable]}
rend.Resolution = 480
rend.EmulateFramebuffer = {'yes' if framebuffer else 'no'}
Dreamcast.SavestatePath = {WORK / 'emulator/states'}
[window]
fullscreen = no
width = 640
height = 480
""")
    shutil.copyfile(ROOT/'tools/debug.lua',EMU/'flycast.lua')
    for name in ['command','frame']:(EMU/name).unlink(missing_ok=True)
    with (EMU/'boot.log').open('ab') as out:
        proc=subprocess.Popen([str(EXE),str(disc)],cwd=EMU,stdout=out,stderr=out,creationflags=subprocess.CREATE_NO_WINDOW)
    print('Muted project Flycast',proc.pid,cable,disc)
def request(cmd,arg=0,length=0):
    p=instance()
    if not p:raise ValueError('Project Flycast is not running')
    id=uuid.uuid4().hex
    tmp=EMU/(id+'.tmp')
    tmp.write_text(f'{cmd} {id} {arg} {length}\n')
    tmp.rename(EMU/'command')
    if cmd=='quit':
        import psutil
        try:p.wait(8)
        except psutil.TimeoutExpired:
            raise TimeoutError('Exit pending. Close the project Flycast window normally to protect the VMU.')
        return
    done=EMU/(id+'.done')
    for i in range(2400 if cmd=='snapshot' else 300):
        if done.exists():
            print(cmd,'frame',done.read_text())
            return id
        time.sleep(.05)
    raise TimeoutError('No vblank response. See frame, boot.log and error.log.')
def capture_window():
    """Capture the final PowerVR output with the default graphics settings."""
    import ctypes, ctypes.wintypes, sys, threading
    proc=instance()
    if not proc:raise ValueError('Project Flycast is not running')
    sys.path.append(str(WORK/'cache/capture'))
    try:
        from windows_capture import WindowsCapture
    except ImportError as exc:
        raise RuntimeError('Install the optional window capture dependencies in docs/debug_tools.md') from exc
    user=ctypes.windll.user32
    handles=[]
    @ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_void_p)
    def find(hwnd,_):
        pid=ctypes.wintypes.DWORD()
        user.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
        if pid.value==proc.pid and user.IsWindowVisible(hwnd):
            rect=ctypes.wintypes.RECT()
            user.GetClientRect(hwnd,ctypes.byref(rect))
            if rect.right>=320 and rect.bottom>=240:handles.append(hwnd)
        return True
    user.EnumWindows(find,0)
    if len(handles)!=1:raise RuntimeError('Expected one visible project Flycast window')
    capture=WindowsCapture(window_hwnd=handles[0],cursor_capture=False)
    done=threading.Event()
    path=WORK/'ui'/('window-'+uuid.uuid4().hex[:10]+'.png')
    @capture.event
    def on_frame_arrived(frame,capture_control):
        if not done.is_set():
            frame.save_as_image(str(path))
            done.set()
    @capture.event
    def on_closed():done.set()
    control=capture.start_free_threaded()
    try:done.wait(8)
    finally:control.stop()
    if not path.is_file():raise TimeoutError('No Flycast window frame received')
    print(path)

def video_mode():
    id=request('video')
    ctrl,size,sync,load,blank=map(int,(EMU/(id+'.txt')).read_text().split())
    interlaced=bool(sync&0x10)
    vga_clock=bool(ctrl&0x800000)
    print('FB_R_CTRL',hex(ctrl),'FB_R_SIZE',hex(size),'SPG_CONTROL',hex(sync),
          'SPG_LOAD',hex(load),'SPG_VBLANK',hex(blank))
    if not ctrl&1:
        return 'display disabled'
    # Scan timing comes from the sync generator. The SDK's FB_R_SIZE
    # encodes the read window, which can be shorter than the active signal.
    active=(blank&1023)-((blank>>16)&1023)
    if vga_clock and not interlaced and load==0x020c0359 and active==480:
        return 'VGA 480p'
    if not vga_clock and interlaced:
        return 'TV interlaced'
    return 'other video timing'

def capture():
    id=request('shot')
    frame,base,ctrl,size=map(int,(EMU/(id+'.txt')).read_text().split())
    data=np.fromfile(EMU/(id+'.bin'),'<u2').reshape(480,640)
    print('FB',hex(base),hex(ctrl),hex(size))
    mode=ctrl>>2&3
    if mode>1:raise ValueError('Unsupported pixel format')
    rgb=np.stack([((data>>(10+mode))&31)*255//31,((data>>5)&(63 if mode else 31))*255//(63 if mode else 31),(data&31)*255//31],axis=2).astype('uint8')
    path=WORK/'ui'/f'{frame:07}-{id[:6]}.png'
    Image.fromarray(rgb).save(path)
    print(path)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cmd',choices=['start','stop','shot','window','press','snapshot','dump','status','axis','watch','video'])
    p.add_argument('arg',nargs='?',default='1')
    p.add_argument('length',nargs='?',type=int,default=5)
    p.add_argument('--original',action='store_true')
    p.add_argument('--gdb',action='store_true')
    p.add_argument('--cable',choices=CABLES,default='tv',help='Flycast cable at boot')
    p.add_argument('--framebuffer',action='store_true',help='Use full framebuffer emulation for raw VRAM captures')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    if a.cmd=='start':
        from build import BUILD
        folder=(SOURCE if a.original else BUILD)/('disc'+a.arg)
        if not a.write:print('Would start muted',EXE,folder,a.cable)
        else:start(folder,a.arg,a.gdb,a.framebuffer,a.cable)
    elif a.cmd=='video':print(video_mode())
    elif a.cmd=='status':print(instance(),(EMU/'frame').read_text() if (EMU/'frame').exists() else '-')
    elif a.cmd=='stop':request('quit')
    elif a.cmd=='shot':capture()
    elif a.cmd=='window':capture_window()
    elif a.cmd=='watch':
        addr=int(a.arg,0)
        if addr%4 or not 0x8c000000<=addr<=0x8cfffffc or not 1<=a.length<=36000:raise ValueError('Use aligned RAM and 1..36000 frames')
        print(EMU/(request('watch',addr,a.length)+'.trace'))
    elif a.cmd=='press':request('input',BUTTONS[a.arg],a.length)
    elif a.cmd=='axis':
        if a.arg not in ['1','2'] or not -128<=a.length<=127:raise ValueError('Use axis 1 or 2 and -128..127')
        request('axis',int(a.arg),a.length+128)
    elif a.cmd=='dump':
        addr=int(a.arg,0)
        if addr%4 or a.length%4 or not 0x8c000000<=addr<addr+a.length<=0x8d000000:raise ValueError('Use aligned main RAM')
        print(EMU/(request('dump',addr,a.length)+'.bin'))
    elif a.cmd=='snapshot':
        if not a.arg.replace('_','').isalnum():raise ValueError('Use a simple state name')
        id=request('snapshot')
        for ext in ['ram','vram']:
            path=WORK/'emulator/states'/f'{a.arg}-{id[:6]}.{ext}'
            (EMU/(id+'.'+ext)).rename(path)
            print(path)
