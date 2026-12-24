import mipscc,struct
SY=dict(zalloc=0x8002b624,zfree=0x8002b5cc,snd=0x8002d42c,frame=0x80025500,arrow=0x80025988,wins=0x80110830,prim=0x800e3238,prim_end=0x800e2ff8,ot=0x800e30c0,
 pad_new=0x800e315c,pad_held=0x800e305c,nowin=0x800e308c,glyphs=0x80091328,macro=0x80091528,zf=0x800e2b50,zx=0x800e2b54,zy=0x800e2b58,zs=0x800e2b5c,
 font16a=0x8011d818,font16b=0x8011d840,f12_tpage=0x80105a1c,f12_clut=0x80105a1e,banner=0x801058c8,places=0x800c211c,banner_t=0x800e3064,
 memset=0x800750a8,memcpy=0x80075074,bright=0x8005cd4c,names=0x801121e8,nameptr=0x80108668,items=0x800bcf88,tbl21=0x800c0310,
 v_12=0x8011d5fc,v_0c=0x8011d5f0,v_14=0x8011d600,v_21=0x8011d61a,v_10lo=0x8011d5f8,v_10hi=0x8011d5fa,sprintf=0x80075b38,fmt_d=0x800e26ec,fmt_s=0x800e26f4,f12=0x80105a18,f8=0x80105a40,
 zone=0x800e31b0,maptmp=0x800e2b74,mapsize=0x80107a08,mapptr=0x800e311c,curmap=0x8011d532,mapno=0x800e30d6,request=0x80026858,pad_held32=0x800e305c)
HOOK={'win14':0x8002435c,'win12':0x80024480,'ctl':0x80024740,'newline':0x80024858,'type':0x80024ce8,'all':0x80024f70,'draw14':0x80025bfc,'drawz':0x80025e30,'draw12':0x800261a4,'place':0x80031ee8,
 'str12':0x80058828,'str8':0x800583c0,'len8':0x80057ae8,'len12':0x80057b48,'len12m':0x800715ec,'to8':0x800578ac}
def make(base,w16,w12,w8):
    """-> code bytes, {addr: bytes} patches"""
    W=bytes(w16)+bytes(w12)+bytes(w8); assert len(W)==608
    s=dict(SY,w16=base,w12=base+256,w8=base+512)
    c,l=mipscc.build('src/engine.c',base+608,s)
    J=lambda a:struct.pack('<II',2<<26|(a>>2&0x3ffffff),0)
    P={a:J(l[f]) for f,a in HOOK.items()}
    jal=lambda a:3<<26|(a>>2&0x3ffffff)
    # choice window sizing at 0x8001e934..0x8001e970
    move=lambda d,x:x<<21|d<<11|33
    code=[jal(l['choice']),move(4,19), 0, 0x00022202, 0x304600ff, 2<<26|(0x8001e970>>2&0x3ffffff), 0]
    # jal choice / move a0,s3 ; (nop) ; srl a0,v0,8 ; andi a2,v0,0xff ; j 8001e970 ; nop
    del code[2]
    P[0x8001e934]=struct.pack('<%dI'%len(code),*code)
    # debug room code: jal dbgkey ; move a0,s0  (v0 = buttons newly pressed)
    P[0x8001999c]=struct.pack('<2I',jal(l['dbgkey']),move(4,16))
    # map relocation: jal reloc ; nop ; j 0x8002a3c4 ; nop
    P[0x8002a2fc]=struct.pack('<4I',jal(l['reloc']),0,2<<26|(0x8002a3c4>>2&0x3ffffff),0)
    return W+c,P,l
if __name__=='__main__':
    c,P,l=make(0x8011e000,[8]*256,[8]*256,[8]*96); print(len(c),{k:hex(v) for k,v in l.items() if '$' not in k})
