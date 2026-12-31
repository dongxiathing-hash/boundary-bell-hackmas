import json,unittest
from unittest.mock import patch
import rehearse_print as r
from scenes import CASES, REAL_CASES
class Rehearsal(unittest.TestCase):
    def test_every_math_scene_and_two_fleet_states(self):
        for name in [*CASES,*REAL_CASES]:
            for total in (0,1):
                with self.subTest(scene=name,total=total):
                    z,c=r.release('private-test',name,lambda _:dict(total_apps=total,apps=[{}]*total))
                    self.assertEqual(c,0 if not total and name in {'rewrite','realrewrite'} else 2)
                    self.assertEqual(z['external_mutations'],0);self.assertFalse(z['prints_or_sends_documents'])
    def test_bad_or_partial_inventory_never_clears(self):
        for d in [[],{},dict(apps=[],total_apps=True),dict(apps=[],total_apps=-1),dict(apps=[],total_apps=2),dict(apps=[{}],total_apps=0),dict(apps=[],total_apps=0,next_cursor='next')]:
            self.assertEqual(r.release('test','rewrite',lambda _,x=d:x)[1],3)
    def test_no_provider_fallback_and_publicly_safe_receipt(self):
        seen=[]
        with patch.object(r,'discover',return_value={'match':'connected','connector':{'gateway_base_url':'http://sprite.internal/v1/gateway/abc'}}),patch.object(r,'get_json',side_effect=lambda u:seen.append(u) or {'apps':[{'name':'other-private-app','secret':'never-exported'}],'total_apps':1}):
            res,c=r.release('private-test','realrewrite')
        self.assertEqual(c,2);self.assertEqual(seen,['http://sprite.internal/v1/gateway/abc/v1/apps?org_slug=private-test&limit=1'])
        for x in ('private-test','other-private-app','never-exported'):self.assertNotIn(x,json.dumps(res))
    def test_app_scoped_empty_response_is_not_a_organization_safety_guarantee(self):
        out,code=r.release('test','rewrite',lambda org: {'apps':[],'total_apps':0})
        self.assertEqual((code,out['sandbox'],out['disposition']),(0,'EMPTY_VIEW','REHEARSAL_READY'))
        self.assertIn('outside token scope',out['observation_limit']);self.assertIn('never authorizes a real print',out['reason'])
        self.assertNotIn('org is empty',json.dumps(out));self.assertFalse(out['prints_or_sends_documents'])
    def test_unknown_source(self):
        with patch.object(r,'discover',side_effect=r.Unavailable('no permission')):
            self.assertEqual(r.release('test','rewrite')[1],3)
        with self.assertRaises(ValueError):r.release('x/y','rewrite',lambda _:None)
    def test_strict_gateways(self):
        for url in ['https://outside.com/api','http://sprite.internal.evil/v1/gateway/a','http://sprite.internal/v1/gateway/../x','http://sprite.internal/v1/gateway/a?secret=x']:
            with self.assertRaises(r.Unavailable):r.gateway({'match':'connected','connector':{'gateway_base_url':url}})
        for untrusted in [{},[],{'match':'available'}]:
            with self.assertRaises(r.Unavailable):r.gateway(untrusted)
    def test_response_bounds(self):
        for raw in [b'not json',b'x'*(r.LIMIT+1),b'{"apps":[],"apps":[{}]}']:
            with self.assertRaises(r.Unavailable):r.decode(raw)
    def test_sample_real_network_failure_is_not_an_empty_fleet(self):
        with patch.object(r,'discover',return_value={'match':'connected','connector':{'gateway_base_url':'http://sprite.internal/v1/gateway/abc'}}),patch.object(r,'get_json',side_effect=r.Unavailable('Machines inventory unavailable')):
            res,c=r.release('test','realrewrite')
        self.assertEqual((res['sandbox'],res['disposition'],c),('UNKNOWN','NO_DECISION',3))
if __name__=='__main__':unittest.main()
