"""Dependency-indexed incremental assessment over authoritative snapshots."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
from collections import Counter
from copy import deepcopy

@dataclass(frozen=True)
class Finding:
    control: str
    entity: str
    status: str
    detail: str

def evaluate(control, entity, row, now, baseline):
    def result(status, detail):
        return Finding(control, entity, status, detail)
    if control == "ID-001":
        if row.get("enabled") is None or row.get("roles") is None:
            return result("unknown", "Missing account or direct-role evidence")
        return result("fail" if not row["enabled"] and row["roles"] else "pass",
                      "Disabled account retains direct active directory assignment" if not row["enabled"] and row["roles"] else "No disabled-account direct-role violation")
    if control == "NHI-001":
        owners = row.get("owners")
        return result("unknown" if owners is None else "pass" if owners else "fail",
                      "Ownership unavailable" if owners is None else f"{len(owners)} registered application owners")
    if control == "NHI-002":
        expiry = row.get("expiry")
        if expiry is None:
            return result("unknown", "Credential metadata unavailable")
        try:
            soon = sum(datetime.fromisoformat(v.replace("Z","+00:00")) <= now+timedelta(days=30) for v in expiry)
        except (ValueError, TypeError, AttributeError):
            return result("unknown", "Invalid credential expiry metadata")
        return result("fail" if soon else "pass", f"{soon} credentials expired or expiring within 30 days")
    if control == "CA-001":
        state = row.get("state")
        return result("unknown" if state is None else "pass" if state == "enabled" else "fail",
                      f"Designated baseline policy state: {state or 'unavailable'}")
    raise ValueError(control)

# Each check declares its dependencies. Fields not read by a check do not invalidate it.
DEPENDENCIES = {
    "user": {"ID-001": {"enabled","roles"}},
    "app": {"NHI-001": {"owners"}, "NHI-002": {"expiry"}},
    "policy": {"CA-001": {"state"}},
}

class Engine:
    def __init__(self, baseline=()):
        self.baseline = set(baseline)
        self.state = {}
        self.results = {}
    def update(self, snapshot, *, reconcile=False, now=None):
        now = now or datetime.now(timezone.utc)
        # Copy data so upstream mutations cannot silently change the previous state.
        snapshot = deepcopy(snapshot)
        for policy in self.baseline:
            snapshot.setdefault(("policy",policy), {"state":"missing"})
        old = self.state
        dirty = []
        for key in sorted(set(old) | set(snapshot)):
            kind, entity = key
            if key not in snapshot:
                for control in DEPENDENCIES[kind]:
                    self.results.pop((control,entity), None)
                continue
            for control, fields in DEPENDENCIES[kind].items():
                if kind == "policy" and entity not in self.baseline:
                    continue
                if reconcile or key not in old or control == "NHI-002" or any(old[key].get(f) != snapshot[key].get(f) for f in fields):
                    dirty.append((control, entity, key))
        for control, entity, key in dirty:
            self.results[(control,entity)] = evaluate(control,entity,snapshot[key],now,self.baseline)
        self.state = snapshot
        return {"evaluated":len(dirty),"total":len(self.results),
                "statuses":dict(Counter(f.status for f in self.results.values())),
                "affected":[{"control":c,"entity":e} for c,e,_ in dirty],
                "findings":[asdict(f) for f in sorted(self.results.values(),key=lambda f:(f.control,f.entity))]}
