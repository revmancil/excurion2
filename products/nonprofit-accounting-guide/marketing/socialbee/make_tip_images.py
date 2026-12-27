"""Square 1080x1080 graphics for the four tip posts (Instagram, also fine for LinkedIn/Facebook)."""
from PIL import Image, ImageDraw, ImageFont
NAVY=(31,58,95); LINE=(44,76,117); TEAL=(42,157,143); GOLD=(233,162,59); LIGHT=(220,231,243)
F="/usr/share/fonts/truetype/crosextra/"
head=lambda s: ImageFont.truetype(F+"Caladea-Bold.ttf",s)
body=lambda s: ImageFont.truetype(F+"Carlito-Regular.ttf",s)
bold=lambda s: ImageFont.truetype(F+"Carlito-Bold.ttf",s)
TIPS=[
 ("tip-1-board-reserves.png","Board-designated reserves are NOT restricted funds.","The board set the limit, so the board can lift it. Keep them in the \u201cwithout donor restrictions\u201d column."),
 ("tip-2-releasing-restrictions.png","Spent a restricted grant? Release the restriction.","Record \u201cnet assets released from restrictions,\u201d or your restricted balance keeps growing on paper."),
 ("tip-3-donor-receipts.png","Gifts of $250+ need a written receipt.","Include your name, the amount, and whether the donor got anything in return. Never value non-cash gifts."),
 ("tip-4-fraud-prevention.png","One-person finance team? Add a second set of eyes.","Treasurer sees bank statements directly. Dual approval on big payments. Never change vendor bank info by email."),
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
    d.line([(110,0),(110,1080)],fill=(59,96,145),width=2)
    d.rectangle([0,0,1080,14],fill=TEAL)
    d.text((150,120),"NONPROFIT ACCOUNTING TIP #%d"%i,font=bold(34),fill=(168,198,229))
    y=210
    for ln in wrap(d,title,head(78),830): d.text((150,y),ln,font=head(78),fill="white"); y+=94
    y+=24; d.rectangle([150,y,290,y+9],fill=GOLD); y+=60
    for ln in wrap(d,sub,body(44),820): d.text((150,y),ln,font=body(44),fill=LIGHT); y+=60
    d.rectangle([0,960,1080,1080],fill=(22,42,70))
    d.text((150,995),"Dr. Mancil Carroll  \u2022  The Nonprofit Accounting Handbook",font=bold(32),fill="white")
    im.save("instagram-images/"+fn,optimize=True)
print("done")
