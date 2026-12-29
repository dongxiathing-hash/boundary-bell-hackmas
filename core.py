"""Boundary Bell: a finite-domain math worksheet preflight. Pure, deterministic, no model or network."""
from __future__ import annotations
import ast, hashlib, json, operator as op, re, unicodedata
from dataclasses import dataclass
from fractions import Fraction
from itertools import chain

MAX_BYTES=96*1024
MAX_Q=24
MAX_DOMAIN=401
class Invalid(ValueError): pass

def digest(raw): return hashlib.sha256(raw).hexdigest()
def rank(x): return (abs(x), x < 0)
@dataclass(frozen=True)
class Card:
    label:str
    prose:str
    predicate:str
    lo:int
    hi:int
    kind:str="integers"

def parse(raw:bytes):
    if len(raw)>MAX_BYTES: raise Invalid("source exceeds 96 KiB")
    try: s=raw.decode("utf-8-sig")
    except UnicodeDecodeError: raise Invalid("source is not UTF-8") from None
    cards={}; current=None; block=[]
    def finish():
        if current is None: return
        domains=[z for z in block if z.startswith("Domain: ")]
        preds=[z[4:].strip() for z in block if z.startswith("If: ")]
        if len(domains)!=1 or len(preds)!=1 or not preds[0]: raise Invalid(f"{current}: expected exactly one Domain and If")
        m=re.fullmatch(r"Domain: integers ([-+]?\d{1,4})\s*\.\.\s*([-+]?\d{1,4})",domains[0])
        kind="integers"
        if m:
            lo,hi=map(int,m.groups())
            if lo>hi or hi-lo+1>MAX_DOMAIN: raise Invalid(f"{current}: too many or no integers")
        else:
            r=re.fullmatch(r"Domain: reals ([-+]?\d{1,5}(?:/\d{1,5})?)\s*\.\.\s*([-+]?\d{1,5}(?:/\d{1,5})?)",domains[0])
            if not r: raise Invalid(f"{current}: expected a bounded integer or real interval")
            try: lo,hi=map(Fraction,r.groups())
            except (ValueError,ZeroDivisionError): raise Invalid(f"{current}: invalid rational endpoint") from None
            if lo>hi or max(abs(lo),abs(hi))>10000 or max(lo.denominator,hi.denominator)>10000: raise Invalid(f"{current}: real endpoint exceeds bounds")
            kind="reals"
        prose=" ".join(" ".join(x.split()) for x in block if x.strip() and not x.startswith(("Domain: ","If: ")))
        if not prose: raise Invalid(f"{current}: question text missing")
        cards[current]=Card(current,prose,preds[0],lo,hi,kind)
    for line in s.splitlines():
        line=line.strip()
        if line.startswith("## "):
            finish(); key=line[3:].strip()
            if not re.fullmatch(r"[A-Za-z][\w.-]{0,31}",key,re.ASCII) or key in cards: raise Invalid("duplicate or invalid question ID")
            if len(cards)>=MAX_Q: raise Invalid("too many questions")
            current=key; block=[]
        elif current is None:
            if line: raise Invalid("material outside a question block cannot be silently ignored")
        else: block.append(line)
    finish()
    if not cards: raise Invalid("no questions")
    return cards

