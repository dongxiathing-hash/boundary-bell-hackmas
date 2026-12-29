from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from core import compare
from scenes import REAL_REFERENCE,REAL_CASES
import math
out=Path("demo"); W,H=1224,744; cream="#f4f0e4"; green="#195e48"; dark="#20382e"; muted="#59635b"; red="#993a2b"; tan="#dfd7c2"; white="#fffdf5"; brown="#c8553a"
im=Image.new("RGB",(W,H),cream);d=ImageDraw.Draw(im)
sans="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf";bold="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf";ser="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf";mono="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def text(x,y,s,size=23,color=dark,font=sans):d.text((x,y),s,fill=color,font=ImageFont.truetype(font,size))
def box(coords,c,outline=tan):d.rounded_rectangle(coords,radius=11,fill=c,outline=outline,width=1)
for x in range(-30,W+55,54):
 d.polygon([(x,0),(x+18,0),(x+11,9),(x-7,9)],fill=green);d.polygon([(x+24,0),(x+43,0),(x+36,9),(x+17,9)],fill=brown)
d.ellipse((54,31,107,84),fill=green);text(68,38,"±",31,"white",bold);text(125,33,"Boundary Bell",28,dark,bold);text(126,67,"V3 / REAL INTERVAL CERTIFICATE",15,muted,mono)
d.line((55,102,1169,102),fill=tan,width=2);text(54,118,"An error that every integer misses.",47,dark,ser);text(57,184,"One additional equality bar silently changes two real-number answers.",24,muted)
box((56,237,1168,522),white)
for y,desc,filled in [(314,"ORIGINAL   x² < 2",False),(435,"DRAFT       x² ≤ 2",True)]:
 text(78,y-22,desc,27,dark,mono)
 x0=563;xmax=1091;xmid=(x0+xmax)/2;scale=(xmax-x0)/6;xl=xmid-math.sqrt(2)*scale;xr=xmid+math.sqrt(2)*scale
 d.line((x0,y+10,xmax,y+10),fill="#909b8b",width=2);d.line((xl,y+10,xr,y+10),fill=green,width=8)
 for px,label in [(xl,"−√2"),(xr,"√2")]:
  d.ellipse((px-8,y+2,px+8,y+18),fill=green if filled else white,outline=green,width=3);text(px-26,y+25,label,20,muted)
text(563,255,"Exact root membership",18,muted,bold)
r=compare(REAL_REFERENCE,REAL_CASES["irrational"][2]);q=r["questions"][0];n=len(q["certificate"]["interior_roots"])
box((55,550,1168,655),"#f7e5db");text(76,561,"HOLD",27,red,bold);text(206,562,f"{n} exact algebraic boundary witnesses; no integer witnesses.",25,red,bold)
text(76,606,"Sturm isolates every real root. Rational samples certify the open sign cells.",22,dark)
text(58,688,"Local orig. synthetic example. Proof: compare every sign cell AND root; not a numerical grid.",18,muted)
im.save(out/"real-witness-poster.png");print("real poster saved")
