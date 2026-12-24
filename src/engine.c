typedef unsigned char u8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32;
typedef struct { u16 x,y,cols,rows; u16 cx,cy; u16 px,py; u16 indent; s16 delay; u16 pos,spos; u8*str; u8*sstr; u16*buf; u8 sel,items; u16 flags; } W;
typedef struct { u16 u,v,tpage,clut0; } F; /* +4 tpage, +6.. cluts */
extern int zalloc(int size,int tag,void*user); extern void zfree(void*); extern void snd(int); extern void frame(W*); extern void arrow(W*);
extern W wins[4]; extern u8*prim; extern u8*prim_end; extern u32*ot; extern u32 pad_new; extern u8 pad_held; extern u8 nowin;
extern const u16 glyphs[256]; extern void(*const macro[])(W*);
extern int zf,zx,zy,zs;
extern u16 font16a[],font16b[]; extern u16 f12_tpage; extern u16 f12_clut[];
extern u8 w16[256],w12[256],w8[96];
#define STRIDE(w) ((w)->cols*3+2)
static void clr(u16*p,int n){ while(n-->0)*p++=0; }
static W*mk(int x,int y,int c,int r,int p,int q,int fl){
  for(int i=0;i<4;i++){ W*w=&wins[i]; if(w->buf)continue;
    u32*z=(u32*)w; for(int k=0;k<10;k++)z[k]=0;
    int n=(c*3+2)*r; zalloc(n*2,1,&w->buf); if(!w->buf) return 0; clr(w->buf,n);
    w->x=x;w->y=y;w->cols=c;w->rows=r;w->cx=x+c*p;w->cy=y+r*q;w->flags=fl; return w; }
  return 0; }
W*win14(int x,int y,int c,int r){ W*w=mk(x,y,c,r,7,8,0x2000); if(w)snd(5); return w; }
W*win12(int x,int y,int c,int r){ return mk(x,y,c,r,6,6,0x8800); }
void newline(W*w){
  w->px=w->indent; w->py++;
  if(w->py>=w->rows){ int s=STRIDE(w),n=s*(w->rows-1); w->py=w->rows-1; u16*b=w->buf; for(int i=0;i<n;i++)b[i]=b[i+s]; clr(b+n,s); } }
int ctl(W*w){
  switch(w->str[w->pos++]){
    case 0: w->delay=w->str[w->pos++]; return 0;
    case 1: if(!pad_held){ w->pos-=2; return 0; } return 1;
    case 2: clr(w->buf,STRIDE(w)*w->rows); w->px=w->py=0; return 0;
    case 3: snd(8); return 0; }
  return 0; }
static void put(W*w,int g){
  if(w->px>=STRIDE(w)) newline(w);
  w->buf[w->py*STRIDE(w)+w->px]=g; w->px++; }
void type(W*w){
  if(!w->pos&&!w->sstr&&w->px>w->indent) newline(w); /* new message in a used window */
  int n=2;
  for(;;){ int c=w->str[w->pos++];
    if(c==0){
      if(w->sstr){ w->str=w->sstr; w->pos=w->spos; w->sstr=0; continue; }
      if(!(w->flags&0x8000)){ if(!pad_held){ w->flags|=0x4000; w->pos--; return; } w->flags&=0xbfff; newline(w); }
      w->str=0; return; }
    if(c<=10) c=c<<8|w->str[w->pos++];
    else if(c==11){ if(!pad_held){ w->flags|=0x4000; w->pos--; return; } w->flags&=0xbfff; newline(w); continue; }
    else if(c==12){ macro[w->str[w->pos++]](w); continue; }
    else if(c==13){ if(w->pos==1&&!w->sstr&&!w->px) continue; newline(w); return; }
    else if(c==14){ if(w->indent){ w->indent=0; continue; } c=0x10b; w->indent=w->px+1; }
    else if(c==15){ if(!ctl(w)) return; continue; }
    else { c=glyphs[c]; if(!c) continue; }
    put(w,c);
    if(pad_new&15) continue;
    if(--n==0) return; } }
