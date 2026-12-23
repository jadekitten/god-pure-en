import sys,glob; from PIL import Image,ImageDraw
# sheet.py out cols cellw cellh files...
o,c,w,h=sys.argv[1],*map(int,sys.argv[2:5]); fs=[g for a in sys.argv[5:] for g in sorted(glob.glob(a))]
r=(len(fs)+c-1)//c; S=Image.new('RGB',(c*w,r*(h+12)),(60,0,80)); d=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB'); 
    if im.width>w or im.height>h: im.thumbnail((w,h))
    x,y=i%c*w,i//c*(h+12); S.paste(im,(x,y+12)); d.text((x,y),f.replace('\\','/').split('/')[-1][:-4],fill=(255,255,0))
S.save(o)
