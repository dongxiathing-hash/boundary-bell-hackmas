from pathlib import Path
import os,json,random,time
import sympy as S
from core import compare
x=S.symbols("x",real=True)
ops=[("<",S.Lt),("<=",S.Le),(">",S.Gt),(">=",S.Ge),("==",S.Eq),("!=",S.Ne)]
rng=random.Random(290126);interval=S.Interval(-4,4)
def q(a,b,c):return f"({a})*x^2+({b})*x+({c})"
def packet(e):return ("## Q\nSynthetic bounded real inequality.\nDomain: reals -4..4\nIf: "+e+"\n").encode()
cases=[]
for i in range(120):
 a,b,c,d,e,f=[rng.randint(-5,5) for _ in range(6)]
 rel1,fn1=rng.choice(ops);rel2,fn2=rng.choice(ops)
 if i%4==0:
  d,e,f=(2*a,2*b,2*c);rel2,fn2=rel1,fn1
 l=fn1(a*x*x+b*x+c,0);r=fn2(d*x*x+e*x+f,0)
 cases.append((q(a,b,c)+" "+rel1+" 0",q(d,e,f)+" "+rel2+" 0",l,r))
for p,k in [(x*x-2,2),(x*x-3,3),(x*x-5,5),(x*x+x-3,1)]:
 # strict vs weak boundaries, exact algebraic roots
 ss=str(p).replace("**","^");cases.append((ss+" < 0",ss+" <= 0",S.Lt(p,0),S.Le(p,0)))
start=time.monotonic();stats={"tested":len(cases),"oracle_resolved":0,"match":0,"clear":0,"hold":0,"mismatches":[],"runtime_seconds":0}
for idx,(a,b,l,r) in enumerate(cases):
 lhs=S.solveset(l,x,domain=S.S.Reals) & interval; rhs=S.solveset(r,x,domain=S.S.Reals) & interval
 empty=S.SymmetricDifference(lhs,rhs).is_empty
 if empty not in (True,False):continue
 stats["oracle_resolved"]+=1
 expected="CLEAR" if empty else "HOLD";res=compare(packet(a),packet(b));actual=res["status"]
 if expected!=actual:stats["mismatches"].append({"case":idx,"a":a,"b":b,"actual":actual,"expected":expected})
 else:stats["match"]+=1
 stats["clear"]+=int(actual=="CLEAR");stats["hold"]+=int(actual=="HOLD")
stats["runtime_seconds"]=round(time.monotonic()-start,3)
assert not stats["mismatches"] and stats["oracle_resolved"]==len(cases),stats
Path(os.environ.get("BOUNDARY_ORACLE_OUTPUT","oracle-recheck.json")).write_text(json.dumps(stats,indent=2)+"\n");print(stats)
