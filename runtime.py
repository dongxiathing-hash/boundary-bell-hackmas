"""File adapters, append-only receipts and an explicit last-printable pointer."""
import json, os, re, sqlite3, subprocess, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from core import MAX_BYTES,compare,digest

class SourceError(RuntimeError): pass
def valid_id(s):
    if not re.fullmatch("[1-9][0-9]{0,23}",str(s)): raise SourceError("expected positive numeric Box file IDs")
    return str(s)

def gateway():
    try:
        cmd=subprocess.run(["sprite-env","connectors","find","box"],capture_output=True,text=True,timeout=10,check=True)
        info=json.loads(cmd.stdout)
        if info.get("match")!="connected": raise SourceError("Box not authorized for this Sprite; check dashboard rights")
        base=info["connector"]["gateway_base_url"].rstrip("/")
        u=urllib.parse.urlsplit(base)
        if u.scheme!="http" or u.netloc!="sprite.internal" or not u.path.startswith("/v1/gateway/") or u.query or u.fragment: raise SourceError("not a Sprites 2 internal gateway URL")
        return base
    except (FileNotFoundError,subprocess.SubprocessError,KeyError,TypeError,ValueError) as e:
        raise SourceError("no usable Sprites 2 Box connector discovery response") from None

class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        parts=urllib.parse.urlsplit(newurl)
        host=parts.hostname or ""
        if parts.scheme!="https" or parts.username or parts.password or parts.port not in (None,443) or not (host=="boxcloud.com" or host.endswith(".boxcloud.com") or host=="api.box.com"):
            raise SourceError("unexpected download redirect; not followed")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def box_get(url,limit):
    # No Authorization header, providers' keys, credentials in URLs or proxy credentials.
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),SafeRedirect())
    req=urllib.request.Request(url,headers={"User-Agent":"BoundaryBell/1"},method="GET")
    try:
        with opener.open(req,timeout=15) as r:
            if getattr(r,"status",200)!=200: raise SourceError("unexpected Box response")
            data=r.read(limit+1)
            if len(data)>limit: raise SourceError("Box response exceeds the allowed size")
            return data
    except urllib.error.HTTPError as e: raise SourceError(f"Box connector returned HTTP {e.code}; no release decision") from None
    except (OSError,ValueError) as e: raise SourceError("Box unavailable; no release decision") from None

def box_pair(reference_id,draft_id,base=None,reader=box_get):
    ids=[valid_id(reference_id),valid_id(draft_id)]
    if ids[0]==ids[1]: raise SourceError("reference and draft must be distinct files")
    base=(base or gateway()).rstrip("/")
    def stamp(i):
        raw=reader(f"{base}/2.0/files/{i}?fields=id,etag,file_version",16000)
        try:
            j=json.loads(raw); et=j["etag"]; v=j["file_version"]["id"]
            if str(j["id"])!=i or et is None or not v: raise ValueError
            return (str(et),str(v))
        except (ValueError,KeyError,TypeError): raise SourceError("incomplete Box version metadata; not falling back to an unversioned check") from None
    pre=[stamp(i) for i in ids]
    payload=[reader(f"{base}/2.0/files/{i}/content",MAX_BYTES) for i in ids]
    if pre!=[stamp(i) for i in ids]: raise SourceError("Box changed during review; run again before printing")
    return payload[0],payload[1],{"source":"Box/Sprites 2","reference_file_id":ids[0],"draft_file_id":ids[1],"reference_version":pre[0][1],"draft_version":pre[1][1]}

def store_receipt(db,report,origin,draft):
    if digest(draft)!=report["draft_sha256"]: raise ValueError("draft bytes fail the report digest; not stored")
    if not re.fullmatch(r"[A-Za-z0-9:._-]{1,180}",str(origin.get("stream","primary"))): raise ValueError("invalid local stream id")
    stream=origin.get("stream","primary")
    payload=json.dumps({"report":report,"origin":origin},sort_keys=True,ensure_ascii=False,separators=(",",":"))
    receipt=digest(payload.encode())
    db.execute("PRAGMA foreign_keys=ON")
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS receipts(id TEXT PRIMARY KEY, created INTEGER, payload TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS streams(id TEXT PRIMARY KEY, latest TEXT NOT NULL REFERENCES receipts(id), last_good TEXT REFERENCES receipts(id))")
        db.execute("CREATE TABLE IF NOT EXISTS accepted_copies(digest TEXT PRIMARY KEY, data BLOB NOT NULL)")
        is_new=db.execute("INSERT OR IGNORE INTO receipts VALUES(?,?,?)",(receipt,int(time.time()),payload)).rowcount==1
        if report["status"]=="CLEAR":
            db.execute("INSERT OR IGNORE INTO accepted_copies VALUES(?,?)",(report["draft_sha256"],draft))
            db.execute("INSERT INTO streams VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET latest=excluded.latest,last_good=excluded.last_good",(stream,receipt,receipt))
        else:
            db.execute("INSERT INTO streams VALUES(?,?,NULL) ON CONFLICT(id) DO UPDATE SET latest=excluded.latest",(stream,receipt))
        last_good=db.execute("SELECT last_good FROM streams WHERE id=?",(stream,)).fetchone()[0]
    return {"receipt":receipt,"new":is_new,"last_good":last_good,"stream":stream,"status":report["status"],"checks":report["checks"]}

def local_read(path):
    with open(path,"rb") as f: data=f.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES: raise SourceError("local file exceeds 96 KiB")
    return data

def export_last(db,stream,path):
    try:
        row=db.execute("SELECT receipts.id,receipts.payload FROM streams JOIN receipts ON receipts.id=streams.last_good WHERE streams.id=?",(stream,)).fetchone()
    except sqlite3.OperationalError: raise SourceError("no accepted packet stored for the named stream") from None
    if not row: raise SourceError("no accepted packet stored for the named stream")
    sha=json.loads(row[1])["report"]["draft_sha256"]
    copy=db.execute("SELECT data FROM accepted_copies WHERE digest=?",(sha,)).fetchone()
    if not copy or digest(copy[0])!=sha: raise SourceError("accepted copy missing or inconsistent; no export")
    # Exclusive creation avoids overwriting a teacher's current work.
    with open(path,"xb",opener=lambda p,flags:os.open(p,flags,0o600)) as f: f.write(copy[0])
    return {"event":"RECOVERED","receipt":row[0],"sha256":sha,"bytes":len(copy[0])}
