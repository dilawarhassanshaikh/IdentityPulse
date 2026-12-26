# Live dashboard (v0.2 milestone)

From the repository root in a second PowerShell window:

```powershell
python -m identitypulse.dashboard
```

Open http://127.0.0.1:8765 in your browser. Keep the existing watch process running in the first window. The dashboard reads the latest saved live-lab report every five seconds. It does not call Graph or initiate assessment. It rejects synthetic and unhealthy reports, hides object IDs by default, and displays report age. A report older than 660 seconds is flagged as stale (default reconciliation interval plus grace); this is a heuristic, not a heartbeat. Do not expose the server through a proxy or publish screenshots containing IDs. The loopback server is intended for a trusted single-user lab, not a shared or production deployment. No extra dependencies are required.

Optional: `python -m identitypulse.dashboard --report private-output/report.json --port 8765`.

Validation: compare counts to the existing PowerShell report; add an approved owner to an isolated ownerless test app and observe the next saved report. Do not run demo against the same report path while watching. Capture only sanitized screenshots. The dashboard does not yet retain history or resolve display names, and evaluation savings are not Graph request savings.


## Windows startup and stale-report troubleshooting

Use two normal PowerShell windows. In the collector window, from the repository root, configure the IDs from the authorized lab app registration (not a client secret):

```powershell
$env:IDENTITYPULSE_TENANT_ID = "YOUR_TENANT_ID"
$env:IDENTITYPULSE_CLIENT_ID = "YOUR_CLIENT_ID"
python -m identitypulse watch --interval 15 --reconcile-seconds 60
```

Complete authentication directly with Microsoft and leave the collector running. In the second window, from the repository root, run `python -m identitypulse.dashboard`. The shorter intervals are for lab testing; the current stale warning remains fixed at 660 seconds.

If a new shell reports a missing environment variable, set both IDs again. Optionally persist the non-secret IDs for the current Windows user:

```powershell
[Environment]::SetEnvironmentVariable("IDENTITYPULSE_TENANT_ID", $env:IDENTITYPULSE_TENANT_ID, "User")
[Environment]::SetEnvironmentVariable("IDENTITYPULSE_CLIENT_ID", $env:IDENTITYPULSE_CLIENT_ID, "User")
```

Use actual configured values, not placeholders. New sessions inherit user configuration; do not store passwords or secrets. A rising report age means the dashboard is reading an unchanged report, not that Graph polling is healthy. Check the watch process and its errors before restarting. See [Experiment 002](WALKTHROUGH.md#experiment-002--live-dashboard-validation-after-manual-restart-2026-12-25) for the dashboard validation after a manual restart. Closing the collector's PowerShell window stops watch mode; report age while it is stopped is not a measurement of assessment latency.
