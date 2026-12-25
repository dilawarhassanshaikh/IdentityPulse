"""Read-only Graph connector, interactive delegated authentication."""
import json, time, urllib.request, urllib.error, urllib.parse
from datetime import datetime,timezone,timedelta

ROOT="https://graph.microsoft.com/v1.0/"
SCOPES=["User.Read.All","RoleManagement.Read.Directory","Application.Read.All","Policy.Read.All","AuditLog.Read.All"]

class Graph:
    def __init__(self,tenant,client):
        import msal
        self.app=msal.PublicClientApplication(client,authority=f"https://login.microsoftonline.com/{tenant}")
        self.account=None
        self.requests=0
    def token(self):
        if self.account:
            result=self.app.acquire_token_silent(SCOPES,account=self.account)
            if result and "access_token" in result:
                return result["access_token"]
        flow=self.app.initiate_device_flow(scopes=SCOPES)
        if "user_code" not in flow:
            raise RuntimeError("Device flow unavailable; check public-client registration")
        print(flow["message"],flush=True)
        result=self.app.acquire_token_by_device_flow(flow)
        if "access_token" not in result:
            raise RuntimeError("Authentication unsuccessful")
        self.account=self.app.get_accounts()[0]
        return result["access_token"]
    def collection(self,path):
        url=ROOT+path.lstrip("/")
        rows=[]
        token=self.token()
        while url:
            p=urllib.parse.urlparse(url)
            if p.scheme!="https" or p.netloc!="graph.microsoft.com":
                raise RuntimeError("Unexpected Graph pagination URL")
            for i in range(5):
                self.requests+=1
                try:
                    with urllib.request.urlopen(urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/json"}),timeout=45) as r:
                        payload=json.load(r)
                    break
                except urllib.error.HTTPError as exc:
                    if exc.code not in (429,503,504) or i==4:
                        raise RuntimeError(f"Graph read failed: HTTP {exc.code}") from None
                    delay=exc.headers.get("Retry-After")
                    time.sleep(int(delay) if delay and delay.isdigit() else 2**i)
            rows.extend(payload["value"])
            url=payload.get("@odata.nextLink")
        return rows
    def snapshot(self, baseline):
        users=self.collection("users?$select=id,accountEnabled")
        roles=self.collection("roleManagement/directory/roleAssignments?$select=principalId,roleDefinitionId")
        assignments={}
        for item in roles:
            assignments.setdefault(item["principalId"],set()).add(item["roleDefinitionId"])
        result={("user",u["id"]):{"enabled":u.get("accountEnabled"),"roles":sorted(assignments.get(u["id"],[]))} for u in users}
        for app in self.collection("applications?$select=id,passwordCredentials,keyCredentials"):
            owners=self.collection(f"applications/{app['id']}/owners?$select=id")
            expiry=None
            if all(isinstance(app.get(k),list) for k in ("passwordCredentials","keyCredentials")):
                expiry=[c.get("endDateTime") for k in ("passwordCredentials","keyCredentials") for c in app[k]]
            result[("app",app["id"])]={"owners":sorted(o["id"] for o in owners),"expiry":expiry}
        if baseline:
            for policy in self.collection("identity/conditionalAccess/policies"):
                if policy["id"] in baseline:
                    result[("policy",policy["id"])]={"state":policy.get("state")}
        return result
    def audit_ids(self,minutes):
        start=(datetime.now(timezone.utc)-timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")
        query=urllib.parse.urlencode({"$filter":f"activityDateTime ge {start}","$select":"id,activityDateTime"})
        return {e["id"] for e in self.collection("auditLogs/directoryAudits?"+query)}