CMP={ast.Lt:op.lt,ast.Gt:op.gt,ast.Eq:op.eq,ast.NotEq:op.ne,ast.LtE:op.le,ast.GtE:op.ge}
OPS={ast.Add:op.add,ast.Sub:op.sub,ast.Mult:op.mul,ast.Div:op.truediv}
def compile_predicate(s):
    if len(s)>250: raise Invalid("predicate too long")
    s=unicodedata.normalize("NFKC",s).replace("−","-").replace("≤","<=").replace("≥",">=").replace("≠","!=").replace("^","**").replace("×","*")
    s=re.sub(r"(?<![=<>!])=(?!=)","==",s)
    try: t=ast.parse(s.strip(),mode="eval").body
    except (SyntaxError,RecursionError,ValueError): raise Invalid("unrecognized predicate") from None
    if sum(1 for _ in ast.walk(t))>72: raise Invalid("predicate complexity cap")
    def build(n):
        if type(n) is ast.Name and n.id=="x": return lambda x:x
        if type(n) is ast.Constant and type(n.value) is int and abs(n.value)<=10000: return lambda x:Fraction(n.value)
        if type(n) is ast.UnaryOp and type(n.op) in (ast.UAdd,ast.USub):
            a=build(n.operand); return (lambda x:a(x)) if type(n.op) is ast.UAdd else (lambda x:-a(x))
        if type(n) is ast.BinOp:
            a,b=build(n.left),build(n.right)
            if type(n.op) in OPS:
                f=OPS[type(n.op)]
                return lambda x:bounded(f(a(x),b(x)))
            if type(n.op) is ast.Pow and type(n.right) is ast.Constant and type(n.right.value) is int and 0<=n.right.value<=6:
                return lambda x:bounded(a(x)**n.right.value)
        if type(n) is ast.Call and type(n.func) is ast.Name and n.func.id=="abs" and len(n.args)==1 and not n.keywords:
            a=build(n.args[0]); return lambda x:abs(a(x))
        raise Invalid("unsupported expression; no model guesses")
    if type(t) is not ast.Compare or len(t.ops)>4 or any(type(o) not in CMP for o in t.ops): raise Invalid("expected an ordered comparison")
    fs=[build(n) for n in [t.left,*t.comparators]]; ops=[CMP[type(o)] for o in t.ops]
    def run(i):
        vals=[f(Fraction(i)) for f in fs]
        return all(o(a,b) for o,a,b in zip(ops,vals,vals[1:]))
    return run

def bounded(q):
    if q.numerator.bit_length()>256 or q.denominator.bit_length()>256: raise Invalid("number exceeds safe bound")
    return q

def check(a,b):
    d={"id":(a or b).label,"status":"CLEAR","tags":[],"checks":0,"changed_values":0,"witness":None}
    if a is None or b is None:
        d.update(status="HOLD",tags=["question added" if a is None else "question missing"]); return d
    if "reals" in (a.kind,b.kind):
        from realcheck import real_compare
        return real_compare(a,b)
    d.update(before=a.predicate, after=b.predicate, domain_before=[a.lo,a.hi],domain_after=[b.lo,b.hi])
    if a.prose!=b.prose:
        d["tags"].append("prose changed; a human must read it")
    try: left,right=compile_predicate(a.predicate),compile_predicate(b.predicate)
    except Invalid as e:
        d["tags"].append(str(e)); d["status"]="HOLD"; return d
    seq=sorted(set(chain(range(a.lo,a.hi+1),range(b.lo,b.hi+1))),key=rank)
    if (a.lo,a.hi)!=(b.lo,b.hi): d["tags"].append("declared domain changed")
    undefined=0; changes=0; differences=[]
    for x in seq:
        try:
            lv=left(x) if a.lo<=x<=a.hi else "outside domain"
            rv=right(x) if b.lo<=x<=b.hi else "outside domain"
        except (Invalid,ZeroDivisionError):
            undefined+=1; continue
        d["checks"]+=1
        if lv!=rv:
            changes+=1
            if len(differences)<8: differences.append({"x":x,"before":lv,"after":rv})
    if changes: d["tags"].append("membership or truth value changed")
    if undefined: d["tags"].append(f"undefined or unevaluable at {undefined} input(s)")
    d["changed_values"]=changes; d["witness"]=differences[0] if differences else None
    d["witnesses"]=differences
    d["status"]="HOLD" if d["tags"] else "CLEAR"
    if not d["tags"]: d["tags"]=["same truth table on the entire declared domain"]
    return d

def compare(reference,draft):
    result={"format":"boundary-bell/1","reference_sha256":digest(reference),"draft_sha256":digest(draft),"status":"HOLD","checks":0,"questions":[]}
    try:
        a,b=parse(reference),parse(draft)
    except Invalid as e:
        result["error"]=str(e); return result
    result["questions"]=[check(a.get(k),b.get(k)) for k in dict.fromkeys([*a,*b])]
    result["checks"]=sum(q["checks"] for q in result["questions"])
    result["status"]="CLEAR" if all(q["status"]=="CLEAR" for q in result["questions"]) else "HOLD"
    return result
