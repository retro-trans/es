"""Read the original or rebuilt GD-ROM high-density track without modifying it."""
from pathlib import Path
import struct, collections

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
SOURCE = WORK / 'source'
def u32(b,i=0):
    return struct.unpack_from('<I',b,i)[0]

class Disc:
    def __init__(self,n,folder=SOURCE):
        self.dir = folder / f'disc{n}'
        self.path = next(self.dir.glob('*3).bin'))
        self.files = {}
        pvd = self.read(45016,2048)
        assert pvd[1:6] == b'CD001'
        self.index('',u32(pvd,158),u32(pvd,166))

    def read(self,lba,size):
        assert lba >= 45000
        with self.path.open('rb') as f:
            f.seek((lba-45000)*2352)
            raw = f.read((size+2047)//2048*2352)
        data = b''.join(raw[i+16:i+2064] for i in range(0,len(raw),2352))[:size]
        if len(data)!=size:
            raise EOFError(lba,size)
        return data

    def index(self,prefix,lba,size):
        b = self.read(lba,size)
        i=0
        while i<size:
            if b[i]==0:
                i=(i//2048+1)*2048
                continue
            name=b[i+33:i+33+b[i+32]]
            if name not in (b'\0',b'\1'):
                path=prefix+name.decode('cp932').split(';')[0]
                a,s=u32(b,i+2),u32(b,i+10)
                if b[i+25]&2:
                    self.index(path+'/',a,s)
                else:
                    self.files[path]=(a,s)
            i+=b[i]

    def __getitem__(self,path):
        return self.read(*self.files[path])

if __name__=='__main__':
    import sys
    for n in sys.argv[1:] or ['1']:
        d=Disc(n)
        print(n,len(d.files),collections.Counter(Path(k).suffix for k in d.files))
        for k,v in list(d.files.items())[:20]:
            print(k,*v)
