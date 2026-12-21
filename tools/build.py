"""Build only under work/output. Never overwrite the archive or source track."""
from vwf import Renderer,read
from inventory import *
from native_subs import executable,extents
from debug import gdi,instance
from mode1_sector import regenerate
import hashlib, shutil
VERSION='0.5.0'
BUILD=WORK/'output'/VERSION
def sha(b):
    return hashlib.sha256(b).hexdigest()
def apply(f,row,data):
    if len(data)!=row['size'] or len(data)%2048:raise ValueError(row)
    start=(row['lba']-45000)*2352
    for i in range(0,len(data),8192*2048):
        chunk=data[i:i+8192*2048]
        pos=start+i//2048*2352
        f.seek(pos)
        old=f.read(len(chunk)//2048*2352)
        arr=np.frombuffer(old,dtype='u1').reshape(-1,2352).copy()
        arr[:,16:2064]=np.frombuffer(chunk,dtype='u1').reshape(-1,2048)
        if arr.tobytes()==old:continue
        raw=regenerate(arr.tobytes())
        f.seek(pos)
        f.write(raw)

def run(n,tiles,exe,write,verify=False):
    d=Disc(n)
    extras=extents(d,exe)
    todo=[r for r in inventory() if r['disc']==n and r['id'] in tiles]
    assert all(r['kind']=='tile' for r in todo)
    blobs={**tiles}
    for k,lba,b in extras:
        blobs[k]=b
        todo.append(dict(id=k,lba=lba,size=len(b)))
    todo.sort(key=lambda r:r['lba'])
    print('Disc',n,len(todo),'extents',sum(r['size'] for r in todo),'bytes',todo[0],flush=True)
    dest=BUILD/f'disc{n}'
    path=dest/d.path.name
    if not (write or verify):return
    if write:
        # Never replace a mounted image. A fresh version in a separate
        # directory can be built while the previous one is still playing.
        if dest.exists() and instance():raise ValueError('Stop the project emulator before rebuilding existing images')
        dest.mkdir(parents=True,exist_ok=True)
        if path.resolve()==d.path.resolve() or (path.exists() and path.samefile(d.path)):raise ValueError(path)
        for src in d.dir.glob('*.bin'):
            if src!=d.path:shutil.copyfile(src,dest/src.name)
        shutil.copyfile(next(d.dir.glob('*.cue')),dest/next(d.dir.glob('*.cue')).name)
        shutil.copyfile(d.path,path)
    manifest=[]
    with path.open('r+b' if write else 'rb') as out:
        for r in todo:
            k=r['id']
            data=blobs[k]
            if write:apply(out,r,data)
            manifest.append(dict(id=k,lba=r['lba'],size=len(data),sha256=sha(data)))
    built=Disc(n,BUILD)
    expected={**d.files,'1ST_READ.BIN':(extras[1][1],len(exe))}
    if built.files!=expected or built['1ST_READ.BIN']!=exe:raise ValueError('File table or boot payload mismatch')
    for r in manifest:
        if sha(built.read(r['lba'],r['size']))!=r['sha256']:raise ValueError(r)
    if write:
        gdi(dest,n)
        (dest/'manifest.json').write_text(json.dumps(manifest,indent=1))
    print('Verified all replacements on',n,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    p.add_argument('--verify',action='store_true')
    p.add_argument('--disc',type=int,choices=[1,2,3])
    a=p.parse_args()
    tiles=Renderer().render()
    exe=executable(Disc(1)['1ST_READ.BIN'])
    for n in [a.disc] if a.disc else (1,2,3):
        assert Disc(n)['1ST_READ.BIN']==Disc(1)['1ST_READ.BIN']
        run(n,tiles,exe,a.write,a.verify)
