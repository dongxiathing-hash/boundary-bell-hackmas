"""Optional GitHub connector path. Three GETs, no provider credential or Box requirement.
Usage: python3 github_check.py OWNER/REPO --ref main --reference examples/reference.md --draft examples/draft-boundary.md --db /private/packet.sqlite
"""
from __future__ import annotations
import argparse,base64,binascii,hashlib,json,os,re,sqlite3,subprocess,sys,time,urllib.parse
from core import compare,MAX_BYTES
from runtime import box_get,store_receipt,SourceError
def checked_path(s):
    parts=s.split("/")
    if not 0<len(s)<=260 or not all(p not in (".","..") and re.fullmatch(r"[a-zA-Z0-9_.-]+",p) for p in parts): raise SourceError("invalid known repository path")
    return s

def resolve_gateway():
    try:
        p=subprocess.run(["sprite-env","connectors","find","github"],capture_output=True,text=True,timeout=10,check=True)
        j=json.loads(p.stdout)
        if j.get("match")!="connected": raise SourceError("GitHub connector is not granted to this Sprite")
        base=j["connector"]["gateway_base_url"].rstrip("/"); u=urllib.parse.urlsplit(base)
        if u.scheme!="http" or u.netloc!="sprite.internal" or not u.path.startswith("/v1/gateway/") or u.query or u.fragment:raise SourceError("invalid Sprites 2 connector gateway")
        return base
    except (ValueError,KeyError,TypeError,FileNotFoundError,subprocess.SubprocessError):raise SourceError("could not discover GitHub from this Sprite") from None

def pair(repo,ref,reference,draft,base=None,reader=None,trusted_commit=None):
    if trusted_commit is not None and not re.fullmatch(r"[a-fA-F0-9]{40}",trusted_commit): raise SourceError("trusted reference needs a full immutable commit ID")
    if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,100}/[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,100}",repo): raise SourceError("use a public test repository in OWNER/REPO format")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_./-]{0,95}",ref) or ".." in ref: raise SourceError("unsupported branch/tag/commit name")
    reference,draft=checked_path(reference),checked_path(draft)
    if reference==draft: raise SourceError("two distinct source paths are required")
    root=(base or resolve_gateway())+"/repos/"+repo
    download=reader or box_get
    def read(url,lim):
        try: return json.loads(download(url,lim))
        except (ValueError,TypeError): raise SourceError("invalid GitHub response") from None
        except SourceError as e: raise SourceError("GitHub connector request failed; no new decision") from None
    # A branch could move between two ordinary path reads. Pin a commit once, then read both immutable blobs.
    # The git/ref endpoint returns a small response, unlike GET commits/{sha} with a diff.
    if re.fullmatch(r"[a-fA-F0-9]{40}",ref): commit=ref.lower()
    else:
        branch=read(root+"/git/ref/heads/"+urllib.parse.quote(ref,safe="/"),90000)
        try: commit=branch["object"]["sha"].lower(); kind=branch["object"]["type"]
        except (KeyError,TypeError,AttributeError): raise SourceError("branch does not identify a commit") from None
        if kind!="commit" or not re.fullmatch(r"[a-f0-9]{40}",commit): raise SourceError("unexpected branch response")
    reference_commit=trusted_commit.lower() if trusted_commit is not None else commit
    def one(path,pin):
        j=read(root+"/contents/"+path+"?ref="+pin,2*MAX_BYTES+20000)
        try:
            if j["type"]!="file" or j["path"]!=path or j["encoding"]!="base64" or j["size"]>MAX_BYTES:raise ValueError
            enc="".join(j["content"].split()); b=base64.b64decode(enc,validate=True)
            if len(b)!=j["size"] or len(b)>MAX_BYTES: raise ValueError
            return b
        except (ValueError,KeyError,TypeError,binascii.Error,AttributeError):raise SourceError("unsupported or incomplete GitHub text file") from None
    anchor=("\n"+reference_commit) if trusted_commit is not None else ""
    stream="github:"+hashlib.sha256((repo+"\n"+reference+"\n"+draft+anchor).encode()).hexdigest()[:32]
    return one(reference,reference_commit),one(draft,commit),{"source":"GitHub/Sprites 2","repository":repo,"commit":commit,"reference_commit":reference_commit,"stream":stream,"explicit_reference_anchor":trusted_commit is not None}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo");p.add_argument("--ref",default="main",help="branch name or immutable 40-character commit")
    p.add_argument("--reference",default="examples/reference.md");p.add_argument("--draft",default="examples/draft-boundary.md");p.add_argument("--db",default="boundary.sqlite")
    p.add_argument("--trusted-commit",help="full, immutable reference commit SHA")
    p.add_argument("--cycles",type=int,default=1);p.add_argument("--interval",type=int,default=300)
    a=p.parse_args()
    if not (1<=a.cycles<=96 and 30<=a.interval<=3600):p.error("cycles 1..96; interval 30..3600 sec")
    if a.cycles>1 and not a.trusted_commit:p.error("automated watch requires explicit immutable teacher reference commit")
    os.umask(0o077)
    last_commit=None;result=3
    for i in range(a.cycles):
        try:
            original,draft,origin=pair(a.repo,a.ref,a.reference,a.draft,trusted_commit=a.trusted_commit)
            if origin["commit"]!=last_commit:
                r=compare(original,draft)
                with sqlite3.connect(a.db) as db: receipt=store_receipt(db,r,origin,draft)
                print(json.dumps({"event":"CHECKED","origin":origin,"decision":receipt,"questions":r["questions"]},ensure_ascii=False),flush=True)
                result=0 if r["status"]=="CLEAR" else 2
                last_commit=origin["commit"]
        except (SourceError,OSError,ValueError,sqlite3.Error) as e:
            print(json.dumps({"event":"NO_DECISION","reason":str(e)},ensure_ascii=False),file=sys.stderr,flush=True);result=3;last_commit=None
        if i+1<a.cycles:time.sleep(a.interval)
    return result
if __name__=="__main__": raise SystemExit(main())
