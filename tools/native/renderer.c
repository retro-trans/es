/* Submit overlays immediately before the game closes the PowerVR scene. */
typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
typedef struct { u32 start, end; u16 a, b, wa, wb; } Cue;
typedef struct { u32 samples, match; u16 first, count; } Clip;
typedef struct { u16 pos, width; } Glyph;
#include "tables.h"
#ifndef RAM
#define RAM(a) ((volatile u32 *)(a))
#endif
#define REG(a) (*RAM(a))
#define LEN(a) (sizeof(a)/sizeof((a)[0]))
typedef struct { u32 total, pos, clip, age; } Channel;
typedef struct {
    u32 magic, calls, frames, painted, lastptr, channel, sample, cue;
    Channel streams[5];
    u32 prompts, slot, loaded, uploads, icons, rejected;
} State;
static State s __attribute__((section(".state"))) = {.magic=0x53554232};
static int valid(u32 p) {
    return !(p&3) && p>=0x8c000000 && p<=0x8cffff00;
}
static u32 lookup(u32 n,u32 ch,volatile u32 *h) {
    u32 lo=0,hi=LEN(clips);
    while(lo<hi) {
        u32 mid=(lo+hi)>>1;
        if(clips[mid].samples<n) lo=mid+1;
        else hi=mid;
    }
    u32 first=lo;
    for(;lo<LEN(clips) && clips[lo].samples==n;lo++) {
        u32 tag=clips[lo].match;
        if((tag>>31)!=(ch<2)) continue;
        tag&=0x7fffffff;
        if(!tag) return lo+1;
        if(ch<2) {
            /* The two ambiguous movie lengths have distinct file sizes. */
            if(REG(0x8cf64fec)==tag || REG(0x8cf65054)==tag) return lo+1;
        } else {
            u32 stream=h[0x94/4];
            if(valid(stream) && REG(stream+0x68)==tag) return lo+1;
        }
    }
    /* A stale ADX header may still be in the ring. Prefer the current file
       offset across the entire group, and only accept a unique fallback. */
    if(ch>=2 && lo>first) {
        u32 base=h[8], len=h[9], found=0;
        if(valid(base) && len>=40 && len<=0x50000 && base+len<=0x8d000000)
            for(u32 j=0;j+40<=len;j+=2048)
                if(REG(base+j)==0x20000080)
                    for(u32 k=first;k<lo;k++)
                        if(!(clips[k].match>>31) && REG(base+j+36)==signatures[k]) {
                            if(found && found!=k+1) return 0;
                            found=k+1;
                        }
        return found;
    }
    return 0;
}
static u32 current(u32 channel) {
    u32 ha=0x8c10da74+channel*0xa4;
    volatile u32 *h=RAM(ha);
    u32 dec=h[1];
    Channel *c=s.streams+channel;
    if(dec!=0x8cf647b8+channel*0x9c || REG(dec+0x4c)!=ha || ((h[0]>>8)&255)!=3) {
        c->total=0;
        return 0;
    }
    u32 n=REG(dec+0x3c), pos=REG(dec+0x2c);
    if(!pos || pos>n || n==~0U) {c->total=0;return 0;}
    if(n!=c->total || pos<c->pos) {
        c->clip=lookup(n,channel,h);
        c->total=n;
        c->age=0;
    } else if(pos==c->pos) {
        if(c->age>=12) return 0;
        c->age++;
    } else c->age=0;
    c->pos=pos;
    if(!c->clip) {
        if(pos>16384) return 0;
        c->clip=lookup(n,channel,h);
        if(!c->clip) return 0;
    }
    const Clip *m=clips+c->clip-1;
    u32 l=m->first,r=l+m->count;
    pos=pos>8192 ? pos-8192 : 0;
    while(l<r) {
        u32 mid=(l+r)>>1;
        if(cues[mid].end<=pos) l=mid+1;
        else r=mid;
    }
    if(l<m->first+m->count && cues[l].start<=pos) {
        s.channel=channel;
        s.sample=pos;
        return l+1;
    }
    return 0;
}
/* The 64-bit VRAM aperture is linear for textures. All writes are aligned
   pairs. Two slots hold a 512x64 texture and a 64x64 overflow for wide
   lines. Both prompts share one persistent 256x64 texture. */
#define MAIN(slot) (0x3e0000u + (slot)*0x10000u)
#define TAIL(slot) (0x7f4000u + (slot)*0x2000u)
#define ICONS 0x7f8000u
#define TEX(offset) RAM(0xa4000000u+(offset))
#define TR_PTR 0x8cf88508u

static void line(u32 off,u32 width,u32 y0) {
    const u8 *src=strings+off;
    const Glyph *prev=font;
    u32 x=(320-width)>>1;
    u32 origin=x;
    while(*src) {
        const Glyph *g=font+*src++;
        const Glyph *next=font+*src;
        const u8 *left=bits+prev->pos;
        const u8 *right=bits+next->pos;
        const u8 *p=bits+g->pos;
        u32 w=g->width;
        for(u32 y=0;y<HEIGHT;y++) {
            u32 col=x-origin;
            for(u32 i=0;i<w;i++,col++) {
                u32 mask=p[i+1];
                if(!i) mask|=left[prev->width+1];
                if(i+1==w) mask|=right[0];
                u32 at=col<256 ? MAIN(s.slot)+((y0+y)*256+col)*4
                               : TAIL(s.slot)+((y0+y)*32+col-256)*4;
                *TEX(at)=palette[mask];
            }
            p+=w+2;
            left+=prev->width+2;
            right+=next->width+2;
        }
        prev=g;
        x+=w;
    }
}