void all(W*w){
  if(!w->pos&&!w->sstr&&w->px>w->indent) newline(w); /* new message in a used window */
  for(;;){ int c=w->str[w->pos++];
    if(c==0){ if(w->sstr){ w->str=w->sstr; w->pos=w->spos; w->sstr=0; continue; } w->str=0; return; }
    if(c<=10) c=c<<8|w->str[w->pos++];
    else if(c==11) continue;
    else if(c==12){ macro[w->str[w->pos++]](w); continue; }
    else if(c==13){ if(w->pos==1&&!w->sstr&&!w->px) continue; newline(w); continue; }
    else if(c==14){ if(w->indent){ w->indent=0; continue; } c=0x10b; w->indent=w->px+1; }
    else if(c==15){ if(w->str[w->pos]==1) w->pos++; else ctl(w); continue; }
    else { c=glyphs[c]; if(!c) continue; }
    put(w,c); } }
static inline int adv16(int g){ return (g>>8)==1?w16[g&255]:14; }
static inline int adv12(int g){ return (g>>8)==1?w12[g&255]:12; }
static inline void link(int i,void*p){ u32*o=ot; *(u32*)p=(*(u32*)p&0xff000000)|(o[i]&0xffffff); o[i]=(o[i]&0xff000000)|((u32)p&0xffffff); }
static void tp(int t){ if(prim+8<prim_end){ u32*p=(u32*)prim; prim+=8; p[0]=0x01000000; p[1]=0xe1000000|(t&0x1ff); link(1,p); } }
void draw14(W*w){
  zf=0; if(!(w->flags&0x400)) frame(w);
  int s=STRIDE(w); 
  for(int pg=0;pg<2;pg++){ u16*f=pg?font16b:font16a; int any=0; u16*b=w->buf; int y=w->y;
    for(int r=0;r<w->rows;r++,y+=16,b+=s){ int x=w->x;
      for(int i=0;i<s;i++){ int g=b[i]; if(!g){ x+=14; continue; }
        int a=adv16(g); g-=0x100;
        if((g>=0x400)==pg && g!=0x20){
          if(prim+20>=prim_end) break;
          u32*p=(u32*)prim; prim+=20; any=1;
          p[0]=0x04000000; p[1]=0x64808080; p[2]=(y&0xffff)<<16|(x&0xffff);
          p[3]=(u32)f[3+((g>>8)&3)]<<16|(g&0xf0)<<8|(g&15)<<4;
          p[4]=15<<16|a; link(1,p); }
        x+=a; } }
    if(any) tp(f[2]); }
  if(w->flags&0x4000) arrow(w); }
static int zm(int v,int c){ return c+(((v-c)*zs+0x800)>>12); }
void drawz(W*w){
  zx=w->cx; zy=w->cy; zf=1;
  if(!(w->flags&0x2000)){ w->delay-=0x100; zs=w->delay; if(zs<0){ w->flags&=0xefff; w->delay=0; if(w->buf){ zfree(w->buf); w->buf=0; } return; } }
  else { w->delay+=0x100; zs=w->delay; if(zs>=0x1000){ w->flags&=0xdfff; w->delay=0; zs=0x1000; } }
  if(!(w->flags&0x400)) frame(w);
  int s=STRIDE(w); u16*b=w->buf; int y=w->y;
  for(int r=0;r<w->rows;r++,y+=16,b+=s){ int x=w->x;
    for(int i=0;i<s;i++){ int g=b[i]; if(!g){ x+=14; continue; }
      int a=adv16(g); g-=0x100; if(g==0x20){ x+=a; continue; }
      if(prim+40>=prim_end) return;
      u32*p=(u32*)prim; prim+=40; u16*f=g>=0x400?font16b:font16a;
      int u=(g&15)<<4,v=g&0xf0; int u2=u+a>255?255:u+a, v2=v+15;
      int x0=zm(x,zx)&0xffff,x1=zm(x+a,zx)&0xffff,y0=zm(y,zy)<<16,y1=zm(y+15,zy)<<16;
      p[0]=0x09000000;p[1]=0x2c808080;p[2]=y0|x0;p[3]=(u32)f[3+((g>>8)&3)]<<16|v<<8|u;p[4]=y0|x1;p[5]=(u32)f[2]<<16|v<<8|u2;p[6]=y1|x0;p[7]=v2<<8|u;p[8]=y1|x1;p[9]=v2<<8|u2;
      link(1,p); x+=a; } } }
