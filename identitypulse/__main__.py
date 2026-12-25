import argparse,json,os,time
from pathlib import Path
from .engine import Engine
from .demo import run

def write(path,obj):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj,indent=2),encoding="utf-8")
    tmp.replace(path)

def main():
    parser=argparse.ArgumentParser(description="IdentityPulse research prototype")
    parser.add_argument("mode",choices=["demo","snapshot","watch"])
    parser.add_argument("--output",default="private-output/report.json")
    parser.add_argument("--baseline-policy",action="append",default=[])
    parser.add_argument("--interval",type=int,default=60)
    parser.add_argument("--reconcile-seconds",type=int,default=600)
    args=parser.parse_args()
    if args.mode=="demo":
        report=run()
        write(args.output,report)
        print(f"Synthetic replay: {report['evaluated']} selective / {report['full_evaluated']} full checks, identical outcomes")
        return
    if args.interval<15 or args.reconcile_seconds<args.interval:
        parser.error("interval >=15 and reconciliation >=interval required")
    from .graph import Graph
    graph=Graph(os.environ["IDENTITYPULSE_TENANT_ID"],os.environ["IDENTITYPULSE_CLIENT_ID"])
    engine=Engine(args.baseline_policy)
    last=0
    seen=set()
    while True:
        try:
            audit=graph.audit_ids(30) if args.mode=="watch" else set()
            due=time.monotonic()-last>=args.reconcile_seconds or last==0
            new=audit-seen
            if args.mode=="snapshot" or due or new:
                report=engine.update(graph.snapshot(args.baseline_policy),reconcile=due)
                write(args.output,{"mode":"live-lab","health":"ok","graph_requests":graph.requests,"new_audit_events":len(new),**report})
                print(f"Evaluated {report['evaluated']}/{report['total']}; {report['statuses']}",flush=True)
                if due: last=time.monotonic()
                seen=audit
        except Exception as exc:
            # Do not expose server responses or retain supposedly fresh findings.
            write(args.output,{"mode":"live-lab","health":"unknown","error":type(exc).__name__})
            print("Collection/assessment failed. Results unavailable; check permissions and connectivity.",flush=True)
            if args.mode=="snapshot": raise SystemExit(1)
        if args.mode=="snapshot": break
        time.sleep(args.interval)

if __name__=="__main__": main()
