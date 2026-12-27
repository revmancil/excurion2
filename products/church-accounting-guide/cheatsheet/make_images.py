"""Make Gumroad cover (1280x720) and thumbnail (600x600) for the free church cheat sheet.
Render pages first: pdftoppm -r 110 -png Church-Accounting-Cheat-Sheet.pdf _pg"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
NAVY=(58,42,85); LINE=(74,58,104); TEAL=(42,157,143); GOLD=(233,162,59); LIGHT=(232,224,243)
F="/usr/share/fonts/truetype/crosextra/"
head=lambda s: ImageFont.truetype(F+"Caladea-Bold.ttf",s)
body=lambda s: ImageFont.truetype(F+"Carlito-Regular.ttf",s)
bold=lambda s: ImageFont.truetype(F+"Carlito-Bold.ttf",s)
p1=Image.open("_pg-1.png").convert("RGB"); p2=Image.open("_pg-2.png").convert("RGB")
def bg(w,h):
    im=Image.new("RGB",(w,h),NAVY); d=ImageDraw.Draw(im)
    for y in range(28,h,30): d.line([(0,y),(w,y)],fill=LINE)
    return im.convert("RGBA")
def page(c,pg,h,x,y,a=0):
    p=pg.resize((int(pg.width*h/pg.height),h),Image.LANCZOS).convert("RGBA")
    if a: p=p.rotate(a,expand=True,resample=Image.BICUBIC)
    sh=Image.new("RGBA",(p.width+50,p.height+50),(0,0,0,0)); sh.paste((0,0,0,255),(25,25),p.split()[3].point(lambda v:int(v*.5)))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)),(x-18,y-10)); c.alpha_composite(p,(x,y))
def badge(d,cx,cy,r):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=GOLD); t="FREE"; f=head(int(r*.62)); w=d.textlength(t,font=f); d.text((cx-w/2,cy-r*.42),t,font=f,fill=(29,20,5))
# cover 1280x720
im=bg(1280,720); d=ImageDraw.Draw(im)
d.text((70,90),"FREE 2-PAGE PDF  \u2022  2026 EDITION",font=bold(22),fill=(196,180,229))
d.text((70,130),"Church",font=head(66),fill="white"); d.text((70,205),"Accounting",font=head(66),fill="white"); d.text((70,280),"Cheat Sheet",font=head(66),fill="white")
d.rectangle([70,378,170,384],fill=GOLD)
y=410
for t in ["Designated funds & offerings","Pastor pay & housing allowance","Giving statement rules","12-step close & annual calendar"]:
    d.ellipse([72,y+9,82,y+19],fill=GOLD); d.text((96,y),t,font=body(26),fill=LIGHT); y+=42
d.text((70,612),"By Dr. Mancil Carroll",font=bold(24),fill="white")
page(im,p2,470,880,150,6); page(im,p1,500,720,120,-3); d=ImageDraw.Draw(im); badge(d,1150,120,64)
im.convert("RGB").save("cover-1280x720.png",optimize=True)
# thumbnail 600x600
im=bg(600,600); d=ImageDraw.Draw(im)
page(im,p1,430,120,120,-4); d=ImageDraw.Draw(im)
d.rectangle([0,0,600,92],fill=TEAL); t="Church Accounting Cheat Sheet"; f=head(36); d.text(((600-d.textlength(t,font=f))/2,26),t,font=f,fill="white")
badge(d,510,170,58)
im.convert("RGB").save("thumbnail-600x600.png",optimize=True)
print("done")
