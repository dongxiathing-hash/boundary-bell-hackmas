"""Make the deterministic library-only bridge for an already-authorized contest Sprite (no upload)."""
import pathlib,zipfile,hashlib,subprocess,sys,os,io,json,tempfile,shutil
D=pathlib.Path(__file__).resolve().parent;digest=lambda x:hashlib.sha256(x).hexdigest(); files={f:(D/f).read_bytes() for f in ['core.py','realcheck.py','scenes.py','rehearse_print.py']};files['__main__.py']=b'from rehearse_print import main\nraise SystemExit(main())\n'
def zipbytes(d):
 o=io.BytesIO()
 with zipfile.ZipFile(o,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for n,b in sorted(d.items()):
   zi=zipfile.ZipInfo(n,(2026,12,31,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o100644<<16;z.writestr(zi,b)
 return o.getvalue()
packed=zipbytes(files);assert packed==zipbytes(files); dest=D/'boundary-bell-rehearsal.pyz';dest.write_bytes(packed)
with tempfile.TemporaryDirectory() as td:
 cmd=[sys.executable,'-I',str(dest),'--org','offline-test','--scene','rewrite'];p=subprocess.run(cmd,cwd=td,text=True,capture_output=True);obj=json.loads(p.stdout);assert p.returncode==3 and obj['disposition']=='NO_DECISION'
 fixture='''import sys;sys.path.insert(0,sys.argv[1]);from rehearse_print import release;from scenes import CASES,REAL_CASES
for s in [*CASES,*REAL_CASES]:
 for n in [0,1]:
  o,c=release('test',s,lambda _:{'apps':[{}]*n,'total_apps':n});assert c==(0 if n==0 and s in ('realrewrite','rewrite') else 2)
print('14/14 explicitly injected synthetic fixtures validated, no remote API')'''
 q=subprocess.run([sys.executable,'-I','-c',fixture,str(dest)],cwd=td,capture_output=True,text=True);assert q.returncode==0,q.stderr
 tests=subprocess.run([sys.executable,'-m','unittest','discover','-p','test*.py','-q'],cwd=D,text=True,capture_output=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'});assert tests.returncode==0 and 'Ran 42 tests' in tests.stderr
 proof=json.dumps({'pyz_sha256':digest(packed),'reproducible_byte_for_byte':True,'verified_tests':tests.stderr.strip(),'packed_probe_negative_actual':obj,'packed_synthetic_matrix':q.stdout.strip(),'this_build_used_a_live_service':False,'separate_live_observations':'sprite-rehearsal-results.json','external_writes':0,'usage':'On the competition Sprite with its already-configured official RO Machines connector: python3 boundary-bell-rehearsal.pyz --org YOUR_CONTEST_ORG --scene realrewrite. Do not publish simulated or unknown as live.'},indent=2).encode()
 src={k:files[k] for k in files if k!='__main__.py'}
 for k in ['test_rehearse_print.py','build_rehearsal.py','FLY-REHEARSAL.md']:src[k]=(D/k).read_bytes()
 src['verification.json']=proof;src['boundary-bell-rehearsal.pyz']=packed;src['SHA256SUMS']=''.join(f'{digest(b)}  {n}\n' for n,b in sorted(src.items())).encode();out=D/'boundary-bell-rehearsal-source.zip';out.write_bytes(zipbytes(src));print(out,len(out.read_bytes()),digest(out.read_bytes()),'pyz',len(packed),digest(packed));print(q.stdout.strip());
