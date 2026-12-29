"""Public-facing projection: built-in synthetic fixtures ONLY, never uses a live Box file."""
import html, json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from core import compare
from scenes import REFERENCE,CASES,REAL_CASES,pair_for

def records():
    out={}
    for k in (*CASES,*REAL_CASES):
        a,b,title,sub=pair_for(k);out[k]={"title":title,"sub":sub,"result":compare(a,b)}
    return out
def page():
    dataset=json.dumps(records(),ensure_ascii=True,separators=(",",":")).replace("<","\\u003c")
    initial=records()["boundary"]["result"]["questions"][0]
    w=initial["witness"]
    fallback=("<p><strong>HOLD FOR REVIEW.</strong> The reference uses "+html.escape(initial["before"])+" and the draft uses "+html.escape(initial["after"])+". For x = "+str(w["x"])+", the first is false and the second true. Enable JavaScript for all seven interactive cases.</p>")
    return TEMPLATE.replace("__DATA__",dataset).replace("__FALLBACK__",fallback)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path=self.path.split("?")[0]
        if path in ("/","/index.html"):
            body=page().encode(); mime="text/html; charset=utf-8"
        elif path.startswith("/receipt/") and path[9:] in (*CASES,*REAL_CASES):
            body=json.dumps(records()[path[9:]]["result"],ensure_ascii=False,indent=2).encode();mime="application/json; charset=utf-8"
        elif path=="/health": body=b"ok\n";mime="text/plain; charset=utf-8"
        else: self.send_error(404);return
        self.send_response(200);self.send_header("Content-Type",mime); self.send_header("Content-Length",str(len(body))); self.send_header("X-Content-Type-Options","nosniff");self.send_header("Referrer-Policy","no-referrer");self.end_headers();self.wfile.write(body)
    def log_message(self,*args): pass
def serve(host,port): ThreadingHTTPServer((host,port),Handler).serve_forever()

