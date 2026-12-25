# Live dashboard (v0.2 milestone)

From the repository root in a second PowerShell window:

```powershell
python -m identitypulse.dashboard
```

Open http://127.0.0.1:8765 in your browser. Keep the existing watch process running in the first window. The dashboard reads the latest saved live-lab report every five seconds. It does not call Graph or initiate assessment. It rejects synthetic and unhealthy reports, hides object IDs by default, and displays report age. A report older than 660 seconds is flagged as stale (default reconciliation interval plus grace); this is a heuristic, not a heartbeat. Do not expose the server through a proxy or publish screenshots containing IDs. The loopback server is intended for a trusted single-user lab, not a shared or production deployment. No extra dependencies are required.

Optional: `python -m identitypulse.dashboard --report private-output/report.json --port 8765`.

Validation: compare counts to the existing PowerShell report; add an approved owner to an isolated ownerless test app and observe the next saved report. Do not run demo against the same report path while watching. Capture only sanitized screenshots. The dashboard does not yet retain history or resolve display names, and evaluation savings are not Graph request savings.