void draw12(W*w){
  zs=0x1000; int s=STRIDE(w); u16*b=w->buf; int y=w->y;
  for(int r=0;r<w->rows;r++,y+=12,b+=s){ int x=w->x;
    for(int i=0;i<s;i++){ int g=b[i]; if(!g){ x+=12; continue; }
      int a=adv12(g); g-=0x100; if(g==0x20){ x+=a; continue; }
      if(prim+20>=prim_end) break;
      u32*p=(u32*)prim; prim+=20; int pl=g/441; g-=pl*441; int row=g/21; g-=row*21;
      p[0]=0x04000000;p[1]=0x64808080;p[2]=(y&0xffff)<<16|(x&0xffff);p[3]=(u32)f12_clut[pl]<<16|(row*11)<<8|g*12;p[4]=11<<16|a; link(1,p); x+=a; } }
  tp(f12_tpage); }
int width14(const u8*t){ int x=0,m=0; for(;;){ int c=*t++; if(!c||c==13){ if(x>m)m=x; x=0; if(!c) return m; continue; }
  if(c<=10) c=c<<8|*t++; else if(c==11||c==14) continue; else if(c==12){ t++; x+=40; continue; } else if(c==15){ if(*t++==0)t++; continue; } else c=glyphs[c];
  if(c) x+=adv16(c); } }
/* location banner */
extern W banner; extern u8*const places[]; extern s16 banner_t;
static u16 bbuf[64];
void place(int n){
  W*w=&banner; u32*z=(u32*)w; for(int k=0;k<10;k++)z[k]=0; clr(bbuf,64);
  u8*t=places[n]; int px=width14(t); int c=(px+13)/14; if(c>20)c=20; if(c<1)c=1;
  w->str=t; w->buf=bbuf; w->cols=c; w->rows=1; w->x=(256-px)/2; w->y=0x40; w->cx=0x80; w->cy=0x78; w->flags=0x2000;
  all(w); banner_t=0xb4; }

/* choice window: returns x<<8|cols for a string (right edge kept at 0xf2) */
int choice(const u8*t){ int c=(width14(t)+13)/14; if(c<3)c=3; if(c>15)c=15; return (0xc8-(c-3)*14)<<8|c; }
/* ---- free-standing strings ---- */
extern int bright(void); extern u8 names[][16]; extern u8*nameptr[]; extern u8*const items[]; extern u8*const tbl21[];
extern s16 v_12,v_0c,v_14,v_21; extern u16 v_10lo,v_10hi; extern int sprintf(u8*,const char*,...);
extern const char fmt_d[],fmt_s[]; extern F f12,f8;
static u32 colr(int fl){ int b=bright()&0xff; return ((fl&2)?b:0)|((fl&4)?b:0)<<8|((fl&1)?b:0)<<16; }
static const u8*macstr(int n,u8*tmp){
  if(n<7||n==0x16) return names[n==0x16?7:n];
  if(n>=0x19&&n<=0x1c) return names[*nameptr[n-0x19]-1];
  if(n==0x12) return items[v_12];
  if(n==0x10){ sprintf(tmp,fmt_d,(int)v_10hi<<16|v_10lo); return tmp; }
  if(n==0x0c){ sprintf(tmp,fmt_s,tbl21[v_0c]); return tmp; }
  if(n==0x14){ sprintf(tmp,fmt_s,tbl21[v_14]); return tmp; }
  if(n==0x21){ sprintf(tmp,fmt_s,tbl21[v_21]); return tmp; }
  return (const u8*)""; }
