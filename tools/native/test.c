/* Host-only playback tests. Decode the actual TA packets and sample VRAM. */
#include <stdio.h>
#include <assert.h>
#include <string.h>
static unsigned memory[0x1000000/4], video[0x800000/4], screen[640*480/2], qacr[2];
static unsigned *map(unsigned a) {
    assert(!(a&3));
    if(a>=0x8c000000 && a<0x8d000000) return &memory[(a&0xffffff)/4];
    if(a==0xff000038 || a==0xff00003c) return &qacr[(a>>2)&1];
    assert((a>=0xa43e0000 && a<0xa4400000) || (a>=0xa47f4000 && a<0xa4800000));
    return &video[(a&0x7fffff)/4];
}
#define RAM(a) map(a)
#define HOST_TEST
static void packet(unsigned *,unsigned,unsigned,unsigned,unsigned,unsigned,unsigned,unsigned);
#include "renderer.c"
volatile u32 guide_seen;
static unsigned packets[30][8], count;
static void packet(u32 *ptr,u32 a,u32 b,u32 c,u32 d,u32 e,u32 f,u32 g) {
    assert(qacr[0]==16 && qacr[1]==16 && count<30);
    u32 words[]={a,b,c,d,e,f,g,0};
    memcpy(packets[count++],words,sizeof words);
    *ptr+=32;
}
static float number(u32 bits) {
    float value;
    memcpy(&value,&bits,4);
    return value;
}
static void rasterize(u32 (*p)[8]) {
    assert(p[0][0]==0x8284000a && p[0][1]==0xe4800000);
    assert((p[0][2]&~63u)==0x94918400 && (p[0][3]>>20)==0x140);
    unsigned width=8<<((p[0][2]>>3)&7),height=8<<(p[0][2]&7);
    unsigned addr=(p[0][3]&0xfffff)*8;
    unsigned x=number(p[1][1]),y=number(p[1][2]);
    unsigned u=number(p[1][4])*width,v=number(p[1][5])*height;
    unsigned w=number(p[4][1])-x,h=number(p[4][2])-y;
    assert(w && h && x+w<=640 && y+h<=480 && u+w<=width && v+h<=height);
    for(unsigned i=1;i<=4;i++) {
        assert(p[i][0]==(i==4?0xf0000000:0xe0000000));
        assert(number(p[i][3])==65536 && p[i][6]==~0u);
        assert(number(p[i][1])==x+(i>2?w:0) && number(p[i][2])==y+(i%2?0:h));
        assert(number(p[i][4])*width==u+(i>2?w:0));
        assert(number(p[i][5])*height==v+(i%2?0:h));
    }
    for(unsigned j=0;j<h;j++) for(unsigned i=0;i<w;i++) {
        unsigned pos=(j+v)*width+i+u,dest=(y+j)*640+x+i;
        u16 color=*TEX(addr+(pos/2)*4)>>(16*(pos&1));
        if(!color) continue;
        assert((color>>12)==15);
        u32 *out=screen+dest/2;
        unsigned shift=16*(dest&1);
        *out=(*out&~(65535u<<shift))|((u32)color<<shift);
    }
}
static void step(void) {
    REG(0x8c10f274)=0x3e0000;
    REG(0x8c10f278)=0x400000;
    REG(0x8c10f27c)=0x3f4000;
    REG(0x8cf5bedc)=0x8cf88500;
    REG(TR_PTR)=0x10000120;
    count=0;
    render();
    assert(REG(TR_PTR)==0x10000120+32*count && count%5==0);
    for(unsigned i=0;i<count;i+=5) rasterize(packets+i);
}
/* Independent per-pixel reference. Paint complete padded glyphs into a
   scratch mask, keeping the brightest pixel where outlines meet. */
