"""Compare built discs with retail outside changed extents, and check every SFD and ADX sector."""
from build import *
def check(n):
    src=Disc(n)
    dest=Disc(n,BUILD)
    program=executable(src['1ST_READ.BIN'])
    assert dest.files=={**src.files,'1ST_READ.BIN':(46000,len(program))}
    assert dest['1ST_READ.BIN']==program
    ip=bytearray(src.read(45000,32768))
    assert ip[0x3d]==ord('0')
    ip[0x3d]=ord('1')
    assert dest.read(45000,32768)==ip
    for p in src.dir.glob('*.bin'):
        if p!=src.path:assert (dest.dir/p.name).read_bytes()==p.read_bytes()
    rows=json.loads((dest.dir/'manifest.json').read_text())
    a=np.memmap(src.path,'u1','r').reshape(-1,2352)
    b=np.memmap(dest.path,'u1','r').reshape(-1,2352)
    assert a.shape==b.shape
    changed=np.zeros(len(b),bool)
    for item in rows:
        start=item['lba']-45000
        end=start+item['size']//2048
        assert not changed[start:end].any()
        changed[start:end]=True
    with src.path.open('rb') as original,dest.path.open('rb') as built:
        for start in range(0,len(a),8192):
            sl=slice(start,start+8192)
            # Bulk reads avoid alternating 4 KiB page faults between two large tracks.
            x=np.frombuffer(original.read(8192*2352),'u1').reshape(-1,2352)
            y=np.frombuffer(built.read(8192*2352),'u1').reshape(-1,2352)
            assert len(x)==len(y)==len(changed[sl])
            different=(x!=y).any(1)
            assert not (different & ~changed[sl]).any(),(n,start)
            assert np.array_equal(x[:,:16],y[:,:16])
            if different.any():
                packed=y[different].tobytes()
                assert regenerate(packed)==packed,(n,start)
    for r in rows:
        begin=r['lba']-45000
        portion=slice(begin,begin+r['size']//2048)
        assert hashlib.sha256(b[portion,16:2064].tobytes()).hexdigest()==r['sha256']
    counts=collections.Counter()
    for r in inventory():
        if r['disc']!=n or r['kind'] not in ['sfd','adx']:continue
        start=r['lba']-45000
        end=start+(r['size']+2047)//2048
        assert not changed[start:end].any(),r
        counts[r['kind']]+=1
        counts['bytes']+=r['size']
    print(n,len(rows),'extents, untouched recordings',dict(counts),'headers and parity verified',flush=True)
if __name__=='__main__':
    import sys
    for n in map(int,sys.argv[1:] or [1,2,3]):check(n)