static int s12(int x0,int y,const u8*t,int o,u32 cmd,int sq,int depth){
  int x=x0,h=11-(sq<0?-sq:sq); u8 tmp[64];
  for(;;){ int c=*t++; if(!c) return x-x0;
    if(c==13){ y+=12; x=x0; continue; }
    if(c==12){ c=*t++; if(depth<2) x+=s12(x,y,macstr(c,tmp),o,cmd,sq,depth+1); continue; }
    if(c<10) c=c<<8|*t++; else c=glyphs[c];
    if(!c) continue;
    int a=adv12(c); int g=c-0x100;
    if(g!=0x20){ if(prim+20>=prim_end) return x-x0;
      u32*p=(u32*)prim; prim+=20; int pl=g/441; g-=pl*441; int row=g/21; g-=row*21;
      p[0]=0x04000000;p[1]=cmd;p[2]=(y&0xffff)<<16|(x&0xffff);
      p[3]=(u32)f12.clut0<<16; if(1){ u16*cl=&f12.clut0; p[3]=(u32)cl[pl]<<16; }
      p[3]|=((row*11+f12.v-(sq>0?0:sq))&0xff)<<8|((g*12+f12.u)&0xff);
      p[4]=h<<16|a; link(o,p); }
    x+=a; } }
static void tpo(int t,int o){ if(prim+8<prim_end){ u32*p=(u32*)prim; prim+=8; p[0]=0x01000000; p[1]=0xe1000000|(t&0x1ff); link(o,p); } }
int str12(int x,int y,const u8*t,int o,int semi,int sq,int col){
  int a=sq<0?-sq:sq; semi&=0xff; col&=0xff; if(a>=11) return 0;
  a=s12(x,y,t,o,0x64000000|(semi?0x02000000:0)|colr(col),sq,0); tpo(f12.tpage,o); return a; }
int str8(int x,int y,const u8*t,int o,int semi,int sq,int col){
  int h=8-(sq<0?-sq:sq); u32 cmd; semi&=0xff; if(h<=0) return 0; cmd=0x64000000|(semi?0x02000000:0)|colr(col);
  for(;;){ int c=*t++; if(!c) break; if(c=='@') continue;
    int a=8,g,dx=0,dy=0;
    if(c<0x80){ g=c-0x20; if(g<0) continue; a=w8[g]; if(c==' '||c=='_'){ x+=a; continue; } }
    else { if(c<0xa0){ x+=8; continue; } g=c-0xa0+0x80; if(c==0xde||c==0xdf){ dx=-7; dy=-7; a=0; if(sq<-1) continue; } }
    if(prim+20>=prim_end) return 0;
    u32*p=(u32*)prim; prim+=20;
    p[0]=0x04000000;p[1]=cmd;p[2]=((y+dy)&0xffff)<<16|((x+dx)&0xffff);
    p[3]=(u32)f8.clut0<<16|(((g>>5)*8+f8.v-(sq>0?0:sq))&0xff)<<8|(((g&31)*8+f8.u)&0xff);
    p[4]=h<<16|(a>8||!a?8:a); link(o,p); x+=a; }
  tpo(f8.tpage,o); return 0; }
int len8(const u8*t){ int x=0; for(;;){ int c=*t++; if(!c) return (x+7)>>3; if(c=='@'||c==0xde||c==0xdf) continue; x+=(c>=0x20&&c<0x80)?w8[c-0x20]:8; } }
int len12(const u8*t){ int x=0; for(;;){ int c=*t++; if(!c) return (x+6)/12; if(c==12) return 0; if(c==13) continue;
  if(c<10) c=c<<8|*t++; else c=glyphs[c]; if(c) x+=adv12(c); } }
