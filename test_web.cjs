// Exercise the exact script embedded in the generated offline document.
// This verifies decisions/click wiring, not browser CSS layout.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync(process.argv[2]||"demo/preview.html","utf8");
const json=html.match(/<script id="records" type="application\/json">([\s\S]*?)<\/script>/)[1];
const src=html.match(/<script>([\s\S]*?)<\/script><\/html>/)[1];
let pre={textContent:""},area={innerHTML:"",querySelector:()=>pre},nav={children:[],append(x){this.children.push(x)}};
let doc={getElementById:()=>({textContent:json}),querySelector:s=>s==="#nav"?nav:area,createElement:()=>({dataset:{},setAttribute(k,v){this[k]=v}})};
vm.runInNewContext(src,{document:doc});
let expected={boundary:["HOLD FOR REVIEW","At x = 3"],rewrite:["CLEAR TO PRINT","All answers agree"],domain:["HOLD FOR REVIEW","At x = 7"],prose:["HOLD FOR REVIEW","human must read"],missing:["HOLD FOR REVIEW","question missing"],irrational:["HOLD FOR REVIEW","unique root of"],realrewrite:["CLEAR TO PRINT","exact sign cell and root"]};
assert.equal(nav.children.length,7);
for(const b of nav.children){
 b.onclick();let [status,why]=expected[b.dataset.key];assert(area.innerHTML.includes(status));assert(area.innerHTML.includes(why));assert.equal(b["aria-pressed"],"true");
 assert.equal(nav.children.filter(e=>e["aria-pressed"]==="true").length,1);assert.equal(JSON.parse(pre.textContent).status,status.startsWith("HOLD")?"HOLD":"CLEAR");
}
console.log("Passed: 7 scenario controls, decisions, witnesses, raw JSON and active state (DOM-contract test, not native browser rendering).");
