#!/usr/bin/env python3
"""Generate assets/print.png + assets/demo.gif with PIL (deterministic, fictional demo)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent.parent; ASSETS=ROOT/"assets"
BG=(4, 18, 12); PANEL=(10, 36, 26); LINE=(24, 74, 54); ACC=(52, 211, 153); ACC2=(163, 230, 53)
TEXT=(244,246,251); MUTED=(174,185,204); YEL=(253,224,71); RED=(253,164,175); GRN=(134,239,172)
TITLE="Inventory Manager"; SUB="Shelves, reorder points and ABC classes"; KPIS=[('8', 'SKUs'), ('40,702', 'stock value'), ('1', 'to reorder'), ('3', 'class A')]; ROWS=[('Coffee 500g', '21 d', 21), ('Rice 5kg', '9 d', 9), ('Olive oil', '64 d', 64), ('Pasta', '14 d', 14), ('Beans', '5 d', 5), ('Sugar', '38 d', 38), ('Flour', '12 d', 12), ('Tea box', '90 d', 90)]; VARIANT="shelves"
def font(n,b=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if Path(p).exists(): return ImageFont.truetype(p,n)
    return ImageFont.load_default()
def frame(pulse=0):
    img=Image.new("RGB",(1280,800),BG); d=ImageDraw.Draw(img,"RGBA")
    d.ellipse([820,-260,1420,300],fill=ACC+(46,)); d.ellipse([-280,480,320,920],fill=ACC2+(34,))
    d.rounded_rectangle([48,40,150,78],19,outline=ACC,width=2)
    d.text((66,50),"ARA 1210",font=font(17,True),fill=ACC)
    d.text((48,96),TITLE,font=font(42,True),fill=TEXT)
    d.text((50,150),SUB,font=font(20),fill=MUTED)
    x=1030; d.rounded_rectangle([x,44,x+202,90],23,fill=PANEL,outline=LINE,width=2)
    for i,lab in enumerate(["EN","PT","ES"]):
        if i==0: d.rounded_rectangle([x+6,50,x+70,84],17,fill=ACC)
        d.text((x+22+i*66,57),lab,font=font(17,True),fill=(16,19,28) if i==0 else MUTED)
    for i,(v,l) in enumerate(KPIS):
        bx=48+i*302; d.rounded_rectangle([bx,196,bx+282,306],20,fill=PANEL,outline=LINE,width=2)
        d.text((bx+22,218),v,font=font(36,True),fill=ACC); d.text((bx+22,268),l,font=font(16),fill=MUTED)
    d.rounded_rectangle([48,330,1232,560],20,fill=PANEL,outline=LINE,width=2)
    if VARIANT=="lanes":
        for i,(n,v,f) in enumerate(ROWS[:4]):
            y=362+i*48; d.text((76,y),n,font=font(19,True),fill=TEXT)
            for j in range(14):
                cx=430+j*46+((pulse*7)%20 if j%3==0 else 0)
                d.ellipse([cx,y+2,cx+26,y+28],fill=ACC if j*7<f else LINE)
            d.text((1110,y),v,font=font(19,True),fill=ACC)
    elif VARIANT=="shelves":
        for i,(n,v,f) in enumerate(ROWS[:8]):
            bx=76+(i%4)*292; by=360+(i//4)*96
            d.rounded_rectangle([bx,by,bx+262,by+80],12,outline=LINE,width=2)
            hh=int(52*min(100,f)/100); d.rounded_rectangle([bx+12,by+66-hh,bx+70,by+66],6,fill=ACC)
            d.text((bx+86,by+12),n[:18],font=font(17,True),fill=TEXT)
            d.text((bx+86,by+40),v,font=font(17),fill=ACC)
            d.line([bx+8,by+70,bx+254,by+70],fill=ACC2,width=4)
    elif VARIANT=="bars":
        for i,(n,v,f) in enumerate(ROWS[:5]):
            y=356+i*40; d.text((76,y),n,font=font(18,True),fill=TEXT)
            d.rounded_rectangle([360,y+3,1020,y+24],10,fill=LINE)
            w=int(660*min(100,f)/100); d.rounded_rectangle([360,y+3,360+max(24,w),y+24],10,fill=RED if f>92 else ACC)
            d.text((1044,y),v,font=font(18,True),fill=ACC)
    else:
        for i,(n,v,f) in enumerate(ROWS[:12]):
            bx=76+(i%6)*192; by=356+(i//6)*92
            c=RED if f<40 else (YEL if f<75 else ACC)
            d.rounded_rectangle([bx,by,bx+172,by+76],12,fill=c+(70,),outline=c,width=2)
            d.text((bx+14,by+10),n[:14],font=font(16,True),fill=TEXT)
            d.text((bx+14,by+38),v,font=font(18,True),fill=c)
    y=592
    for n,v,f in ROWS[:4]:
        d.text((64,y),n,font=font(18),fill=TEXT); d.text((560,y),v,font=font(18,True),fill=ACC)
        d.rounded_rectangle([820,y+4,1180,y+20],8,fill=LINE)
        d.rounded_rectangle([820,y+4,820+int(360*min(100,f)/100),y+20],8,fill=ACC)
        y+=44
    d.text((48,762),"127.0.0.1:12100 · local & private · EN / PT / ES",font=font(16),fill=MUTED)
    d.rounded_rectangle([820,758,1232,770],6,fill=LINE)
    d.rounded_rectangle([820,758,820+int(412*(pulse+1)/12),770],6,fill=ACC)
    return img
def main():
    ASSETS.mkdir(exist_ok=True)
    frame(0).save(ASSETS/"print.png")
    frames=[frame(i) for i in range(12)]
    frames[0].save(ASSETS/"demo.gif",save_all=True,append_images=frames[1:],duration=140,loop=0)
    print("wrote assets/print.png assets/demo.gif")
if __name__=="__main__": main()
