import unittest
from datetime import datetime,timezone
from identitypulse.engine import Engine
from identitypulse.demo import run

class EngineTests(unittest.TestCase):
    def test_demo_matches_full(self):
        r=run()
        self.assertLess(r["evaluated"],r["full_evaluated"])
        self.assertEqual(r["steps"][2]["statuses"]["fail"],1)
    def test_no_change(self):
        e=Engine(); s={("user","a"):{"enabled":True,"roles":[]}}
        e.update(s); self.assertEqual(e.update(s)["evaluated"],0)
    def test_removed_role(self):
        e=Engine(); s={("user","a"):{"enabled":False,"roles":["r"]}}
        self.assertEqual(e.update(s)["findings"][0]["status"],"fail")
        s[("user","a")]["roles"]=[]
        self.assertEqual(e.update(s)["findings"][0]["status"],"pass")
    def test_deleted_entity(self):
        e=Engine(); e.update({("user","a"):{"enabled":True,"roles":[]}})
        self.assertEqual(e.update({})["total"],0)
    def test_missing_evidence(self):
        self.assertEqual(Engine().update({("user","a"):{}})["findings"][0]["status"],"unknown")
    def test_missing_baseline(self):
        self.assertEqual(Engine(["missing"]).update({})["findings"][0]["status"],"fail")
    def test_time_trigger(self):
        e=Engine(); state={("app","a"):{"owners":["x"],"expiry":["2027-02-01T00:00:00Z"]}}
        e.update(state,now=datetime(2026,12,1,tzinfo=timezone.utc))
        r=e.update(state,now=datetime(2027,1,10,tzinfo=timezone.utc))
        self.assertEqual(r["statuses"]["fail"],1)
    def test_unrelated_field(self):
        e=Engine(); state={("user","a"):{"enabled":True,"roles":[],"name":"old"}}
        e.update(state); state[("user","a")]["name"]="new"
        self.assertEqual(e.update(state)["evaluated"],0)
if __name__=="__main__": unittest.main()
