typedef unsigned short u16; typedef unsigned char u8;
struct W{u16 x,y,cols,rows; u16*buf;};
extern int ext(int,void*);
static u8 tab[4]={1,2,3,4};
int f(struct W*w,int n){int s=0;for(int i=0;i<w->cols*w->rows;i++){s+=w->buf[i]*tab[i&3];if(s>n)s=ext(s,w);}return s/3;}
