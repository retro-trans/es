"""Build the SH-4 caption payload from the existing English timed text, without a video encoder."""
from vwf import read, FONT, WORK, ROOT, Disc, inventory, u32, Image, ImageDraw, ImageFont
import argparse,collections,struct,json,subprocess,hashlib,functools
from pathlib import Path
from PIL import ImageFilter
import vmu

OUT=WORK/'cache/native'
ORIGINAL='87f8a7012dde9f315692d557ff88247fec89f3627174670872d29718d4e1b750'
BASE=0x8cfc9700
HEIGHT=26
def table(name,typ,items):
    def item(x):
        return str(x) if isinstance(x,int) else '{'+','.join(map(str,x))+'}'
    return 'static const '+typ+' '+name+'[] = {\n'+''.join(','.join(map(item,items[i:i+24]))+',\n' for i in range(0,len(items),24))+'};\n'

def glyphs():
    f=ImageFont.truetype(FONT,22)
    glyph=[(0,0)]*128
    # Each pixel uses one coverage bit and three bits of gray. OR-ing a
    # neighboring letter's black edge (1) leaves every ink shade intact.
    def rgb(n):
        # ARGB4444. Zero is transparent, one is opaque black.
        return 0xf000 | (((n>>1)*15+3)//7)*0x111 if n else 0
    palette=[rgb(i&15) | (rgb(i>>4)<<16) for i in range(256)]
    bits=[]
    for i in range(32,127):
        ch=chr(i)
        l,t,r,b=f.getbbox(ch,anchor='ls')
        w=max(2,round(f.getlength(ch)/2))
        img=Image.new('L',(2*w+4,HEIGHT))
        tmp=Image.new('L',(max(2,r-l),HEIGHT))
        ImageDraw.Draw(tmp).text((-l,19),ch,255,font=f,anchor='ls')
        ink=tmp.getbbox()
        if ink:
            assert ink[1]>0 and ink[3]<HEIGHT
            cut=tmp.crop((ink[0],0,ink[2],HEIGHT))
            width=min(2*w-1,cut.width)
            img.paste(cut.resize((width,HEIGHT),Image.Resampling.LANCZOS),(2+(2*w-width)//2,0))
        glyph[i]=(len(bits),w)
        # Round off the corners of a two-pixel dilation using a 5x5 disk.
        core=img.point(lambda x: 255 if x>=90 else 0)
        near=core.filter(ImageFilter.MaxFilter(3))
        ring=near.copy()
        for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):
            ring.paste(255,(dx,dy,dx+img.width,dy+HEIGHT),near)
        a=[1+2*((x*7+127)//255) if edge else 0
           for x,edge in zip(img.tobytes(),ring.tobytes())]
        bits.extend(x | y<<4 for x,y in zip(a[::2],a[1::2]))
    glyph[0]=glyph[32]
    assert len(bits)<65536
    return glyph,palette,bits

def button_prompt(guide=False):
    # A fully transparent surround keeps the cue legible over all three layers.
    scale=4
    w,h=(28,28) if guide else (140,48)
    img=Image.new('RGBA',(w*scale,h*scale))
    pen=ImageDraw.Draw(img)
    def label(x,y,s,size,color,stroke):
        face=ImageFont.truetype(FONT,size*scale)
        l,t,r,b=face.getbbox(s)
        pen.text((x*scale-(l+r)//2,y*scale-(t+b)//2),s,color,font=face,
                 stroke_width=stroke*scale,stroke_fill='black')
    if not guide:label(44,24,'Press',29,'white',3)
    x,y=(14,14) if guide else (114,24)
    radii=(14,12,11) if guide else (23,20,18)
    for radius,color in zip(radii,('black','#fff5ce','#ffcf39')):
        pen.ellipse(((x-radius)*scale,(y-radius)*scale,
                     (x+radius)*scale-1,(y+radius)*scale-1),color)
    label(x,y,'X' if guide else 'A',20 if guide else 30,'black',0)
    img=img.resize((w,h),Image.Resampling.LANCZOS)
    # ARGB4444, with zero alpha outside the icon.
    pixels=[0 if a<128 else 0xf000|((r>>4)<<8)|((g>>4)<<4)|(b>>4)
            for r,g,b,a in struct.iter_unpack('4B',img.tobytes())]
    assert pixels.count(0)==sum(a<128 for a in img.getchannel('A').tobytes())
    name='guide_icon' if guide else 'prompt'
    return f'#define {name.upper()}_W {w}\n#define {name.upper()}_H {h}\n'+table(name,'u16',pixels)

def wrap(text,font):
    def width(s):return sum(font[ord(ch)][1] for ch in s)
    result=[]
    for block in text.splitlines():
        words=block.split()
        @functools.lru_cache(None)
        def best(i):
            if i==len(words):return (0,[])
            options=[]
            for j in range(i+1,len(words)+1):
                part=' '.join(words[i:j])
                w=width(part)
                if w>280:break
                score,tail=best(j)
                options.append((score+100000+(280-w)**2-(700 if part.endswith(('.',',','!','?')) else 0),[part]+tail))
            return min(options)
        result+=best(0)[1]
    assert ' '.join(result)==' '.join(text.split())
    return result

def generate():
    font,pal,bits=glyphs()
    ds={n:Disc(n) for n in (1,2,3)}
    data={**read('movies'),**read('voices')}
    groups=collections.defaultdict(dict)
    for r in inventory():
        if r['kind'] not in ('sfd','adx'):continue
        d=ds[r['disc']]
        movie=r['kind']=='sfd'
        k=r['id']
        raw=d.read(r['lba']+(3 if movie else 0),2048)[30 if movie else 0:]
        assert raw[0]==128
        rate,n=struct.unpack_from('>II',raw,8)
        if k in data:assert rate==44100
        start=d.files[k.rsplit('_',1)[0]+'.AFS'][0]
        groups[n,movie][k]=(r['size'] if movie else r['lba']-start,u32(raw,36))
    strings=bytearray()
    clips=[];cues=[];signatures=[];trace=[];known=set()
    for (n,movie),group in sorted(groups.items()):
        for k,(tag,signature) in group.items():
            if k not in data:continue
            known.add(k)
            if all(data.get(key)==data[k] for key in group):
                # Some endings share the same report, duration and file size.
                # The decoder can only select the first of these identical cues.
                if movie and k!=next(iter(group)):continue
                tag=0
            else:
                assert tag and sum(g[0]==tag for g in group.values())==1
                if not movie:assert sum(g[1]==signature for g in group.values())==1
            first=len(cues)
            prev=0
            for number,(a,b,s) in enumerate(data[k],1):
                if s=='-':continue
                lines=wrap(s,font)
                pages=[lines[j:j+2] for j in range(0,len(lines),2)]
                total=sum(len(' '.join(p)) for p in pages)
                start=round(a*44100)
                assert start>=prev
                consumed=0
                for page in pages:
                    consumed+=len(' '.join(page))
                    end=min(round((a+(b-a)*consumed/total)*44100),n)
                    assert start<end
                    desc=[]
                    for line in page:
                        text=(' '+line+' ').encode('ascii')
                        w=sum(font[c][1] for c in text)
                        assert 0<w<=288
                        desc.append((len(strings),w))
                        strings+=text+b'\0'
                    if len(desc)==1:desc.append((0,0))
                    (x,w),(y,z)=desc
                    cues.append([start,end,x,y,w,z])
                    trace.append([len(cues),k,number,start,end,page])
                    start=end
                prev=start
            clips.append([n,tag+int(movie)*0x80000000,first,len(cues)-first])
            signatures.append(signature if tag and not movie else 0)
    assert known==set(data) and len(strings)<=65535
    date,=[page[0] for page in trace if page[1]=='ET1_040']
    out=f'#define HEIGHT {HEIGHT}\n#define DATE_PAGE {date}\n'
    out+=button_prompt()+button_prompt(guide=True)
    for var,typ,items in [('bits','u8',bits),('palette','u32',pal),('font','Glyph',font),
                          ('clips','Clip',clips),('cues','Cue',cues),('strings','u8',strings),
                          ('signatures','u32',signatures)]:
        out+=table(var,typ,items)
    print(len(clips),'recordings',len(cues),'pages',len(strings),'string bytes',len(bits),'glyph bytes')
    return out,trace

def source_id(header):
    h=hashlib.sha256(header.encode())
    for p in sorted((ROOT/'tools/native').glob('*')):
        if p.name in ('entry.S','renderer.c','link.ld','build.sh','vga.S'):h.update(p.read_bytes())
    return h.hexdigest()
def compile_native(write):
    header,trace=generate()
    if not write:return
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'tables.h').write_text(header,'ascii')
    subprocess.run(['wsl','-d','Ubuntu','--exec','bash','-es'],input=(ROOT/'tools/native/build.sh').read_text().encode(),cwd=ROOT,check=True)
    payload=(OUT/'sub.bin').read_bytes()
    assert u32(payload,64)==0x53554232 and len(payload)<=0x20000
    (OUT/'source.sha').write_text(source_id(header))
    (WORK/'ui/native_pages.json').write_text(json.dumps(trace,ensure_ascii=True,indent=1)+'\n','utf8')
    print('Native payload',len(payload),'bytes')

def executable(original):
    if hashlib.sha256(original).hexdigest()!=ORIGINAL:raise ValueError('Wrong executable revision')
    header,_=generate()
    if (OUT/'source.sha').read_text()!=source_id(header):raise ValueError('Rebuild native_subs.py --write first')
    raw=bytearray(original)
    vmu.patch(raw)
    payload=(OUT/'sub.bin').read_bytes()
    payload+=bytes(-len(payload)%32)
    assert len(payload)<=0x20000 and u32(payload,64)==0x53554232
    def patch(addr,old,new):
        off=addr-65536
        assert len(old)==len(new) and raw[off:off+len(old)]==old
        raw[off:off+len(old)]=new
    def word(addr,a,b):patch(addr,struct.pack('<I',a),struct.pack('<I',b))
    # VGA/NTSC Patch Beta Release 1. Only the video changes from the
    # supplied older build belong here. Keep the current scene hooks.
    # Exclude the assembler's final alignment NOP.
    video=(OUT/'vga.bin').read_bytes()[:0x1f6]
    if hashlib.sha256(video).hexdigest()!='a432ade14376a1326300a22b68b8da271167e814f01619e8b020b22903f09265':
        raise ValueError('Unexpected VGA code. Rebuild native_subs.py --write')
    patch(0xc7e78,bytes.fromhex('1994'),bytes.fromhex('00e4'))
    word(0xdcd08,0xb0064f22,0xe003000b)
    patch(0xe30a0,bytes.fromhex('e62f224f29d328de32650b4e68e428d2'),
          struct.pack('<4HI2H',0xd001,0x402b,9,9,0x8c0ff12a,0x000b,0xe003))
    word(0xe33f0,0x8c0ff3c4,0x8c0ff080)
    patch(0xff080,original[0xef080:0xef276],video)
    # Partition the SDK heap before it is initialized. Leave the BSS end unchanged.
    word(0x27e00,0x8c10898c,0x8c0fc414)
    word(0xfc414,0x00090009,BASE+0x20000-32)
    # Both SDK end-of-scene callers share this literal. Preserve the flip service.
    word(0xc8750,0x8c0e4d00,BASE)
    # The B005 and B023 keyword effects move individual kana independently.
    # Use the stock single-sprite and sharp/blur pair modes for English.
    # Sprite records are (x, y, width - 1, height - 1). Keep the same slots.
    patch(0x83bf2,bytes([4,5]),bytes([3,1]))  # Melon bun
    patch(0x83614,bytes([0,80,39,39]),bytes([0,80,159,39]))
    patch(0x83cee,bytes([5,4]),bytes([0,2]))  # Killer
    patch(0x836fc,bytes([0,160,39,39,40,160,39,39]),
                  bytes([0,160,79,39,80,160,79,39]))
    # Preserve the 4 MiB bank boundary and the second bank start. Shorten
    # allocator lengths before the SDK creates its two free lists. Branch
    # via padding at the end of the 8 MiB allocator initialization routine.
    # bra f9aec / mov.l r4,@r8 / nop
    patch(0xf9a7a,bytes.fromhex('422d4228422a'),struct.pack('<3H',0xa037,0x2842,9))
    # mov.l len0,r2 / mov.l r2,@r13 / mov.l len1,r2 / bra f9a80 / mov.l r2,@r10
    patch(0xf9aec,b'\x09\x00'*10,struct.pack('<6H2I',
          0xd202,0x2d22,0xd202,0xafc5,0x2a22,9,0x3e0000,0x3f4000))
    # All callers of the retail guide use these SH-4 literal pool entries.
    # Keep its input handling, page selection and drawing intact.
    for address in (0x111f4,0x1134c,0x144cc,0x15898,0x1a978,0x1aab0,0x1ae8c,0x1b20c,
                    0x2423c,0x316f0,0x333d8,0x334a4,0x336cc,0x33914,0x365d8,0x367c0):
        word(address,0x8c02551e,BASE+0x24)
    word(0x1002c,0x8c0bd2c0,0x8c1175c0)
    # Before C startup, copy the appended data to the reserved region via P2.
    # mov.l src,r0 / mov.l dst,r1 / mov.l end,r2 / mov.l @r0+,r3
    # mov.l r3,@r1 / add #4,r1 / cmp/hs r2,r1 / bf loop
    # mov.l original,r0 / jmp @r0 / nop
    stub=struct.pack('<12H4I',0xd005,0xd106,0xd206,0x6306,0x2132,0x7104,0x3122,0x8bfa,
                     0xd004,0x402b,9,9,0x8c117600,BASE|0x20000000,(BASE|0x20000000)+len(payload),0x8c0bd2c0)
    return bytes(raw).ljust(0x1075c0,b'\0')+stub.ljust(64,b'\0')+payload

def vga_header(d):
    # The BIOS and Flycast check the VGA capability before loading 1ST_READ.
    ip=bytearray(d.read(45000,2048))
    if ip[0x38:0x50]!=b'0619A00 T45501M   V1.001':
        raise ValueError('Unsupported Dreamcast boot header')
    ip[0x3d]=ord('1')
    return bytes(ip)

def extents(d,exe):
    # Move only the expanded boot file into verified unused sectors near the ISO directory.
    lba=46000
    padded=exe+bytes(-len(exe)%2048)
    assert lba+len(padded)//2048 < min(d.files.values())[0]
    if any(d.read(lba,len(padded))):raise ValueError('Boot destination is occupied')
    root=u32(d.read(45016,2048),158)
    sector=bytearray(d.read(root,2048))
    p=sector.index(b'1ST_READ.BIN;1')-33
    assert p==68 and d.files['1ST_READ.BIN']==(u32(sector,p+2),u32(sector,p+10))
    for i,v in [(p+2,lba),(p+10,len(exe))]:
        sector[i:i+8]=struct.pack('<I',v)+struct.pack('>I',v)
    return [('iso.root',root,bytes(sector)),('1ST_READ.BIN',lba,padded),('ip.vga',45000,vga_header(d))]
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    compile_native(p.parse_args().write)
