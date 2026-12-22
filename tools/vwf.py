"""Build-time proportional typesetting for the game's texture-based renderer."""
from tiles import *
from PIL import ImageDraw
EN=WORK/'translation/en'
FONT='C:/Windows/Fonts/arialbd.ttf'
from PIL import ImageFont, ImageFilter
import re
def lines(s,font,w=578):
    result=[]
    for part in s.split('\n'):
        buf=''
        for word in part.split():
            test=(buf+' '+word).strip()
            if font.getlength(test)>w:
                if not buf:raise ValueError(word)
                result.append(buf)
                buf=word
            else:buf=test
        if buf:result.append(buf)
    return result

def read(name):
    return json.loads((EN/(name+'.en.json')).read_text('utf8'))

class Renderer:
    def __init__(self):
        self.rows={r['id']:r for r in inventory() if r['kind']=='tile'}
        self.data={}
        self.bounds=[]
    def get(self,k):
        if k not in self.data:self.data[k]=unpack(member(self.rows[k]))
        return self.data[k]
    def label(self,key,x,y,w,h,text,size=28,align='center',color=0xfff,shadow=False,base=0):
        u=self.get(key)
        assert 0<=x<x+w<=256 and 0<=y<y+h<=256,(key,x,y,w,h)
        bg=u[y:y+h,x:x+w]
        blur=text.startswith('~')
        text=text.lstrip('~')
        mask=Image.new('L',(w,h))
        if text:
            f=ImageFont.truetype(FONT,size)
            a,b,c,d=f.getbbox(text)
            im=Image.new('L',(c-a,d-b))
            ImageDraw.Draw(im).text((-a,-b),text,255,font=f)
            width=min(im.width,w-4)
            height=min(im.height,h-4,round(im.height*max(.75,width/im.width)))
            assert width>0 and height>0
            left=(w-width)//2 if align=='center' else 3
            mask.paste(im.resize((width,height),Image.Resampling.LANCZOS),(left,(h-height)//2))
            if blur:mask=mask.filter(ImageFilter.GaussianBlur(2.5))
            self.bounds.append([key,x,y,w,h,text,width,height])
        alpha=(np.array(mask,dtype='uint16')+8)//17
        if shadow:
            glow=mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
            bg[:]=np.maximum(alpha,(np.array(glow,dtype='uint16')+8)//17)<<12
            for shift in [8,4,0]:
                bg[:]|=((alpha*((color>>shift)&15)+7)//15)<<shift
        else:
            rgb=bg&4095 if color is None else color
            bg[:]=(alpha<<12)|rgb
    def keywords(self):
        for key,rows in read('keywords').items():
            self.get(key)[:]=0xfff
            for j,row in enumerate(rows):
                for item in row.split('|'):
                    x,w,t=item.split(':',2)
                    self.label(key,int(x),j*40,int(w),40,t)
    def interface(self):
        # Fragments in the second column are sampled to the right of earlier rows.
        menus=read('interface')
        coords={1:[0,24,48,72,96,120,142],2:range(0,132,22),3:range(0,110,22),
                6:[0,24,48,72,96,120,144,166,192],7:[0,24,48,70,92,114,136],
                8:[0,22,48,70,96,118,144],9:range(0,110,22),11:[0,22,48,70,96,118,144],
                12:[0,22,44],13:range(0,110,22),14:range(0,88,22),15:range(0,144,24),
                16:[0,22,44,66,88,110,136,158,184],17:[0,22,44,72,94,144],19:[0,22,44],20:[0,24,48]}
        widths={1:[214,254,80,252,188,252,252],6:[120,120,120,192,184,184,240,112,160],
            7:[252,120,252,252,252,252,160],8:[252]*6+[174],11:[250]*6+[146],
            12:[240,240,160],13:[240,240,240,240,184],15:[254,88,254,80,254,188],
            16:[160]*6+[240,112,160],17:[240,240,166,160,24,240],19:[168,168,144],20:[236,236,168]}
        for num,labels in menus.items():
            n=int(num)
            k='ECO_%03d'%n
            u=self.get(k)
            if n in coords:
                u[:]&=4095
                for j,(t,y) in enumerate(zip(labels,coords[n])):
                    w=widths.get(n,[240]*10)[j]
                    if n==6 and j in [4,5]:continue
                    self.label(k,0,y,w,22,t,18,'left',None)
            elif n in [38,39,40]:
                u[:]=0xf0
                for j,t in enumerate(labels):
                    self.label(k,0,40*j,60 if n==39 and j==5 else 248,40,t,22,color=0xf0)
            else:
                for j,t in enumerate(labels):
                    y=j*(64 if n in [29,43] else 56)
                    x={(23,1):54,(26,1):72}.get((n,j),0)
                    w={22:[180,244,136,132],23:[256,202,160,236],24:[148,146,120,148],
                       25:[208,208,208,60],26:[208,184,72,256],27:[178,212,184,256],
                       28:[202]*3+[256],29:[148,140,120],33:[228]*3+[196],43:[256,198,140]}[n][j]
                    if x:u[y:y+56,:x]=0
                    self.label(k,x,y,w,56,t,30,color=0xb6f if n==43 else 0xfff,shadow=True)
        # Keep the option highlight colors and the slash in the original position.
        for n,y in [(6,96),(6,120),(12,192),(12,216)]:
            key='ECO_%03d'%n
            self.label(key,20,y,52,22,'Yes',18,color=None)
            self.label(key,110,y,56,22,'No',18,color=None)
            if n==6:self.label(key,74,y,20,22,'/',18,color=None)
        for j,t in enumerate(['Controller disconnected','or checking card...']):
            self.label('ECO_012',0,144+24*j,256,24,t,18,'left',None)
        self.label('ECO_030',0,0,184,56,'Loaded',28,shadow=True)
        self.label('ECO_030',0,200,176,56,'',28,shadow=True)
        for key in ['ET1_051','ET2_039']:
            self.label(key,0,168,176,24,'© TV Asahi / Four Some',18)
            self.label(key,0,192,124,24,'/ Dentsu / SEGA',18)
    def paragraph(self,img,key,box,text,size=24,fill=220):
        x,y,w,h=box
        for z in range(size,12,-1):
            f=ImageFont.truetype(FONT,z)
            wrapped=lines(text,f,w-4)
            step=round(z*1.24)
            if len(wrapped)*step<=h:break
        else:raise ValueError(key)
        for i,t in enumerate(wrapped):
            assert f.getlength(t)<=w
            ImageDraw.Draw(img).text((x,y+i*step),t,font=f,fill=fill,anchor='lt')
            self.bounds.append([key,x,y+i*step,w,step,t,round(f.getlength(t)),z])
    def split(self,canvas,prefix,start,cols=3):
        for y in range(0,len(canvas),256):
            for x in range(0,cols*256,256):
                k=prefix+'_%03d'%(start+(y//256)*cols+x//256)
                self.data[k]=canvas[y:y+256,x:x+256].copy()
    def prologue(self):
        img=Image.new('L',(768,4096))
        tops=[72,342,582,882,1182,1482,1722,1962,2262,2592,2892,3222,3582,3972,4096]
        for i,t in enumerate(read('prologue')):
            self.paragraph(img,'EOR', (148,tops[i],472,tops[i+1]-tops[i]-38),t)
        self.split((np.asarray(img,dtype='uint16')<<8)|128,'EOR',0)
        img=Image.new('L',(768,512))
        self.paragraph(img,'EBA_076',(180,205,408,124),read('notice'),24)
        self.split((np.asarray(img,dtype='uint16')<<8)|128,'EBA',76)
    def reports(self):
        reports=read('reports')
        for key in list(reports)[:4]:
            group,idx=key.split('_')
            keys=[group+'_%03d'%(int(idx)+i) for i in range(6)]
            u=np.block([[self.get(k) for k in keys[j:j+3]] for j in (0,3)])
            img=Image.new('L',(532,303))
            self.paragraph(img,key,(4,2,522,246),'\n'.join(reports[key]+[reports['closing']]),18,255)
            self.paragraph(img,key,(40,272,482,28),reports['signature'],18,255)
            a=(np.asarray(img,'uint16')+8)//17
            u[48:351,46:578]=0xf000|((a*7//15)<<8)|((a*11//15)<<4)|(a//15)
            self.split(u,group,int(idx))
            self.exit_button(keys[3],44,164)
        self.exit_button('EBA_009',33,66)
    def website(self):
        for key,articles in read('web').items():
            group,index=key.split('_')
            pages={'E02A_200':3,'E02A_206':4,'E02A_214':6,
                   'E06_414':3,'E06_420':4,'E06_428':6}[key]
            height=pages*256
            img=Image.new('L',(512,height))
            self.paragraph(img,key,(4,6,501,height-26),'\n'.join(articles),22,255)
            self.split((((np.asarray(img,dtype='uint16')+8)//17)<<12)|0xccc,group,int(index),2)
        for key in ['E02A_195','E06_409','E12_318']:
            u=self.get(key)
            for j,words in enumerate([["J's Room"],['Criminology','Terms'],['Psychopaths','on Screen']]):
                y=72*j
                # Redraw only the three clickable strips, including the glow.
                img=Image.new('RGB',(160,64))
                draw=ImageDraw.Draw(img)
                for z in range(32):
                    c=[(82+z*4,42+z*5,0),(0,42+z*3,24+z*2),(90+z*5,32+z*3,0)][j]
                    draw.rectangle((0,z,159,63-z),fill=c)
                for i,t in enumerate(words):
                    draw.text((80,30 if j==0 else 17+26*i),t,font=ImageFont.truetype(FONT,30 if j==0 else 22),anchor='mm',stroke_width=2,stroke_fill='black',fill='white')
                    self.bounds.append([key,0,y,160,64,t,160,64])
                r,g,b=np.array(img,'uint16').transpose(2,0,1)>>4
                u[y:y+64,:160]=0xf000|(r<<8)|(g<<4)|b
            group,index=key.split('_')
            start=int(index)+1
            # The banner occupies the first 64 rows of a 480px-wide window.
            page=np.hstack([self.get(f'{group}_{i:03}') for i in (start,start+1)])
            mask=Image.new('L',(512,192))
            font=ImageFont.truetype(FONT,20)
            for i,t in enumerate(read('homepage')):
                y=20+25*i
                box=ImageDraw.Draw(mask).textbbox((240,y),t,font=font,anchor='mm')
                l,top,r,b=box
                assert 0<=l<r<=480 and 0<=top<b<=mask.height
                ImageDraw.Draw(mask).text((240,y),t,255,font=font,anchor='mm')
                self.bounds.append([f'{group}_{start:03}',l,64+top,r-l,b-top,t,r-l,b-top])
            page[64:]=(((np.asarray(mask,'uint16')+8)//17)<<12)|0xfff
            self.split(page,group,start,2)
            self.exit_button(f'{group}_{start-6:03}',44,164,0xf488)
            self.exit_button(f'{group}_{start-3:03}',34,1,0xf155)
    def exit_button(self,k,x,y,bg=0xf199):
        u=self.get(k)
        mask=Image.new('L',(54,23))
        ImageDraw.Draw(mask).text((27,11),'Exit',255,font=ImageFont.truetype(FONT,20),anchor='mm')
        u[y:y+23,x:x+54]=np.where(np.asarray(mask)>100,0xfd00,bg)
    def newsprint(self,img,key,box,text,size,columns=1,dark=False):
        # A zoomed view shows roughly 230 texels across. The game also
        # stretches the paper horizontally, so keep the vertical resolution.
        x,y,w,h=box
        gutter=16
        width=min(188,(w-8-gutter*(columns-1))//columns)
        short=len(text)<20
        ratio=.9 if short else .8
        for z in range(min(size,24),min(15,size)-1,-1):
            f=ImageFont.truetype(FONT,z)
            wrap=lines(text,f,int((width-2)/ratio))
            step=round(z*1.18)
            rows=(len(wrap)+columns-1)//columns
            if rows*step<=h-8:break
        else:raise ValueError((key,text[:18],rows*step,h))
        start=x+(w-columns*width-(columns-1)*gutter)//2
        top=y+4 if h>170 else y+(h-rows*step)//2
        pen=ImageDraw.Draw(img)
        for i in range(1,columns):
            cx=start+i*(width+gutter)-gutter//2
            pen.line((cx,top,cx,top+rows*step-1),fill=126)
        for i,t in enumerate(wrap):
            col,row=divmod(i,rows)
            left=start+col*(width+gutter)
            ty=top+row*step
            l,a,r,b=f.getbbox(t,anchor='ls')
            mask=Image.new('L',(r-l,step))
            baseline=round(.9*z)
            assert 0<=baseline+a and baseline+b<=step,(key,t,z,a,b)
            ImageDraw.Draw(mask).text((-l,baseline),t,255,font=f,anchor='ls')
            ink=round(mask.width*ratio)
            assert ink<=width
            if short or size>20:left+=(width-ink)//2
            img.paste(225 if dark else 27,(left,ty,left+ink,ty+step),
                      mask.resize((ink,step),Image.Resampling.LANCZOS))
            self.bounds.append([key,left,ty,ink,step,t,ink,z])
    def newspapers(self):
        for page,blocks in enumerate(read('papers')):
            base=23+page*20
            originals=[self.get(f'E02A_{base+i:03}') for i in range(20)]
            u=np.block([originals[i:i+4] for i in range(0,20,4)])
            src=Image.fromarray((u>>8).astype('uint8'))
            img=Image.new('L',src.size,171)
            draw=ImageDraw.Draw(img)
            sheets=[[(126,141,851,1114)],[(27,130,1012,1060)],
                    [(245,90,738,554),(135,691,738,1125)],
                    [(247,142,751,995)],[(238,261,477,511),(166,512,389,753),(587,256,755,749),(400,889,875,1141)],
                    [(32,304,268,1000),(580,403,822,899)]]
            photos=[[(151,156,510,287),(151,321,510,458),(151,494,510,629)],
                    [(47,303,539,652)],[(471,107,608,251)],[(603,841,730,949)],[],[]]
            for rect in sheets[page]:
                draw.rectangle(rect,fill=218,outline=75,width=2)
            for rect in photos[page]:
                img.paste(src.crop(rect),rect)
            for j,(x,y,w,h,size,s,*columns) in enumerate(blocks):
                dark=(page==1 and j==1)
                date='198' in s[-4:] or s.endswith('1996')
                shade=26 if dark else 171 if date else 218
                img.paste(shade,(x,y,x+w,y+h))
                self.newsprint(img,f'paper{page+1}',(x,y,w,h),s,size,*columns,dark=dark)
            new=(np.asarray(img,'uint16')<<8)|128
            for group,idx in [('E02A',23),('E06',19),('E12',19)]:
                self.split(new,group,idx+page*20,4)
    def render(self):
        self.keywords()
        self.interface()
        self.prologue()
        self.reports()
        self.website()
        self.newspapers()
        return {k:pack(u) for k,u in self.data.items()}

if __name__=='__main__':
    r=Renderer()
    d=r.render()
    print(len(d),'tiles',len(r.bounds),'regions',r.bounds[:4])
    print('smallest',ascii(sorted(r.bounds,key=lambda x:x[-1])[:5]))
    if '--write' in __import__('sys').argv:
        (WORK/'ui/regions.json').write_text(json.dumps(dict(fields=['id','x','y','width','height','text','inkWidth','inkHeight'],rows=r.bounds),indent=1))
