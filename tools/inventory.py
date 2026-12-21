"""Identify AFS members by signatures and track their exact source extents."""
from disc import *
import json, numpy as np, argparse

def scan(n):
    d=Disc(n)
    track=np.memmap(d.path,'u1','r').reshape(-1,2352)
    for path,(a,size) in d.files.items():
        if not path.endswith('.AFS'):continue
        base=a-45000
        b=track[base:base+256,16:2064].tobytes()
        assert b[:4]==b'AFS\0'
        for i in range(u32(b,4)):
            off,s=struct.unpack_from('<II',b,i*8+8)
            assert off%2048==0 and off+s<=size
            pos=off//2048
            data=track[base+pos,16:80].tobytes()
            kind='sfd' if data.startswith(b'\0\0\1\xba') else 'adx' if b'(c)CRI' in data else 'tile' if s==131072 else 'data'
            yield dict(id=f'{path[:-4]}_{i:03}',disc=n,lba=a+pos,size=s,kind=kind,header=data[:8].hex())

def inventory():
    return json.loads((SOURCE/'inventory.json').read_text())

def member(row):
    return Disc(row['disc']).read(row['lba'],row['size'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    rows=[]
    for n in (1,2,3):
        r=list(scan(n))
        rows.extend(r)
        print(n,len(r),collections.Counter(x['kind'] for x in r))
        for k in sorted(set(x['id'].split('_')[0] for x in r)):
            group=[x for x in r if x['id'].startswith(k+'_')]
            print(k,dict(collections.Counter(x['kind'] for x in group)),[(x['id'][-3:],x['size'],x['header']) for x in group if x['kind']=='data'][:2])
    print(rows[0])
    if args.write:(SOURCE/'inventory.json').write_text(json.dumps(rows,indent=1))
