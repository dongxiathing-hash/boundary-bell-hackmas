from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math,subprocess
from core import compare
from scenes import REFERENCE,CASES
# Independent graphic projection of the agent's real machine results; synthetic subject matter.
W,H=1224,720; FPS=20
SANS="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf";BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf";SER="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf";MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
F={}
def font(size,face=SANS):
 key=(size,face)
 if key not in F:F[key]=ImageFont.truetype(face,size)
 return F[key]
cream="#f4f0e4";white="#fffdf5";green="#1d5441";ink="#20382e";muted="#4f6053";brown="#b94e35";red="#8c3024";line="#cfcbbb";gold="#e4bb57";sage="#e5eedf"
def text(d,x,y,st,size=26,fill=ink,face=SANS):d.text((x,y),st,font=font(size,face),fill=fill,stroke_width=0)
def box(d,xy,bg,outline=None,r=12,w=1):d.rounded_rectangle(xy,radius=r,fill=bg,outline=outline,width=w)
def base(title,step):
 img=Image.new("RGB",(W,H),cream);d=ImageDraw.Draw(img)
 for x in range(-50,W+50,56):
  d.polygon([(x,0),(x+20,0),(x+12,9),(x-8,9)],fill=green);d.polygon([(x+24,0),(x+42,0),(x+34,9),(x+16,9)],fill=brown)
 d.ellipse((53,36,105,88),fill=green);text(d,67,42,"±",31,"white",BOLD);text(d,122,38,"Boundary Bell",29,ink,BOLD);text(d,124,73,"THE WORKSHEET PRINT DESK",13,muted,MONO)
 text(d,947,53,"OFFLINE REPLAY  /  "+step,15,muted,MONO);d.line([(55,107),(1168,107)],fill=line,width=2);text(d,56,127,title,49,ink,SER)
 return img,d
def footer(d,note):d.line([(55,628),(1168,628)],fill=line,width=2);text(d,56,648,note,20,muted)
def comps(d,a,b):
 for x,t,e in [(55,"REFERENCE",a),(627,"DRAFT",b)]:
  box(d,(x,235,x+540,396),white,line);text(d,x+24,254,t,17,muted,MONO);text(d,x+24,300,e,42,ink,MONO)
def badge(d,p,ok):box(d,(900,167,1167,207),sage if ok else "#f6e3d7");text(d,917,174,p,19,green if ok else red,BOLD)
case={k:compare(REFERENCE,v[2]) for k,v in CASES.items()}
result=case["boundary"];q=result["questions"][0]; witness=q["witness"];checks=result["checks"]
i0,d=base("Two files. One added stroke.","1 / 4");text(d,58,193,"A teacher's reference is compared with the print draft.",24,muted);comps(d,"x² < 9","x² ≤ 9");text(d,62,434,"Is that bar a harmless edit?",32,ink,BOLD);text(d,62,498,"The agent checks every integer from −6 to 6.",28,ink);footer(d,"Original synthetic packet. No student data. No model inference at runtime.")
i1,d=base("One integer proves the mistake.","2 / 4");badge(d,"HOLD FOR REVIEW",False);comps(d,"3² < 9   FALSE","3² ≤ 9   TRUE");text(d,60,418,f"Smallest witness: x = {witness['x']}",34,red,BOLD);text(d,60,483,f"Both −3 and +3 flip. The other questions are checked too.",24,ink);text(d,60,534,f"{checks} integer/question pairs checked; last printable revision is unchanged.",23,muted);footer(d,"Witnesses are ordered by absolute value, with nonnegative values first when tied.")
r2=case["rewrite"];i2,d=base("Different ink. Same answers.","3 / 4");badge(d,"CLEAR TO PRINT",True);comps(d,"2x + 2 ≤ 10","x ≤ 4");text(d,60,427,"Every permitted input agrees.",33,green,BOLD);text(d,60,494,f"{r2['checks']} integer/question checks. No needless hold for an algebra rewrite.",23,ink);text(d,60,543,"This is not a claim about values outside the declared intervals.",22,muted);footer(d,"A changed domain, missing question, unsupported expression or changed prose is held.")
i3,d=base("A decision with a receipt.","4 / 4")
rows=[("01  Read","Two pinned reference/draft files; version changes during a read abort the check."),("02  Decide",f"Enumerate allowed integers. Keep the witnesses and both source digests."),("03  Remember","CLEAR updates the printable pointer; HOLD keeps the last good receipt.")]
for j,(k,v) in enumerate(rows):
 y=218+j*105;box(d,(55,y,1168,y+83),white,line);text(d,75,y+18,k,25,green,BOLD);text(d,306,y+23,v,20,ink)
text(d,58,550,"Public demo: synthetic fixtures. Connected worker: separate private Box path.",22,muted);footer(d,"Local prototype replay, not a live Fly deployment. Generated from Boundary Bell's checker.")
out=Path("demo");out.mkdir(exist_ok=True)
# Film uses an original visual UI drawn from authentic local reports, not screenshots of the unreached sponsor system.
arr=[(i0,5.0),(i1,6.5),(i2,5.0),(i3,6.0)];i1.save(out/"witness-poster.png")
cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","pipe:0","-an","-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p","-movflags","+faststart",str(out/"BoundaryBell-demo.mp4")]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for scene,(frame,secs) in enumerate(arr):
 n=round(secs*FPS)
 for j in range(n):
  if scene and j<8: img=Image.blend(arr[scene-1][0],frame,(j+1)/8)
  else:img=frame
  proc.stdin.write(img.tobytes())
proc.stdin.close();rc=proc.wait();assert rc==0
print("Rendered",sum(s for _,s in arr),"s, silent.",out/"BoundaryBell-demo.mp4")
