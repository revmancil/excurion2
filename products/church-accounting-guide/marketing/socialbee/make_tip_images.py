"""Square 1080x1080 graphics for the four tip posts (Instagram, also fine for LinkedIn/Facebook)."""
from PIL import Image, ImageDraw, ImageFont
NAVY=(58,42,85); LINE=(74,58,104); TEAL=(42,157,143); GOLD=(233,162,59); LIGHT=(232,224,243)
F="/usr/share/fonts/truetype/crosextra/"
head=lambda s: ImageFont.truetype(F+"Caladea-Bold.ttf",s)
body=lambda s: ImageFont.truetype(F+"Carlito-Regular.ttf",s)
bold=lambda s: ImageFont.truetype(F+"Carlito-Bold.ttf",s)
TIPS=[
 ("tip-1-housing-allowance.png","Designate the housing allowance in advance.","It must be in a written resolution before it's paid. It can't be applied retroactively. Adopt next year's in Nov or Dec."),
 ("tip-2-offering-count.png","Two unrelated counters. Every Sunday.","Sign a count sheet, deposit the same or next business day, and have someone else record individual giving."),
 ("tip-3-giving-statements.png","Add the \u201cintangible religious benefits\u201d sentence.","Giving statements for gifts of $250+ must say whether the giver received anything in return."),
 ("tip-4-benevolence.png","The church decides who benevolence helps.","Gifts can't be earmarked for a named person. Two approvers, a written policy, and pay bills directly."),
]
def wrap(d,text,font,width):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=width: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
for i,(fn,title,sub) in enumerate(TIPS,1):
    im=Image.new("RGB",(1080,1080),NAVY); d=ImageDraw.Draw(im)
    for y in range(40,1080,40): d.line([(0,y),(1080,y)],fill=LINE)
    d.line([(110,0),(110,1080)],fill=(94,74,130),width=2)
    d.rectangle([0,0,1080,14],fill=TEAL)
    d.text((150,120),"CHURCH ACCOUNTING TIP #%d"%i,font=bold(34),fill=(196,180,229))
    y=210
    for ln in wrap(d,title,head(78),830): d.text((150,y),ln,font=head(78),fill="white"); y+=94
    y+=24; d.rectangle([150,y,290,y+9],fill=GOLD); y+=60
    for ln in wrap(d,sub,body(44),820): d.text((150,y),ln,font=body(44),fill=LIGHT); y+=60
    d.rectangle([0,960,1080,1080],fill=(42,30,64))
    d.text((150,995),"Dr. Mancil Carroll  \u2022  The Church Accounting Handbook",font=bold(32),fill="white")
    im.save("instagram-images/"+fn,optimize=True)
print("done")