static void upload_icon(const u16 *pixels,u32 x,u32 w,u32 h) {
    for(u32 y=0;y<h;y++) {
        volatile u32 *dst=TEX(ICONS+512*y+2*x);
        for(u32 i=0;i<w;i+=2,pixels+=2)
            *dst++=pixels[0]|((u32)pixels[1]<<16);
    }
}

/* Exact IEEE-754 bits for small unsigned coordinates and power-of-two
   fractions. No dependence on the game's FPU register bank or FPSCR. */
static u32 coord(u32 value,u32 shift) {
    if(!value) return 0;
    u32 exponent=127+10-shift;
    while(value<1024) { value<<=1; exponent--; }
    return (exponent<<23)|((value&1023)<<13);
}

#ifndef HOST_TEST
/* The game streams translucent packets through both SH-4 store queues
   directly into the TA. Mirror that path, including the moving pointer
   used by the SDK to decide whether the list contains any primitives. */
static void packet(u32 *cursor,u32 a,u32 b,u32 c,u32 d,u32 e,u32 f,u32 g) {
    volatile u32 *q=RAM(0xe0000000u|(*cursor&0x03ffffffu));
    q[0]=a; q[1]=b; q[2]=c; q[3]=d;
    q[4]=e; q[5]=f; q[6]=g; q[7]=0;
    __asm__ volatile("pref @%0" : : "r"(q) : "memory");
    *cursor+=32;
}
#endif

/* Translucent textured strip, packed color, depth always, no Z writes,
   source alpha, no fog, clamped nearest sampling, ARGB4444 linear layout. */
static void quad(u32 *cursor,u32 base,u32 logw,u32 x,u32 y,u32 u,u32 v,u32 w,u32 h) {
    u32 l=coord(x,0),r=coord(x+w,0),t=coord(y,0),b=coord(y+h,0);
    u32 u0=coord(u,logw),u1=coord(u+w,logw),v0=coord(v,6),v1=coord(v+h,6);
    const u32 z=0x47800000;
    packet(cursor,0x8284000a,0xe4800000,0x94918403|((logw-3)<<3),
           0x14000000|(base>>3),0,0,0);
    packet(cursor,0xe0000000,l,t,z,u0,v0,~0u);
    packet(cursor,0xe0000000,l,b,z,u0,v1,~0u);
    packet(cursor,0xe0000000,r,t,z,u1,v0,~0u);
    packet(cursor,0xf0000000,r,b,z,u1,v1,~0u);
}
static void caption(u32 *cursor,u32 width,u32 y,u32 v) {
    u32 x=((320-width)>>1)*2,w=width*2;
    quad(cursor,MAIN(s.slot),9,x,y,0,v,w>512?512:w,HEIGHT);
    if(w>512) quad(cursor,TAIL(s.slot),6,x+512,y,0,v,w-512,HEIGHT);
}

/* The Dive Tuning update at 8c01a660 dispatches case 8 to 8c01a9bc.
   This is the only case polling the scene transition (8c01cd86).
   The scene's condition 5 reads the new A press at 8c0387bc. */
static int dive_ready(void) {
    volatile u32 *game=RAM(0x8c737940);
    if((game[0]!=9 && game[0]!=10) || game[5] || !game[6]) return 0;
    u32 scene=REG(0x8c70d364);
    if(!valid(scene) || REG(scene+16)!=8) return 0;
    u32 record=REG(scene);
    if(!valid(record)) return 0;
    u32 update=REG(record+40);
    return update==0x8c01e8b4 || update==0x8c01e98e || update==0x8c022754;
}
extern volatile u32 guide_seen;
void render(void) {
    s.calls++;
    u32 polled=guide_seen;
    guide_seen=0;
    s.cue=0;
    s.prompts=0;
    u32 cursor=REG(TR_PTR);
    if(REG(0x8c10f274)!=0x3e0000 || REG(0x8c10f278)!=0x400000 ||
       REG(0x8c10f27c)!=0x3f4000 || REG(0x8cf5bedc)!=0x8cf88500 ||
       cursor<0x10000000 || cursor>0x107ffc00 || (cursor&31)) {
        s.rejected++;
        return;
    }
    s.frames++;
    if(polled && !REG(0x8c73794c) && !REG(0x8c70f9ac)) s.prompts|=1;
    if(dive_ready()) s.prompts|=2;
    for(u32 i=0;i<5;i++) {
        s.cue=current(i);
        if(s.cue) break;
    }
    if(!s.cue && !s.prompts) return;
    if(s.prompts && !s.icons) {
        upload_icon(guide_icon,0,GUIDE_ICON_W,GUIDE_ICON_H);
        upload_icon(prompt,32,PROMPT_W,PROMPT_H);
        s.icons=1;
    }
    const Cue *cue=s.cue ? cues+s.cue-1 : (const Cue *)0;
    if(cue && s.loaded!=s.cue) {
        s.slot^=1;
        line(cue->a,cue->wa,0);
        if(cue->wb) line(cue->b,cue->wb,HEIGHT);
        s.loaded=s.cue;
        s.uploads++;
    }
    REG(0xff000038)=16;
    REG(0xff00003c)=16;
    if(s.prompts&1) quad(&cursor,ICONS,8,580,32,0,0,GUIDE_ICON_W,GUIDE_ICON_H);
    if(s.prompts&2) quad(&cursor,ICONS,8,(640-PROMPT_W)/2,340,32,0,PROMPT_W,PROMPT_H);
    if(cue) {
        u32 y=s.cue==DATE_PAGE ? 362 : 448-(cue->wb?2:1)*HEIGHT;
        caption(&cursor,cue->wa,y,0);
        if(cue->wb) caption(&cursor,cue->wb,y+HEIGHT,HEIGHT);
        s.painted++;
    }
    s.lastptr=cursor;
    REG(TR_PTR)=cursor;
}
