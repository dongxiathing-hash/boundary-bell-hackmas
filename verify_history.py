"""Reproduce CLEAR -> HOLD -> recover on real, immutable revisions of the SAME draft.
Local: git fetch origin demo-restore-boundary && python verify_history.py
In a legitimately connected Fly Sprite: python verify_history.py --live
No tokens, account secrets, private data, repository edits, or user-supplied paths."""
import argparse,datetime,hashlib,json,sqlite3,subprocess,tempfile
from pathlib import Path
from core import compare
from github_check import pair
from runtime import export_last,store_receipt
REPO='dongxiathing-hash/boundary-bell-hackmas'
TEACHER='0bfcea75e8fb83dfab0a68c7243c12c10fb646cc'
BASE='c721452b14d6c092812474bdd4140c140de4e3c8'
CAND='cf482235e2eee62cbd3b337260aa13b1231c42a9'
REF='examples/reference.md';DRAFT='examples/draft-rewrite.md'
def public_rev(commit):
 def read(pin,path):
  return subprocess.check_output(['git','cat-file','blob',pin+':'+path])
 stream='github:'+hashlib.sha256(('\n'.join([REPO,REF,DRAFT,TEACHER])).encode()).hexdigest()[:32]
 return read(TEACHER,REF),read(commit,DRAFT),{'source':'anonymous public Git objects; not a Fly receipt','reference_commit':TEACHER,'commit':commit,'repository':REPO,'stream':stream,'explicit_reference_anchor':True}
def run(live=False):
 read=(lambda c:pair(REPO,c,REF,DRAFT,trusted_commit=TEACHER)) if live else public_rev
 oldref,old,first_origin=read(BASE);newref,new,second_origin=read(CAND)
 if oldref!=newref or first_origin['stream']!=second_origin['stream']:raise ValueError('Reference or stream mismatch.')
 if old.count(b'If: x^2 < 9')!=1 or old.replace(b'If: x^2 < 9',b'If: x^2 <= 9')!=new:raise ValueError('This demonstration requires exactly one inserted equality sign.')
 before=compare(oldref,old);after=compare(newref,new)
 found=[q['witness'] for q in after['questions'] if q.get('witness')]
 if before['status']!='CLEAR' or after['status']!='HOLD' or {'x':3,'before':False,'after':True} not in found:raise ValueError('Unexpected verdict.')
 with tempfile.TemporaryDirectory(prefix='boundary-recover-') as d:
  with sqlite3.connect(Path(d)/'private.sqlite') as db:
   a=store_receipt(db,before,first_origin,old)
   b=store_receipt(db,after,second_origin,new)
   dest=Path(d)/'approved.md';r=export_last(db,b['stream'],dest)
   if a['receipt']==b['receipt'] or b['last_good']!=a['receipt'] or r['receipt']!=a['receipt'] or dest.read_bytes()!=old or dest.read_bytes()==new:raise ValueError('Did not recover the last accepted bytes.')
   # A second identical observation must not create a second release.
   duplicate=store_receipt(db,after,second_origin,new)
   if duplicate['new'] or duplicate['receipt']!=b['receipt'] or duplicate['last_good']!=a['receipt']:raise ValueError('Duplicate update changed the ledger.')
 return {'mode':'fly-sprite-github-connector' if live else 'anonymous-public-git-replay-not-fly','run_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
   'repository':REPO,'same_draft_path':DRAFT,'teacher_reference_commit':TEACHER,'accepted_commit':BASE,'rejected_commit':CAND,
   'single_change':'inserted one equality sign','first_verdict':before['status'],'second_verdict':after['status'],
   'counterexample':found[0],'approved_bytes':len(old),'proposed_bytes':len(new),'approved_sha256':before['draft_sha256'],'proposed_sha256':after['draft_sha256'],
   'restored_sha256':r['sha256'],'restored_equals_first_approved_bytes':True,'restored_is_rejected_proposal':False,'duplicate_hold_deduplicated':True}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--live',action='store_true');a=p.parse_args();print(json.dumps(run(a.live),indent=2))