/* full-size name -> 8x8 string. returns 0 when it holds something the small font lacks */
int to8(const u8*t,u8*o){ for(;;){ int c=*t++; if(!c) break; if(c==13) continue;
  if(c<10){ c=c<<8|*t++; if(c>=0x120&&c<0x17f) c-=0x100; else if(c>=0x110&&c<0x11a) c=c-0x110+'0'; else return 0; }
  else if(c==' ') c='_';
  *o++=c; } *o=0; return 1; }

int len12m(const u8*t,int*lines){ int x=0,m=0,n=1; for(;;){ int c=*t++; if(c&&c!=13){ if(c<10) c=c<<8|*t++; else c=glyphs[c]; if(c) x+=adv12(c); continue; } if(x>m) m=x; if(!c) break; x=0; n++; } *lines=n; return (m+11)/12; }
/* map change: slide the freshly loaded map down in place. The original needed three copies in memory and skipped the copy when they did not fit. */
extern u32*zone; extern u32*maptmp; extern u32 mapsize; extern u32 mapptr;
void reloc(void){
  u32*src=maptmp; u32 size=mapsize; u32 need=((size+3)&~3u)+0x18; u32*end=zone+1; u32*b;
  zfree(src);
again:
  for(b=(u32*)zone[5];b!=end;b=(u32*)b[4]) if(b[1]&&b[2]>=100){ zfree(b+6); goto again; }
  for(b=(u32*)zone[5];b!=end;b=(u32*)b[4]) if(!b[1]&&(int)b[0]>=(int)need) break;
  if(b!=end){ u32*d=b+6; if(d!=src){ int n=(size+3)>>2; u32*q=d; u32*s=src; while(n-->0)*q++=*s++; } }
  mapptr=zalloc(size,1,0); }
/* debug codes: hold L1+R1 and press Select (debug room, map 0x53) or Start (the developers' start menu, event 3 of map 1, which nothing opens any more).
   The same buttons again there go back. mapno is the real map; curmap is only the last warp, which loading a save does not update. Called where the field checks its buttons, so only when the player is free to act. */
extern u16 curmap,mapno; extern void request(void*,int); extern u32 pad_held32;
static u16 back[4]; static u8 dstate,dwait;   /* 0 none, 1 in the debug room, 2 in the town for the menu, 3/4 on the way to 1/2 */
static void goreq(int x,int y,int t,int m){ u16 r[6]; r[0]=x; r[1]=y; r[2]=r[3]=0; r[4]=t; r[5]=m; request(r,0); }
u32 dbgkey(u8*o){
  u32 n=pad_held32; u16*p=(u16*)o; int m=mapno,here=m==0x53?1:m==1?2:0,want;
  if(dstate>2){ if(here!=dstate-2) dwait=0; else if(++dwait>=40){ dstate=here; if(here==2){ goreq(0,0,4,3); return 0; } } }
  else if(dstate!=here) dstate=0;
  if((pad_new&0xc)!=0xc) return n;
  if(n&0x100) want=1; else if(n&0x800) want=2; else return n;
  if(dstate==want){ dstate=0; goreq(back[0],back[1],back[2],back[3]); return 0; }
  if(want==1&&here==1) return 0;
  if(want==2&&here==2&&!dstate){ goreq(0,0,4,3); return 0; }
  if(!dstate||dstate>2){ back[0]=(p[2]-64)>>7; back[1]=(p[3]-64)>>7; back[2]=3|o[13]<<8; back[3]=curmap>>8==m?curmap:m<<8; }
  dstate=want+2; dwait=0;
  if(want==1) goreq(7,7,0x403,0x5300); else goreq(5,5,0x403,0x100);
  return 0; }
