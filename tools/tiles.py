"""Dreamcast 256x256 Morton-order texture inspector."""
from inventory import *
from PIL import Image, ImageDraw

y,x=np.indices((256,256))
ORDER=sum((((x>>j)&1)*2+((y>>j)&1))<<(2*j) for j in range(8))

def unpack(raw):
    return np.frombuffer(raw,'<u2')[ORDER]
def pack(u):
    t=np.empty(65536,'<u2')
    t[ORDER]=u
    return t.tobytes()
def decode(u,mode):
    if mode=='y': return Image.fromarray((u>>8).astype('u1')).convert('RGB')
    shifts={'4444':[(8,15),(4,15),(0,15),(12,15)],'1555':[(10,31),(5,31),(0,31),(15,1)],'565':[(11,31),(5,63),(0,31)]}
    return Image.fromarray(np.stack([(u>>s&m)*255//m for s,m in shifts[mode]],2).astype('u1'))

def sheet(rows,mode,w,cols):
    img=Image.new('RGB',(cols*w,((len(rows)+cols-1)//cols)*(w+16)),'#303030')
    draw=ImageDraw.Draw(img)
    discs={}
    for i,r in enumerate(rows):
        n=r['disc']
        if n not in discs:discs[n]=Disc(n)
        u=unpack(discs[n].read(r['lba'],r['size']))
        im=decode(u,mode).convert('RGB').resize((w,w))
        pos=(i%cols*w,i//cols*(w+16))
        img.paste(im,pos)
        draw.text((pos[0],pos[1]+w),r['id'])
    return img

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('groups',nargs='+')
    p.add_argument('--mode',default='4444')
    p.add_argument('--size',type=int,default=128)
    p.add_argument('--cols',type=int,default=8)
    p.add_argument('--output')
    a=p.parse_args()
    rows=list({r['id']:r for r in inventory() if r['kind']=='tile' and r['id'].split('_')[0] in a.groups}.values())
    print(len(rows),rows[0])
    if a.output:sheet(rows,a.mode,a.size,a.cols).save(a.output)
