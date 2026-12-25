"""Deterministic simulated authoritative states; no tenant data."""
from copy import deepcopy
from datetime import datetime, timezone
from .engine import Engine

def run():
    now=datetime(2026,12,25,tzinfo=timezone.utc)
    state={("user",f"demo-user-{i:02}"):{"enabled":True,"roles":[]} for i in range(1,51)}
    state.update({("app","demo-app"):{"owners":["demo-owner"],"expiry":["2028-01-01T00:00:00Z"]},
                  ("policy","demo-ca"):{"state":"enabled"}})
    engine=Engine(["demo-ca"])
    replay=[]
    def capture(label, reconciliation=False):
        report=engine.update(state,reconcile=reconciliation,now=now)
        full=Engine(["demo-ca"]).update(state,reconcile=True,now=now)
        assert report["findings"]==full["findings"], "Incremental/full mismatch"
        replay.append({"event":label,**report})
    capture("Initial inventory")
    state[("user","demo-user-01")]["roles"]=["demo-admin-role"]
    capture("Role assignment added")
    state[("user","demo-user-01")]["enabled"]=False
    capture("Privileged account disabled")
    state[("app","demo-app")]["owners"]=[]
    capture("Application owner removed")
    state[("policy","demo-ca")]["state"]="disabled"
    capture("Baseline policy disabled")
    state[("user","demo-user-01")]["roles"]=[]
    capture("Direct privilege removed (recovery)")
    state[("app","demo-app")]["owners"]=["demo-owner"]
    capture("Missed notification recovered by reconciliation",True)
    return {"mode":"synthetic","steps":replay,
            "evaluated":sum(r["evaluated"] for r in replay),
            "full_evaluated":sum(r["total"] for r in replay)}