TEMPLATE="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>Boundary Bell · Print desk</title>
<style>
*{box-sizing:border-box}body{background:#f4f0e4;color:#1c2921;margin:0;font:16px/1.55 system-ui,sans-serif}body:before{content:"";display:block;height:9px;background:repeating-linear-gradient(135deg,#195e48 0 15px,#f4f0e4 15px 24px,#c8553a 24px 39px,#f4f0e4 39px 48px)}main{max-width:900px;margin:auto;padding:30px 22px 60px}header{display:flex;align-items:center;gap:14px;color:#20533f;border-bottom:1px solid #bfbfaf;padding-bottom:17px}.seal{border-radius:50%;width:40px;height:40px;display:grid;place-content:center;background:#185640;color:#fff;font:bold 19px Georgia}h1,h2,p{margin:0}.small,.mono,button,code{font:600 .78rem/1.4 ui-monospace,monospace;letter-spacing:.02em}.small{text-transform:uppercase;color:#515c51}.hero{padding:28px 0}h1{font:normal clamp(39px,8vw,75px)/.98 Georgia,serif;letter-spacing:-.05em;margin:0 0 12px}.intro{font-size:17px;max-width:610px;color:#3d493e}.scenarios{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 22px}button{background:#fffcf2;border:1px solid #aaa997;padding:9px 11px;border-radius:5px;cursor:pointer;color:inherit}button[aria-pressed=true]{background:#1e5441;border-color:#1e5441;color:white}button:focus-visible{outline:3px solid #a44a25;outline-offset:2px}.folder{background:#fffdf6;border:1px solid #bcb9a9;border-radius:8px;padding:clamp(14px,4vw,28px);box-shadow:4px 5px 0 #e2ddc8}.top{display:flex;align-items:flex-start;justify-content:space-between;gap:10px}.top h2{font:normal clamp(28px,5vw,43px)/1.05 Georgia;letter-spacing:-.035em;margin-top:6px}.stamp{font:800 .8rem ui-monospace,monospace;white-space:nowrap;letter-spacing:.06em;padding:5px 10px;border:1px solid #ad402d;color:#8a261c;border-radius:4px}.stamp.ok{border-color:#326e4f;color:#175438}.sub{margin:8px 0 18px;color:#485149}.expr{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:14px}.tile{border:1px solid #d8d3be;background:#f6f3e8;padding:12px;border-radius:6px;overflow-wrap:anywhere}.tile code{display:block;font-size:1.06rem;margin-top:5px;color:#142f26}.why{padding:14px 16px;background:#f8e8df;border-left:4px solid #b14d2e;margin-top:14px}.why.ok{background:#e6efdf;border-color:#3a724f}.why p{margin-top:3px}.ledger{margin-top:24px}.row{display:flex;align-items:baseline;justify-content:space-between;gap:12px;border-top:1px solid #d7d4c7;padding:7px 0;font-size:.9rem}.row span:last-child{text-align:right;color:#4e564b}.foot{font-size:.8rem;color:#52594b;margin-top:13px}.meta{margin:13px 0 0;overflow-wrap:anywhere;color:#485449}details{margin-top:17px}summary{cursor:pointer;color:#205a45}pre{max-height:220px;overflow:auto;background:#edebde;border-radius:6px;padding:12px;font:12px/1.4 monospace}a{color:#1a5742}@media(max-width:480px){main{padding:20px 14px 38px}.top{display:block}.stamp{display:inline-block;margin-top:8px}.expr{grid-template-columns:1fr}}
</style><main><header><div class="seal" aria-hidden="true">±</div><div><strong>Boundary Bell</strong><div class="small">personal worksheet print desk</div></div></header>
<section class="hero"><h1>Catch the one<br>wrong stroke.</h1><p class="intro">An agent that reads my worksheet revisions and finds a concrete witness that proves two versions no longer ask the same question.</p></section>
<div class="small">Replay an original synthetic packet</div><nav class="scenarios" id="nav" aria-label="Select a scenario"></nav>
<article class="folder" id="result" aria-live="polite"><noscript>__FALLBACK__</noscript></article>
<p class="foot">This replay uses fictional exercises only. The public endpoint cannot read your documents. The private worker is designed for a Fly Sprite connector (Box or GitHub); checking the math needs no model, third-party API key or inference budget.</p></main>
<script id="records" type="application/json">__DATA__</script><script>
const DB=JSON.parse(document.getElementById("records").textContent),nav=document.querySelector("#nav"),area=document.querySelector("#result");
const esc=x=>String(x).replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));const val=x=>x===true?"true":x===false?"false":String(x);
Object.entries(DB).forEach(([k,c])=>{let b=document.createElement("button");b.textContent=c.title;b.dataset.key=k;b.onclick=()=>select(k);nav.append(b)});
function select(k){let c=DB[k],r=c.result,ok=r.status==="CLEAR";for(const b of nav.children)b.setAttribute("aria-pressed",String(b.dataset.key===k));
let q=r.questions.find(v=>v.status==="HOLD")||r.questions.find(v=>v.before!==v.after)||r.questions[0],w=q.witness, explain=w?"At x = "+w.x+", the reference says "+val(w.before)+"; the draft says "+val(w.after)+".":(ok?(q.domain_kind==="real"?"All answers agree on every exact sign cell and root in the declared real interval. This proves equivalence on the interval, not outside it.":"All answers agree at every integer in each stated interval. This does not prove equality outside those intervals."):q.tags.join("; ")+". No mathematical equivalence is being guessed.");
let tile=(tag,text)=>'<div class="tile"><div class="small">'+tag+'</div><code>'+esc(text)+'</code></div>';
area.innerHTML='<div class="top"><div><div class="small">Decision receipt / synthetic</div><h2>'+esc(c.title)+'</h2></div><div class="stamp '+(ok?"ok":"")+'">'+(ok?"CLEAR TO PRINT":"HOLD FOR REVIEW")+'</div></div><p class="sub">'+esc(c.sub)+'</p><div class="small">Question in focus · '+esc(q.id)+'</div><div class="expr">'+tile("Reference",q.before||"(see original packet)")+tile("Draft",q.after||"(not in draft)")+'</div><div class="why '+(ok?"ok":"")+'"><strong>'+(w?"A number, not a hunch":ok?"A complete finite check":"No silent pass")+'</strong><p>'+esc(explain)+'</p></div><div class="ledger"><div class="small">Agent work log</div>'+r.questions.map(v=>'<div class="row"><b>'+esc(v.id)+'</b><span>'+esc(v.status+" · "+v.checks+" values checked")+'</span></div>').join("")+'</div><div class="meta mono">'+r.checks+' checked inputs / root cells across '+r.questions.length+' question pairs · SHA-256 '+esc(r.draft_sha256.slice(0,12))+'…</div><details><summary>Open full machine-checkable receipt</summary><pre></pre></details>';
if(q.certificate){let proof=document.createElement("div");proof.className="foot";proof.textContent="Exact certificate: "+q.certificate.interior_roots.length+" isolated interior roots; "+q.certificate.rational_samples.length+" rational representatives (including endpoints). A comparison can only change at a root."; const pre=area.querySelector("pre");if(pre&&pre.parentNode)pre.parentNode.insertBefore(proof,pre);}
area.querySelector("pre").textContent=JSON.stringify(r,null,2)}select("boundary");
</script></html>"""
