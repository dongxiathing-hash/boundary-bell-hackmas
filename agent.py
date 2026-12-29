#!/usr/bin/env python3
import argparse, json, os, sqlite3, sys, time, re
from pathlib import Path
from core import compare,digest
from runtime import box_pair,local_read,store_receipt,export_last,SourceError,valid_id
from scenes import REFERENCE,CASES,REAL_CASES,pair_for
from web import page,serve

def main(argv=None):
    root=argparse.ArgumentParser(description="Boundary Bell • auditable exact worksheet preflight")
    subs=root.add_subparsers(dest="action",required=True)
    dem=subs.add_parser("demo");dem.add_argument("scene",choices=(*CASES,*REAL_CASES),nargs="?",default="boundary")
    exp=subs.add_parser("export");exp.add_argument("output")
    fil=subs.add_parser("local");fil.add_argument("reference");fil.add_argument("draft");fil.add_argument("--db",default="boundary.sqlite");fil.add_argument("--stream",default="local-packet")
    for typ in ("box","watch"):
        box=subs.add_parser(typ);box.add_argument("reference_id");box.add_argument("draft_id");box.add_argument("--db",default="boundary.sqlite");box.add_argument("--trusted-sha256",help="trusted teacher reference SHA-256")
        if typ=="watch":
            box.add_argument("--interval",type=int,default=300);box.add_argument("--cycles",type=int,default=1,help="default 1; specify desired bounded run")
    recover=subs.add_parser("recover");recover.add_argument("stream");recover.add_argument("output");recover.add_argument("--db",default="boundary.sqlite")
    web=subs.add_parser("serve-demo");web.add_argument("--bind",default="127.0.0.1");web.add_argument("--port",type=int,default=8080)
    a=root.parse_args(argv)
    if a.action=="demo":
        ref,draft,_,_=pair_for(a.scene); print(json.dumps(compare(ref,draft),indent=2));return 0
    if a.action=="export":
        Path(a.output).write_text(page(),encoding="utf8");return 0
    if a.action=="serve-demo": serve(a.bind,a.port);return 0
    if a.action=="watch" and not (30<=a.interval<=3600 and 1<=a.cycles<=2880): root.error("use 30..3600 seconds, 1..2880 cycles")
    if a.action in ("box","watch") and a.trusted_sha256 and not re.fullmatch(r"[a-fA-F0-9]{64}",a.trusted_sha256):root.error("expected SHA-256 of trusted reference")
    if a.action=="watch" and a.cycles>1 and not a.trusted_sha256:root.error("automated watch requires reference SHA-256 pin")
    os.umask(0o077)  # new local database/journal/snapshot output is owner-readable only
    db=sqlite3.connect(a.db)
    try:
        if a.action=="recover":
            try: print(json.dumps(export_last(db,a.stream,a.output))); return 0
            except (SourceError,OSError,ValueError,sqlite3.Error) as e:
                print(json.dumps({"event":"NO_EXPORT","reason":str(e)}),file=sys.stderr); return 3
        cycles=a.cycles if a.action=="watch" else 1
        for i in range(cycles):
            try:
                if a.action=="local":
                    ref,draft=local_read(a.reference),local_read(a.draft)
                    origin={"source":"local","stream":a.stream}
                else:
                    ref,draft,origin=box_pair(a.reference_id,a.draft_id)
                    if a.trusted_sha256 and digest(ref)!=a.trusted_sha256.lower():
                        raise SourceError("trusted reference changed; no release decision")
                    origin["stream"]="box:"+valid_id(a.reference_id)+":"+valid_id(a.draft_id)+(":"+a.trusted_sha256.lower() if a.trusted_sha256 else "")
                    origin["explicit_reference_anchor"]=bool(a.trusted_sha256)
                report=compare(ref,draft); trace=store_receipt(db,report,origin,draft)
                print(json.dumps({"event":"CHECKED","decision":trace,"questions":report["questions"],"error":report.get("error")},ensure_ascii=False),flush=True)
                result=0 if report["status"]=="CLEAR" else 2
            except (SourceError,OSError,ValueError,sqlite3.Error) as e:
                print(json.dumps({"event":"NO_DECISION","reason":str(e),"release_updated":False},ensure_ascii=False),file=sys.stderr,flush=True)
                result=3
            if i+1<cycles: time.sleep(a.interval)
        return result
    finally: db.close()
if __name__=="__main__": raise SystemExit(main())
