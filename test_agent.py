import ast, contextlib, io, json, os, random, sqlite3, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from core import compare,compile_predicate,Invalid,parse
from scenes import REFERENCE,CASES,card,variant,A,B,C
from runtime import box_pair,store_receipt,SourceError,gateway,SafeRedirect
from agent import main
from web import page,records

class TestMath(unittest.TestCase):
    def test_one_stroke_minimal(self):
        r=compare(REFERENCE,CASES["boundary"][2]); q=r["questions"][0]
        self.assertEqual((r["status"],r["checks"],q["changed_values"]),("HOLD",33,2))
        self.assertEqual(q["witness"],{"x":3,"before":False,"after":True})
        self.assertEqual([z["x"] for z in q["witnesses"]],[3,-3])
    def test_rewrite(self):
        r=compare(REFERENCE,CASES["rewrite"][2]); self.assertEqual(r["status"],"CLEAR")
    def test_domain_even_when_value_false(self):
        q=compare(REFERENCE,CASES["domain"][2])["questions"][0]
        self.assertEqual((q["witness"]["x"],q["witness"]["before"],q["witness"]["after"]),(7,"outside domain",False))
    def test_prose_without_fake_math(self):
        q=compare(REFERENCE,CASES["prose"][2])["questions"][0]; self.assertEqual(q["status"],"HOLD");self.assertIsNone(q["witness"])
    def test_missing_and_new_question(self):
        q=compare(REFERENCE,CASES["missing"][2])["questions"][2]; self.assertEqual(q["tags"],["question missing"])
        r=compare(CASES["missing"][2],REFERENCE); self.assertIn("question added",r["questions"][2]["tags"])
    def test_unsupported_or_undefined_holds(self):
        for expr in ["1/x < 3","sin(x) < 3","x["]:
            q=compare(REFERENCE,variant(a=A.replace("x^2 < 9",expr)))["questions"][0]
            self.assertEqual(q["status"],"HOLD")
    def test_protected_syntax_and_cost_bounds(self):
        for expr in ["x.foo < 1","sum([1,2]) < x","x ** 9999 == 2","True == 1","'1' == 1","(lambda: 1)() == 1"]:
            with self.subTest(expr=expr),self.assertRaises(Invalid): compile_predicate(expr)
        q=compile_predicate("((((x^6)^6)^6)^6) = 1")
        with self.assertRaises(Invalid): q(1234)
    def test_utf8_and_operators(self):
        q=compile_predicate("−2 ≤ x ≤ 2");self.assertTrue(q(-2));self.assertFalse(q(3))
        f=compile_predicate("x / 3 = 1 / 3");self.assertTrue(f(1));self.assertFalse(f(0))
    def test_bad_packet(self):
        for raw in [b"",b"orphan",REFERENCE+REFERENCE,b"\xff",REFERENCE.replace(b"integers -6..6",b"integers -900..900")]:
            self.assertEqual(compare(REFERENCE,raw)["status"],"HOLD")
    def test_properties_against_independent_enumeration(self):
        rr=random.Random(52626)
        for _ in range(100):
            a,b,c,d=[rr.randint(-5,5) for _ in range(4)]
            base=card("P","Synthetic polynomial.",-10,10,f"{a}*x+{b} < {c}").encode()
            other=card("P","Synthetic polynomial.",-10,10,f"{a}*x+{b} <= {d}").encode()
            q=compare(base,other)["questions"][0]; diff=[x for x in range(-10,11) if (a*x+b<c)!=(a*x+b<=d)]
            self.assertEqual(q["changed_values"],len(diff))
            self.assertEqual(q["witness"]["x"] if q["witness"] else None,min(diff,key=lambda x:(abs(x),x<0)) if diff else None)

