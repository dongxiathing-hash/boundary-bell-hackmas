"""Exact sign-cell checker for a closed rational-endpoint real interval.

No floating-point sampling is used to certify equality. All polynomial
coefficients, endpoints, Sturm quotients and samples are rational.
"""
from fractions import Fraction as F
from math import gcd,lcm
import ast,operator as op,re,unicodedata
MAX_DEGREE=6
MAX_PRODUCT=14
MAX_BITS=1536
class RealUnsupported(ValueError): pass
def norm(p):
    p=list(p)
    while p and not p[-1]:p.pop()
    if len(p)>MAX_PRODUCT+1 or any(max(z.numerator.bit_length(),z.denominator.bit_length())>MAX_BITS for z in p):raise RealUnsupported("polynomial resource cap")
    return tuple(p)
def const(n): return (F(n),) if n else ()
def add(a,b):return norm((a[i] if i<len(a) else F(0))+(b[i] if i<len(b) else F(0)) for i in range(max(len(a),len(b))))
def scale(a,k):return norm(x*k for x in a)
def sub(a,b):return add(a,scale(b,F(-1)))
def mul(a,b):
    if not a or not b:return ()
    z=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):z[i+j]+=x*y
    return norm(z)
def remdiv(a,b):
    if not b:raise RealUnsupported("polynomial division by zero")
    q=[F(0)]*max(0,(len(a)-len(b)+1));r=a
    while r and len(r)>=len(b):
        n=len(r)-len(b);c=r[-1]/b[-1];q[n]+=c
        r=sub(r,tuple([F(0)]*n)+scale(b,c))
    return norm(q),r
def deriv(a):return norm(F(i)*a[i] for i in range(1,len(a)))
def evalp(a,x):
    y=F(0)
    for v in reversed(a):y=y*x+v
    return y
def monic(p):return scale(p,1/p[-1]) if p else ()
def poly_gcd(a,b):
    while b:a,b=b,remdiv(a,b)[1]
    return monic(a)
def squarefree(p):
    if len(p)<=1:return p
    q,r=remdiv(p,poly_gcd(p,deriv(p)))
    assert not r
    return monic(q)
def sturm(p):
    if len(p)<=1:return [p]
    s=[p,deriv(p)]
    while True:
        r=remdiv(s[-2],s[-1])[1]
        if not r:return s
        s.append(scale(r,1/abs(r[-1])*-1))
def sign(x):return 1 if x>0 else -1 if x<0 else 0
def variation(s,x):
    z=[sign(evalp(p,x)) for p in s]
    z=[v for v in z if v]
    return sum(a!=b for a,b in zip(z,z[1:]))
def count(s,a,b):return variation(s,a)-variation(s,b)
def without_root(p,x):
    if p and evalp(p,x)==0:
        q,r=remdiv(p,(-x,F(1)));assert not r;return q
    return p
CMP={ast.Lt:op.lt,ast.Gt:op.gt,ast.Eq:op.eq,ast.NotEq:op.ne,ast.LtE:op.le,ast.GtE:op.ge}
def parse_predicate(raw):
    if len(raw)>200:raise RealUnsupported("real predicate exceeds text cap")
    raw=unicodedata.normalize("NFKC",raw).replace("−","-").replace("≤","<=").replace("≥",">=").replace("≠","!=").replace("^","**").replace("×","*")
    raw=re.sub(r"(?<![=<>!])=(?!=)","==",raw)
    try:t=ast.parse(raw.strip(),mode="eval").body
    except (ValueError,SyntaxError,RecursionError):raise RealUnsupported("unrecognized real predicate") from None
    if sum(1 for _ in ast.walk(t))>72:raise RealUnsupported("real predicate exceeds node cap")
    def walk(n):
        if type(n) is ast.Name and n.id=="x":return (F(0),F(1))
        if type(n) is ast.Constant and type(n.value) is int and abs(n.value)<=10000:return const(n.value)
        if type(n) is ast.UnaryOp and type(n.op) in (ast.UAdd,ast.USub):
            return scale(walk(n.operand),F(-1 if type(n.op) is ast.USub else 1))
        if type(n) is ast.BinOp:
            a,b=walk(n.left),walk(n.right);kind=type(n.op)
            if kind is ast.Add:r=add(a,b)
            elif kind is ast.Sub:r=sub(a,b)
            elif kind is ast.Mult:r=mul(a,b)
            elif kind is ast.Div and len(b)==1 and b[0]:r=scale(a,1/b[0])
            elif kind is ast.Pow and type(n.right) is ast.Constant and type(n.right.value) is int and 0<=n.right.value<=6:
                r=const(1)
                for _ in range(n.right.value):r=mul(r,a)
            else:raise RealUnsupported("only polynomial expressions with constant nonzero denominators are supported on reals")
            if len(r)>MAX_DEGREE+1:raise RealUnsupported("real polynomial degree cap")
            return r
        raise RealUnsupported("unsupported expression over the reals")
    if type(t) is not ast.Compare or len(t.ops)>4 or any(type(o) not in CMP for o in t.ops):raise RealUnsupported("expected real comparison or comparison chain")
    vals=[walk(n) for n in [t.left,*t.comparators]]
    return [(sub(a,b),CMP[type(o)]) for a,b,o in zip(vals,vals[1:],t.ops)]
