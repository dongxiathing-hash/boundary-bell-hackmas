import base64,json,unittest
from github_check import pair
from runtime import SourceError
from scenes import REFERENCE,CASES
from core import compare
class GitHubFallback(unittest.TestCase):
    def test_branch_to_one_pinned_commit_using_only_gateway_reads(self):
        calls=[];sha="4"*40
        def read(u,limit):
            calls.append(u)
            if "/git/ref/" in u:return json.dumps({"object":{"type":"commit","sha":sha}}).encode()
            f=u.split("/contents/")[1].split("?")[0]; b=REFERENCE if f=="a.md" else CASES["boundary"][2]
            return json.dumps({"type":"file","encoding":"base64","path":f,"size":len(b),"content":base64.b64encode(b).decode()}).encode()
        a,b,m=pair("demo/packet","main","a.md","b.md","http://sprite.internal/v1/gateway/github/test",read)
        self.assertEqual(m["commit"],sha);self.assertEqual(len(calls),3)
        self.assertTrue(all(x.endswith("?ref="+sha) for x in calls[1:]));self.assertEqual(compare(a,b)["status"],"HOLD")
    def test_bad_remote_never_opens(self):
        for args in [("a/b","../main","a.md","b.md"),("a/b","main","../data","b.md"),("wild/repo/x","main","a","b"),("a/b","main","a.md","a.md")]:
            with self.assertRaises(SourceError):pair(*args,base="test",reader=lambda u,l:self.fail("no read allowed"))
    def test_immutable_reference_survives_draft_branch_drift(self):
        calls=[];refsha="a"*40;draftsha="b"*40
        old=REFERENCE;bad=CASES["boundary"][2]
        def read(u,limit):
            calls.append(u)
            if "/git/ref/" in u:return json.dumps({"object":{"type":"commit","sha":draftsha}}).encode()
            f=u.split("/contents/")[1].split("?")[0]
            # The moving branch contains a bad reference AND a bad draft.
            body = old if u.endswith(refsha) and f=="a.md" else bad
            return json.dumps({"type":"file","encoding":"base64","path":f,"size":len(body),"content":base64.b64encode(body).decode()}).encode()
        a,b,m=pair("demo/packet","main","a.md","b.md","test",read)
        self.assertEqual(compare(a,b)["status"],"CLEAR")
        a,b,m=pair("demo/packet","main","a.md","b.md","test",read,trusted_commit=refsha)
        self.assertEqual(m["reference_commit"],refsha);self.assertTrue(m["explicit_reference_anchor"]);self.assertEqual(compare(a,b)["status"],"HOLD")
    def test_invalid_content_refuses_to_proceed(self):
        def read(u,lim):return b'{"type":"file","path":"a","encoding":"base64","size":99,"content":"%%%"}'
        with self.assertRaises(SourceError):pair("a/b","0"*40,"a","b","test",read)
if __name__=="__main__":unittest.main()