class TestIntegration(unittest.TestCase):
    def test_box_connector_contract(self):
        calls=[]
        def read(url,limit):
            calls.append(url); i="111" if "/111" in url else "222"
            if "/content" in url: return REFERENCE if i=="111" else CASES["boundary"][2]
            return json.dumps({"id":i,"etag":"4","file_version":{"id":"12"}}).encode()
        a,b,meta=box_pair("111","222","http://sprite.internal/v1/gateway/box/test",read)
        self.assertEqual((len(calls),meta["source"],meta["draft_version"],compare(a,b)["status"]),(6,"Box/Sprites 2","12","HOLD"))
        self.assertTrue(all(u.startswith("http://sprite.internal/v1/gateway/box/test/2.0/files/") for u in calls))
    def test_racing_version_is_never_certified(self):
        ct={}
        def f(url,limit):
            if "/content" in url:return REFERENCE
            ct[url]=ct.get(url,0)+1; i="111" if "/111" in url else "222"
            return json.dumps({"id":i,"etag":ct[url],"file_version":{"id":"3"}}).encode()
        with self.assertRaisesRegex(SourceError,"changed"): box_pair("111","222","test",f)
    def test_discovery_rejects_missing_or_wrong_destinations(self):
        for data in [{"match":"restricted"},{"match":"connected","connector":{"gateway_base_url":"https://example.com/v1/gateway/box"}}]:
            with patch("runtime.subprocess.run") as call:
                call.return_value.stdout=json.dumps(data)
                with self.assertRaises(SourceError): gateway()
    def test_bad_ids_do_not_fetch(self):
        for args in [("1","1"),("ignore","7")]:
            with self.assertRaises(SourceError): box_pair(*args,"test",lambda u,l:self.fail("should not read"))
    def test_pointer_deduplicates_and_keeps_last_good(self):
        db=sqlite3.connect(":memory:"); o={"stream":"one"}; a=compare(REFERENCE,CASES["rewrite"][2]); b=compare(REFERENCE,CASES["boundary"][2])
        r=store_receipt(db,a,o,CASES["rewrite"][2]);r2=store_receipt(db,b,o,CASES["boundary"][2]);r3=store_receipt(db,b,o,CASES["boundary"][2])
        self.assertEqual(r["receipt"],r2["last_good"]);self.assertNotEqual(r2["receipt"],r2["last_good"]);self.assertFalse(r3["new"])
        self.assertEqual(2,db.execute("select count(*) from receipts").fetchone()[0])
        self.assertIsNone(store_receipt(db,b,{"stream":"other"},CASES["boundary"][2])["last_good"]);db.close()
    def test_cli_db_round_trip_and_public_export(self):
        with tempfile.TemporaryDirectory() as root:
            a=Path(root)/"a.md";b=Path(root)/"b.md";db=str(Path(root)/"store.sqlite");out=Path(root)/"demo.html"
            a.write_bytes(REFERENCE); b.write_bytes(CASES["rewrite"][2])
            with contextlib.redirect_stdout(io.StringIO()) as buf:self.assertEqual(main(["local",str(a),str(b),"--db",db]),0)
            yes=json.loads(buf.getvalue())["decision"];b.write_bytes(CASES["boundary"][2])
            with contextlib.redirect_stdout(io.StringIO()) as buf:self.assertEqual(main(["local",str(a),str(b),"--db",db]),2)
            no=json.loads(buf.getvalue())["decision"];self.assertEqual(no["last_good"],yes["receipt"])
            self.assertEqual(main(["export",str(out)]),0);self.assertIn('type="application/json"',out.read_text())
    def test_recover_last_good_after_source_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);src=d/"r.md";draft=d/"d.md";out=d/"restored.md";db=d/"s.sqlite"
            src.write_bytes(REFERENCE); good=CASES["rewrite"][2]; draft.write_bytes(good)
            def go(*args):
                with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                    return main([*args,"--db",str(db)])
            self.assertEqual(go("local",str(src),str(draft)),0)
            draft.write_bytes(CASES["boundary"][2]);self.assertEqual(go("local",str(src),str(draft)),2)
            self.assertEqual(go("recover","local-packet",str(out)),0);self.assertEqual(out.read_bytes(),good)
            self.assertEqual(go("recover","local-packet",str(out)),3)
            self.assertEqual(go("recover","absent",str(d/"absent.md")),3)
    def test_mismatched_copy_cannot_enter_history(self):
        db=sqlite3.connect(":memory:")
        with self.assertRaisesRegex(ValueError,"digest"):
            store_receipt(db,compare(REFERENCE,REFERENCE),{"stream":"x"},b"different")
        db.close()
    def test_box_reference_drift_never_advances_pointer(self):
        with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            from core import digest
            from unittest.mock import patch
            db=str(Path(td)/"ledger.sqlite")
            with patch("agent.box_pair",return_value=(REFERENCE,CASES["rewrite"][2],{})):
                self.assertEqual(main(["box","111","222","--trusted-sha256",digest(REFERENCE),"--db",db]),0)
            trace=sqlite3.connect(db);before=trace.execute("SELECT latest FROM streams").fetchone()[0]
            with patch("agent.box_pair",return_value=(CASES["boundary"][2],CASES["boundary"][2],{})):
                self.assertEqual(main(["box","111","222","--trusted-sha256",digest(REFERENCE),"--db",db]),3)
            self.assertEqual(trace.execute("SELECT latest FROM streams").fetchone()[0],before);trace.close()
    def test_demo_includes_only_fixture_receipts(self):
        self.assertEqual(len(records()),7);self.assertNotIn("file_version",page());self.assertNotIn("http://sprite.internal",page())
if __name__=="__main__":unittest.main()
