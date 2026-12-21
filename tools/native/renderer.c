/* Runs at the return of the game's display-buffer swap. No allocation or IO. */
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
    u32 magic, calls, frames, painted, lastfb, channel, sample, cue;
    Channel streams[5];
} State;
static State s __attribute__((section(".state"))) = {.magic=0x53554232, .lastfb=~0U};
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
/* Use an aligned halfword write at a silhouette edge, leaving its neighbor
   untouched. The 32-bit aperture is little endian on Dreamcast. */
typedef u16 Pixel __attribute__((__may_alias__));
static inline void pair(volatile u32 *dst,u32 mask) {
    if(!mask) return;
    u32 color=palette[mask];
    if(!(mask&15)) ((volatile Pixel *)dst)[1]=(u16)(color>>16);
    else if(!(mask&240)) ((volatile Pixel *)dst)[0]=(u16)color;
    else *dst=color;
}
static void line(volatile u32 *fb,u32 off,u32 width) {
    const u8 *src=strings+off;
    const Glyph *prev=font;
    fb+=(320-width)>>1;
    while(*src) {
        const Glyph *g=font+*src++;
        const Glyph *next=font+*src;
        const u8 *left=bits+prev->pos;
        const u8 *right=bits+next->pos;
        const u8 *p=bits+g->pos;
        u32 w=g->width;
        volatile u32 *dst=fb;
        for(u32 y=0;y<HEIGHT;y++) {
            /* Outer pairs hold only black contours. Merge them with the
               adjacent cell before writing, so strokes never erase ink. */
            pair(dst,p[1] | left[prev->width+1]);
            for(u32 x=1;x+1<w;x++) pair(dst+x,p[x+1]);
            pair(dst+w-1,p[w] | *right);
            p+=w+2;
            left+=prev->width+2;
            right+=next->width+2;
            dst+=320;
        }
        prev=g;
        fb+=w;
    }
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
static void draw_icon(volatile u32 *fb,u32 offset,const u16 *src,u32 w,u32 h) {
    volatile Pixel *dst=(volatile Pixel *)fb+offset;
    for(u32 y=0;y<h;y++) {
        for(u32 x=0;x<w;x++) {
            u16 pixel=*src++;
            if(pixel!=1) dst[x]=pixel;
        }
        dst+=640;
    }
}
void render(void) {
    s.calls++;
    u32 base=REG(0xa05f8050);
    if(base==s.lastfb || (base!=0x200000 && base!=0x600000)) return;
    s.lastfb=base;
    u32 polled=guide_seen;
    guide_seen=0;
    if((REG(0xa05f8044)&13)!=5 || (REG(0xa05f805c)&0xfffff)!=0x3b93f) return;
    s.frames++;
    s.cue=0;
    volatile u32 *fb=RAM(0xa5000000+base);
    /* 8c73794c blocks X when paused. Open pages already have an X. */
    if(polled && !REG(0x8c73794c) && !REG(0x8c70f9ac))
        draw_icon(fb,32*640+580,guide_icon,GUIDE_ICON_W,GUIDE_ICON_H);
    if(dive_ready()) draw_icon(fb,340*640+(640-PROMPT_W)/2,prompt,PROMPT_W,PROMPT_H);
    for(u32 i=0;i<5;i++) {
        u32 id=current(i);
        if(!id) continue;
        const Cue *cue=cues+id-1;
        volatile u32 *bottom=RAM(0xa5000000+base+1280*(448-HEIGHT));
        if(id==DATE_PAGE) {
            /* The original film includes a date at the bottom of the frame. */
            line(RAM(0xa5000000+base+1280*362),cue->a,cue->wa);
        } else if(cue->wb) {
            line(bottom-320*HEIGHT,cue->a,cue->wa);
            line(bottom,cue->b,cue->wb);
        } else line(bottom,cue->a,cue->wa);
        s.cue=id;
        s.painted++;
        break;
    }
}
