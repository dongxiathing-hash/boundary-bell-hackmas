"""A synthetic classroom print rehearsal: prove the worksheet and its sandbox separately.

On a Fly Sprite this command uses a genuine read-only Machines connection. It does
not create or start an app or a Machine, transmit a worksheet, or authorize printing.
The rehearsal accepts only an empty *visible* Apps snapshot. A scoped token or a
concurrent deployment can hide production; the gate never permits a real print.
"""
from __future__ import annotations
import argparse, datetime, json, re, subprocess, sys, urllib.error, urllib.parse, urllib.request
from core import compare
from scenes import CASES, REAL_CASES, pair_for

class Unavailable(Exception): pass
SLUG=re.compile(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z')
ROUTE=re.compile(r'/v1/gateway/[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_-]+)*\Z')
LIMIT=65536
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw): raise Unavailable('unexpected redirect')

def decode(raw):
    def unique(pairs):
        out={}
        for key,val in pairs:
            if key in out: raise Unavailable('duplicate JSON key')
            out[key]=val
        return out
    if not isinstance(raw,bytes) or len(raw)>LIMIT: raise Unavailable('unexpected response size')
    try: return json.loads(raw,object_pairs_hook=unique)
    except (ValueError,TypeError,UnicodeError,RecursionError): raise Unavailable('invalid JSON') from None

def gateway(discovery):
    if not isinstance(discovery,dict) or discovery.get('match')!='connected':raise Unavailable('connector not granted')
    c=discovery.get('connector')
    if not isinstance(c,dict): raise Unavailable('connector description missing')
    base=c.get('gateway_base_url')
    if not isinstance(base,str): raise Unavailable('gateway missing')
    p=urllib.parse.urlsplit(base)
    if p.scheme!='http' or p.netloc!='sprite.internal' or not ROUTE.fullmatch(p.path.rstrip('/')) or p.query or p.fragment:
        raise Unavailable('unexpected internal gateway')
    return base.rstrip('/')

def discover():
    try: p=subprocess.run(['sprite-env','connectors','find','api.machines.dev'],capture_output=True,timeout=8,check=True)
    except (OSError,subprocess.SubprocessError): raise Unavailable('could not discover the Machines connector') from None
    return decode(p.stdout)

def get_json(url):
    req=urllib.request.Request(url,method='GET',headers={'Accept':'application/json','User-Agent':'BoundaryBell/Rehearsal-1'})
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    try:
        with op.open(req,timeout=12) as resp:
            if resp.status!=200:raise Unavailable('Machines inventory unavailable')
            return decode(resp.read(LIMIT+1))
    except (OSError,urllib.error.URLError,TimeoutError):raise Unavailable('Machines inventory unavailable') from None

def fleet_gate(payload):
    if not isinstance(payload,dict):raise Unavailable('inventory is not an object')
    apps,total=payload.get('apps'),payload.get('total_apps')
    if type(total) is not int or total<0 or not isinstance(apps,list) or len(apps)>1 or len(apps)>total:
        raise Unavailable('invalid inventory counts')
    if total==0:
        if payload.get('next_cursor') not in ('',None):raise Unavailable('incomplete inventory')
        return 'EMPTY_VIEW'
    # The endpoint was queried with limit=1. Any positive count is enough to
    # stop the rehearsal. Never inspect or record other application details.
    if not apps: raise Unavailable('contradictory inventory')
    return 'APP_VISIBLE'

def release(org,scene,probe=None):
    if not SLUG.fullmatch(org):raise ValueError('invalid organization slug')
    ref,draft,_,_=pair_for(scene)
    math=compare(ref,draft)
    now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    out={'schema':'boundary-bell/rehearsal-v2','observed_at_utc':now,'source':'synthetic worksheet',
         'scene':scene,'worksheet':math['status'],'draft_sha256':math['draft_sha256'],
         'probe':'injected fixture' if probe is not None else 'Fly Machines GET through Sprites',
         'policy':'no apps visible to this scoped connector in the queried organization snapshot',
         'observation_limit':'May omit apps outside token scope or newly created apps; not a production safety guarantee.','external_mutations':0,
         'prints_or_sends_documents':False}
    try:
        if probe is not None: body=probe(org)
        else: body=get_json(gateway(discover())+'/v1/apps?'+urllib.parse.urlencode({'org_slug':org,'limit':1}))
        out['sandbox']=fleet_gate(body)
    except (Unavailable,ValueError) as e:
        out.update(sandbox='UNKNOWN',disposition='NO_DECISION',reason=str(e));return out,3
    if out['sandbox']!='EMPTY_VIEW':out.update(disposition='HOLD',reason='An app is visible through this connector; do not rehearse here.');return out,2
    if math['status']!='CLEAR':out.update(disposition='HOLD',reason='The worksheet did not pass the math gate.',questions=math['questions']);return out,2
    out.update(disposition='REHEARSAL_READY',reason='Worksheet cleared; this connector returned no visible apps. Synthetic rehearsal only; never authorizes a real print.');return out,0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--org',required=True);p.add_argument('--scene',choices=(*CASES,*REAL_CASES),required=True)
    a=p.parse_args();out,code=release(a.org,a.scene);print(json.dumps(out,ensure_ascii=False,indent=2));return code
if __name__=='__main__':sys.exit(main())