static u8 expected[86][640];
static void reference(unsigned start, unsigned width, unsigned y) {
    unsigned origin=((320-width)>>1)*2;
    for(const u8 *p=strings+start;*p;p++) {
        const Glyph *g=font+*p;
        for(unsigned row=0;row<HEIGHT;row++) {
            for(unsigned i=0;i<2*g->width+4;i++) {
                u8 pairmask=bits[g->pos+row*(g->width+2)+i/2];
                u8 ink=(pairmask>>(4*(i&1)))&15;
                u8 *out=&expected[y-362+row][origin+i-2];
                if(ink>*out) *out=ink;
            }
        }
        origin+=2*g->width;
    }
}
static void verify_outline(const u32 *fb,unsigned page,const Cue *q) {
    memset(expected,0,sizeof(expected));
    reference(q->a,q->wa,page==DATE_PAGE?362:448-(q->wb?2:1)*HEIGHT);
    if(q->wb) reference(q->b,q->wb,448-HEIGHT);
    unsigned black=0,white=0,clear=0;
    for(unsigned y=0;y<480;y++) for(unsigned x=0;x<320;x++) {
        u32 color=fb[320*y+x];
        if(y<362 || y>=448) {
            assert(color==0x37373737);
            continue;
        }
        for(unsigned j=0;j<2;j++) {
            u8 mask=expected[y-362][2*x+j];
            u16 pixel=(u16)(color>>(16*j));
            if(!mask) {assert(pixel==0x3737);clear++;}
            else {
                assert(x>=15 && x<305);
                assert(pixel==(u16)palette[mask]);
                if(pixel==0xf000) black++;
                if(pixel==0xffff) white++;
            }
        }
    }
    assert(white && black && clear>640*34);
}
static void test_guide(void) {
    /* Simulate each new game frame, including opening both pages, closing
       and leaving a scene. The game normally redraws the backbuffer. */
    const struct { unsigned poll,page,paused,visible; } cases[]={
        {0,0,0,0},{1,0,0,1},{1,0,0,1},{1,1,0,0},{1,2,0,0},
        {1,0,0,1},{1,0,1,0},{0,0,0,0},{1,0,0,1},{0,0,0,0}
    };
    for(unsigned i=0;i<LEN(cases);i++) {
        guide_seen=cases[i].poll;
        REG(0x8c70f9ac)=cases[i].page;
        REG(0x8c73794c)=cases[i].paused;
        u32 *fb=screen;
        memset(fb,0x37,640*480*2);
        step();
        assert(!guide_seen);
        unsigned pixels=0;
        for(unsigned y=0;y<480;y++) for(unsigned x=0;x<640;x++) {
            u16 actual=fb[y*320+x/2]>>(16*(x&1));
            u16 expected=0x3737;
            if(cases[i].visible && x>=580 && x<608 && y>=32 && y<60) {
                u16 p=guide_icon[(y-32)*28+x-580];
                if(p) expected=p;
            }
            assert(actual==expected);
            pixels+=actual!=0x3737;
        }
        assert(cases[i].visible ? pixels>500 : pixels==0);
        assert(count==(cases[i].visible?5:0));
    }
    puts("Passed X prompt visibility, both guide pages, pause, close and scene exit");
}
static void test_prompt(void) {
    const u32 updates[]={0x8c01e8b4,0x8c01e98e,0x8c022754,0x8c01e8e2};
    const u32 scene=0x8c70d700, record=0x8c07bd88;
    REG(0x8c737940)=9;
    REG(0x8c737958)=1;
    REG(0x8c70d364)=scene;
    REG(scene)=record;
    for(unsigned i=0;i<LEN(updates);i++) {
        REG(record+40)=updates[i];
        for(unsigned stage=0;stage<=10;stage++) {
            REG(scene+16)=stage;
            u32 *fb=screen;
            memset(fb,0x37,640*480*2);
            step();
            unsigned changed=0;
            for(unsigned y=0;y<480;y++) for(unsigned x=0;x<640;x++) {
                u16 actual=fb[y*320+x/2]>>(16*(x&1));
                u16 color=0x3737;
                if(stage==8 && i<3 && y>=340 && y<388 && x>=250 && x<390) {
                    u16 p=prompt[(y-340)*140+x-250];
                    if(p) color=p;
                }
                assert(actual==color);
                changed+=actual!=0x3737;
            }
            assert((changed>1000)==(stage==8 && i<3));
        }
    }
    REG(record+40)=updates[0];
    REG(scene+16)=8;
    assert(dive_ready());
    REG(0x8c737954)=1;
    assert(!dive_ready());
    REG(0x8c737954)=0;
    REG(0x8c737958)=0;
    assert(!dive_ready());
    REG(0x8c737958)=1;
    REG(0x8c70d364)=0;
    assert(!dive_ready());
    REG(0x8c70d364)=scene;
    REG(scene)=0x8cffffff;
    assert(!dive_ready());
    memset(memory,0,sizeof(memory));
    puts("Passed Dive Tuning prompt checks for 11 stages, 3 handlers and unrelated scenes");
}
static void test_guards(void) {
    step();
    const u32 bad[]={0,0xac72e560,0x10000004,0x107fffe0};
    for(unsigned i=0;i<LEN(bad);i++) {
        REG(TR_PTR)=bad[i];
        guide_seen=1;
        render();
        assert(!count && !guide_seen && REG(TR_PTR)==bad[i]);
    }
    REG(TR_PTR)=0x10000000;
    REG(0x8c10f274)=0x400000; /* Original, unreserved VRAM layout. */
    guide_seen=1;
    render();
    assert(!count && s.rejected==LEN(bad)+1);
    puts("Passed TA cursor and VRAM reservation checks");
}
static void test_combined(void) {
    /* Exercise the maximum scene budget, including both extension quads. */
    const u32 scene=0x8c70d700, record=0x8c07bd88;
    REG(0x8c737940)=9;
    REG(0x8c737958)=1;
    REG(0x8c70d364)=scene;
    REG(scene)=record;
    REG(scene+16)=8;
    REG(record+40)=0x8c01e8b4;
    guide_seen=1;
    for(u32 i=0;i<LEN(clips);i++) {
        const Clip *m=clips+i;
        if(m->match>>31) continue;
        for(u32 j=m->first;j<m->first+m->count;j++) {
            const Cue *q=cues+j;
            if(q->wa<=256 || q->wb<=256) continue;
            u32 ha=0x8c10da74+4*0xa4,d=0x8cf647b8+4*0x9c;
            REG(ha)=0x301;
            REG(ha+4)=d;
            REG(d+0x4c)=ha;
            REG(d+0x3c)=m->samples;
            REG(ha+0x94)=0x8cf68d1c;
            REG(0x8cf68d1c+0x68)=m->match;
            REG(d+0x2c)=q->start+8192;
            memset(screen,0x37,sizeof screen);
            step();
            assert(s.prompts==3 && s.cue==j+1 && count==30);
            assert(s.lastptr==0x10000120+960);
            assert((packets[0][3]&0xfffff)*8==ICONS);
            assert((packets[5][3]&0xfffff)*8==ICONS);
            assert((packets[15][3]&0xfffff)*8==TAIL(s.slot));
            assert((packets[25][3]&0xfffff)*8==TAIL(s.slot));
            /* Remove prompt rows for comparison with the subtitle reference. */
            memset(screen,0x37,396*640*2);
            verify_outline(screen,j+1,q);
            memset(memory,0,sizeof memory);
            step();
            assert(!count && !s.cue && !s.prompts);
            puts("Passed combined voice, both prompts and two wide lines");
            return;
        }
    }
    assert(0 && "Missing wide voice test case");
}
int main(void) {
    test_guide();
    test_prompt();
    test_guards();
    test_combined();
    unsigned checked=0, matched=0;
    for(unsigned i=0;i<LEN(clips);i++) {
        const Clip *m=&clips[i];
        unsigned movie=m->match>>31;
        for(unsigned ch=movie?0:2;ch<(movie?2:5);ch++) {
            unsigned ha=0x8c10da74+ch*0xa4, d=0x8cf647b8+ch*0x9c;
            REG(ha)=0x301;
            REG(ha+4)=d;
            REG(d+0x4c)=ha;
            REG(d+0x3c)=m->samples;
            REG(ha+0x94)=0x8cf68d1c;
            REG(0x8cf68d1c+0x68)=m->match;
            REG(0x8cf64fec)=m->match&0x7fffffff;
            for(unsigned j=m->first;j<m->first+m->count;j++) {
                const Cue *q=cues+j;
                unsigned *fb=screen;
                memset(fb,0x37,640*480*2);
                REG(d+0x2c)=q->start+8192<=m->samples?q->start+8192:m->samples;
                u32 old=s.loaded,slot=s.slot,uploads=s.uploads;
                step();
                assert(s.slot==(slot^(s.cue!=old)));
                assert(s.uploads==uploads+(s.cue!=old));
                if(s.channel!=ch || s.cue!=j+1 || s.streams[ch].clip!=i+1) {
                    /* Identical dialogue reused in other archives shares a sample ID. */
                    if(m->match || s.channel!=ch || !s.cue || !s.streams[ch].clip)
                        fprintf(stderr,"clip %u tag %08x ch %u cue %u at %u...%u of %u got ch %u cue %u clip %u\n",i+1,m->match,ch,j+1,q->start,q->end,m->samples,s.channel,s.cue,s.streams[ch].clip);
                    assert(!m->match && s.channel==ch && s.cue && s.streams[ch].clip);
                    const Cue *same=cues+s.cue-1;
                    assert(q->start==same->start && q->end==same->end && q->wb==same->wb);
                    assert(!strcmp((char*)strings+q->a,(char*)strings+same->a));
                    if(q->wb) assert(!strcmp((char*)strings+q->b,(char*)strings+same->b));
                }
                verify_outline(fb,j+1,q);
                assert(count>=5 && count<=20 && s.loaded==s.cue);
                /* A stationary subtitle must still be submitted for every
                   new scene, even with the same decoder sample position. */
                uploads=s.uploads;
                unsigned before=count;
                memset(fb,0x37,640*480*2);
                step();
                assert(s.uploads==uploads && count==before);
                verify_outline(fb,j+1,q);
                checked++;
            }
            REG(ha)=0;
            step();
            assert(!s.cue && !count);
            if(signatures[i]) {
                REG(ha)=0x301;
                REG(ha+0x94)=0;
                REG(ha+32)=0x8c600000;
                REG(ha+36)=0x25000;
                REG(0x8c600800)=0x20000080;
                REG(0x8c600824)=signatures[i];
                REG(d+0x2c)=cues[m->first].start+8192;
                step();
                assert(s.cue==m->first+1);
                REG(ha)=0;
                step();
            }
            matched++;
        }
    }
    printf("Passed %u page renders and %u clip/channel matches across %u assets, %u pages\n",
        checked,matched,(unsigned)LEN(clips),(unsigned)LEN(cues));
    return 0;
}