def sign_at_root(p,root_poly,a,b):
    if not p:return 0
    if len(p)==1:return sign(p[0])
    common=poly_gcd(p,root_poly)
    if len(common)>1 and count(sturm(common),a,b):return 0
    return sign(evalp(p,a))
def midpoint_not_root(p,a,b):
    for div in range(2,MAX_PRODUCT+4):
        m=a+(b-a)/div
        if evalp(p,m):return m
    raise RealUnsupported("cannot split root interval")
def isolate_open(p,lo,hi):
    if len(p)<=1:return []
    s=sturm(p);total=count(s,lo,hi)
    pending=[(lo,hi,total)];done=[];steps=0
    while pending:
        a,b,n=pending.pop();steps+=1
        if steps>640:raise RealUnsupported("root isolation budget exceeded")
        if not n:continue
        if a>=b or n<0:raise RealUnsupported("invalid isolation interval")
        if n==1 and a>lo and b<hi:
            done.append((a,b));continue
        m=midpoint_not_root(p,a,b);left=count(s,a,m)
        if left:pending.append((a,m,left))
        if n-left:pending.append((m,b,n-left))
    return sorted(done)
def int_coeff(p):
    if not p:return [0]
    d=lcm(*(x.denominator for x in p));v=[int(x*d) for x in p];g=gcd(*v)
    if g<0:g=-g
    v=[x//g for x in v]
    if v[-1]<0:v=[-x for x in v]
    return v
def polytext(c):
    parts=[]
    for i,a in reversed(list(enumerate(c))):
        if not a:continue
        absolute=abs(a);term=str(absolute) if not i else ("" if absolute==1 else str(absolute)+"*")+"x"+("^"+str(i) if i!=1 else "")
        parts.append(("+" if a>0 else "-")+term)
    return "".join(parts).lstrip("+") or "0"
def real_compare(a,b):
    d={"id":a.label,"status":"HOLD","tags":[],"checks":0,"changed_values":None,"witness":None,"domain_kind":"real","before":a.predicate,"after":b.predicate,"domain_before":[str(a.lo),str(a.hi)],"domain_after":[str(b.lo),str(b.hi)]}
    if a.kind!=b.kind or (a.lo,a.hi)!=(b.lo,b.hi):
        d["tags"]=["domain or number system changed; a human must review"];return d
    tags=[]
    if a.prose!=b.prose:tags.append("prose changed; a human must read it")
    try:
        left,right=parse_predicate(a.predicate),parse_predicate(b.predicate)
        polys=[p for p,f in left+right if len(p)>1]
        p=const(1)
        # Least common multiple, not product, avoids duplicating identical/repeated roots.
        for part in polys:
            part=squarefree(part)
            ratio,r=remdiv(part,poly_gcd(p,part));assert not r
            p=monic(mul(p,ratio))
        interior=without_root(without_root(p,a.lo),a.hi)
        roots=isolate_open(interior,a.lo,a.hi) if a.lo<a.hi else []
        points={a.lo,a.hi}
        for l,r in roots:points.update((l,r))
        boundaries=[a.lo]+[x for pair in roots for x in pair]+[a.hi]
        # only gaps, not inside root intervals
        for i in range(0,len(boundaries)-1,2):
            l,r=boundaries[i:i+2]
            if l<r:points.add((l+r)/2)
        def truth(pred,signer):return all(f(signer(p),0) for p,f in pred)
        differences=[]
        for x in sorted(points,key=lambda x:(x.denominator,abs(x),x<0)):
            lv=truth(left,lambda p:sign(evalp(p,x)));rv=truth(right,lambda p:sign(evalp(p,x)))
            if lv!=rv:differences.append({"x":str(x),"kind":"rational","before":lv,"after":rv})
        root_certs=[]
        for l,r in roots:
            lv=truth(left,lambda p:sign_at_root(p,interior,l,r));rv=truth(right,lambda p:sign_at_root(p,interior,l,r))
            c={"isolation":[str(l),str(r)],"root_count":1,"before":lv,"after":rv}
            if lv!=rv:
                options=[q for q in polys if len(poly_gcd(q,interior))>1 and count(sturm(poly_gcd(q,interior)),l,r)]
                chosen=min(options,key=lambda z:(len(z),sum(abs(w) for w in int_coeff(z)))) if options else interior
                q=poly_gcd(interior,chosen);coeff=int_coeff(q)
                w={"x":f"the unique root of {polytext(coeff)} = 0 in ({l}, {r})","kind":"algebraic","root_coefficients_ascending":coeff,"isolating_interval":[str(l),str(r)],"before":lv,"after":rv}
                differences.append(w);c["witness"]=w
            root_certs.append(c)
        if differences:tags.append("truth value changed on the real interval")
        d.update(status="HOLD" if tags else "CLEAR",tags=tags or ["exact agreement on every real sign cell and root"],checks=len(points)+len(roots),witness=differences[0] if differences else None,witnesses=differences[:8],certificate={"method":"squarefree-LCM Sturm isolation","partition_coefficients_ascending":int_coeff(p),"rational_samples":[str(x) for x in sorted(points)],"interior_roots":root_certs,"real_interval":[str(a.lo),str(a.hi)]})
        return d
    except (RealUnsupported,ArithmeticError,RecursionError,AssertionError) as e:
        d["tags"]=tags+[str(e) or "real certificate unavailable"];return d
