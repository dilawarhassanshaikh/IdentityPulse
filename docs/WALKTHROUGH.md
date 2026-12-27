# IdentityPulse lab walkthrough

**Lab journal — 2026-12-25 | Prototype v0.1.0**

This walkthrough records the development and validation of the research prototype in chronological order. The environment is an authorized, dedicated Microsoft 365 test tenant with Microsoft Entra ID P2. The operator confirmed administrator access for registering the application and consenting to read permissions. No account credentials, tenant IDs, application IDs, access tokens, individual identity records or raw live reports are published here.

## 1. Prepare Windows

Open PowerShell. To install prerequisites using Windows Package Manager:

```powershell
winget install --id Python.Python.3.12 -e --source winget
winget install --id Git.Git -e --source winget
```

Restart PowerShell and verify `python --version` and `git --version`.

**Observed evidence:** Python 3.12.10 and Git 2.56.1.2 were successfully installed on the operator's machine.

![Actual installation screenshot showing successful Python and Git installations](images/01-prerequisites-installed.png)

This is a user-supplied installation screenshot. It contains no tenant credentials or identity data.

## 2. Clone the repository and install the live dependency

Use a normal (non-administrator) PowerShell window:

```powershell
cd $HOME\Documents
git clone https://github.com/dilawarhassanshaikh/IdentityPulse.git
cd IdentityPulse
python -m pip install -r requirements-live.txt
```

For future sessions, return to the same repository directory. Do not re-clone over an existing checkout.

## 3. Run the synthetic demonstration

```powershell
python -m identitypulse demo
Start-Process .\docs\index.html
```

**Observed:** The prototype's deterministic fixture performed 116 selective control evaluations versus 371 full evaluations, yielding identical findings across the replay. That is approximately 68.7% fewer control evaluations for this fixture. Eight local unit tests passed at publication.

The operator confirmed the browser opened and displayed synthetic data. The dashboard replays the fixture output; it does not display live tenant data.

[Open the standalone demonstration source](index.html). The later user-supplied PowerShell screenshot also shows the actual synthetic replay command's output (cropped below). The browser dashboard screenshot remains pending.

![Actual synthetic replay console output from operator's machine](images/05-synthetic-replay-output.png)

## 4. Register the lab application in Microsoft Entra ID

Follow [LAB.md](LAB.md) for detailed setup:

1. Use the authorized test tenant, not a production environment.
2. Register the single-tenant application `IdentityPulse-Lab`.
3. Enable public client flows for the device-code client if approved by the tenant administrator.
4. Request the following **delegated, read-only** Microsoft Graph permissions. Review and grant required consent only in the authorized test tenant.

| Permission | Purpose |
|---|---|
| User.Read.All | Read user inventory |
| RoleManagement.Read.Directory | Read direct directory role assignments |
| Application.Read.All | Read app registrations and ownership / credential metadata |
| Policy.Read.All | Read Conditional Access policy state |
| AuditLog.Read.All | Read audit activity for watch mode |

Do not create a client secret for this interactive flow or weaken Conditional Access to bypass authentication requirements. Use only accounts with the required authorized access.

**Observed:** The operator confirmed that the test registration was configured and subsequently authenticated. Sanitized portal screenshots pending. Do not capture device codes, account details, tenant/client IDs or secrets.

## 5. Run the first live baseline

```powershell
cd $HOME\Documents\IdentityPulse
$env:IDENTITYPULSE_TENANT_ID = "YOUR_TEST_TENANT_ID"
$env:IDENTITYPULSE_CLIENT_ID = "YOUR_LAB_APP_CLIENT_ID"
python -m identitypulse snapshot
```

Complete Microsoft's device-code sign-in personally using the authorized lab account. Never share the code or credentials.

The private report is written to `private-output/report.json` relative to the project directory. This path is excluded from Git via `.gitignore`. To see aggregate results without displaying the individual findings:

```powershell
$report = Get-Content .\private-output\report.json -Raw | ConvertFrom-Json
$report.health
$report.total
$report.evaluated
$report.graph_requests
$report.statuses
```

### Verified baseline summary

These aggregate counts were extracted from the operator-supplied live report on 2026-12-25. Individual records and identifiers remain private. The table is an assessment summary, not a claim of overall tenant security.

| Metric | Result |
|---|---:|
| Health | ok |
| Mode | live-lab |
| Graph requests | 6 |
| Total control instances | 40 |
| Evaluated | 40 |
| Passed | 36 |
| Failed | 4 |
| Unknown | 0 |
| Pass rate (implemented instances only) | 90% |

| Control | Scope | Pass | Fail |
|---|---|---:|---:|
| ID-001 | Disabled users with direct active directory role assignments | 34 | 0 |
| NHI-001 | Application registered ownership | 0 | 3 |
| NHI-002 | Application credential expiry | 2 | 1 |
| CA-001 | Designated baseline policy enabled state | Not evaluated | Not evaluated |

Three app registrations had no registered owners. One application had at least one credential reported as expired or expiring within 30 days; v0.1 does not distinguish these states. The Conditional Access control was not included in the uploaded report, consistent with a run without a nominated baseline policy; do not infer tenant compliance for that control.

The successful snapshot is evidence of connectivity and initial evaluation, not proof of event-driven effectiveness. A sanitized PowerShell screenshot of the aggregate output is pending.

## 6. Continuous assessment experiment — in progress

```powershell
python -m identitypulse watch --interval 30 --reconcile-seconds 600
```

Authenticate directly with Microsoft if prompted. Keep the process running. Under the lab administrator's authorization, choose an isolated ownerless test app with no production dependencies and assign an approved owner. Avoid changes to privileged roles, credentials or production policies.

Record the time of the change, first resulting assessment, affected controls, Graph request count and whether NHI-001 cleared. Stop with Ctrl+C when finished. Do not publish the raw report.

**Expected result:** The next observed audit event or reconciliation causes the app ownership check to be evaluated and the finding to change from fail to pass. This is a hypothesis, not an observed test outcome. The initial watch session has now authenticated and produced output, as recorded below. The controlled ownership-change experiment has now produced the expected aggregate result. Detection latency and specific trigger-path telemetry remain unmeasured.

### Observed watch-mode startup and incremental cycle — 2026-12-25

![Actual watch output, cropped to the two assessment lines; device sign-in instructions and code removed](images/02-live-watch-output.png)

| Cycle | Instances evaluated | Active passed | Active failed |
|---|---:|---:|---:|
| Initial full assessment | 40 / 40 | 36 | 4 |
| Subsequent incremental cycle | 3 / 40 | 36 | 4 |

The second cycle evaluated 92.5% fewer instances than the initial full cycle while retaining the same aggregate statuses. This screenshot does not establish which event triggered the subsequent cycle, independently validate all retained results, or show that an ownership change was detected. In v0.1, credential-expiry checks are always evaluated on assessment cycles; with three application registrations, these could account for all three evaluations. The implementation still retrieves a full Graph snapshot; no Graph request reduction or detection latency is inferred from this evidence.

### Controlled application ownership change — 2026-12-25

The lab operator reported adding an approved colleague as owner of one of the three previously ownerless test applications. The user-supplied Entra Owners page shows a member owner present following the change. To protect privacy, the app name, owner name, portrait, account/tenant-related text and job title have been redacted.

![Actual Entra application Owners page after operator-reported change, with identity information redacted](images/03-app-owner-added-redacted.webp)

Expected isolated result: 37 passed, 3 failed (previously 36 passed, 4 failed), if no other changes occur. With the watch worker left running, a subsequent audit-triggered assessment or scheduled reconciliation may update the finding. The operator subsequently used a separate PowerShell session to read the existing watch report without rerunning the assessment. Restarting watch would create a new baseline and would not prove incremental detection.

#### Observed post-change outcome — 2026-12-25

![Actual PowerShell read of the watch report after ownership change, cropped to exclude local username](images/04-ownership-reassessment.png)

| Metric | Before | After |
|---|---:|---:|
| Passed | 36 | 37 |
| Failed | 4 | 3 |
| Evaluated control instances | 40 (full baseline) | 4 (incremental result) |
| Total retained instances | 40 | 40 |

The observed aggregate outcome exactly matches the prediction for removal of one ownership violation, with 90% fewer evaluated control instances relative to the full baseline. Three credential-expiry instance checks are time-sensitive and always run in v0.1; the fourth evaluation is consistent with the changed ownership dependency. Aggregate screenshot evidence alone does not prove the specific instance or audit trigger. The subsequent control-level confirmation below establishes the expected ownership-control status change; audit-event timing and precise trigger-path verification remain pending. No API savings, detection latency, independent adoption or general enterprise performance claim is made.

#### Control-level confirmation — 2026-12-25

The operator filtered the existing live watch report to NHI-001 and grouped by status in a separate PowerShell session. The cropped screenshot confirms the exact expected counts: two failed and one passed. No new assessment was initiated by this read of the report.

![Actual NHI-001 control group result, cropped to omit private path and username](images/06-nhi-001-confirmation.png)

| NHI-001 status | Before (live baseline) | After (live watch report) |
|---|---:|---:|
| Fail | 3 | 2 |
| Pass | 0 | 1 |

**Result:** the observed ownership-control outcome matches the controlled experiment expectation. This verifies one control-level outcome and is consistent with dependency-aware incremental evaluation. Individual object IDs are intentionally not published. The exact triggering audit event versus reconciliation path, elapsed detection time and independent full post-change equivalence were not measured. The prototype still collects full snapshots, so the 90% evaluation reduction is not a Graph API reduction.

## 7. Evidence log

| Step | Evidence | Status |
|---|---|---|
| Windows prerequisites | Actual installation screenshot above | Verified |
| Local project and demo | Operator confirmation; actual cropped synthetic replay console output | Completed; browser screenshot pending |
| Lab registration | Operator confirmation | Configured, screenshot pending |
| Live authentication and baseline | Aggregate metrics extracted from live report | Verified, screenshot pending |
| Watch startup and incremental cycle | Actual cropped screenshot and aggregate counts above | Observed |
| Controlled ownership change | Actual redacted Entra Owners page; operator reported owner addition; actual cropped PowerShell aggregate result | Expected aggregate and control-specific outcomes observed; exact trigger and latency pending |

For future screenshots, include only a relevant app/command or an aggregate report. Crop or redact user identifiers, tenant identifiers, device codes, session tokens, URLs containing private identifiers, app object IDs and confidential details before sharing. Do not upload live JSON to GitHub.

## Research limitations

The current connector polls audit logs and refreshes full Graph snapshots before selectively evaluating control instances; it does not yet implement push event streaming, targeted API retrieval, or full transitive dependency propagation. The synthetic reduction is a count of control evaluations, not a measured reduction in API calls, detection latency or processing cost. The 6 requests observed in the initial snapshot are not a comparison baseline against a separate method. See [RESEARCH.md](RESEARCH.md) for the research design.


## Experiment 002 — Live dashboard validation after manual restart (2026-12-25)

The operator launched the local dashboard and confirmed that it refreshed the displayed report age every five seconds. Initial displayed findings were 37 passed and 3 failed. A second isolated application was confirmed ownerless in Entra and an approved owner was assigned. The operator subsequently clarified that the PowerShell session hosting watch mode had been manually closed. The collector was therefore not running during that interval; this was an operator-controlled interruption, not a measured assessment delay or a failure of the incremental evaluation test. After restoring the required environment variables in a new PowerShell session and manually restarting watch mode, the dashboard displayed a newly collected report with the expected ownership-control result.

| Metric | Before | After manual restart |
|---|---:|---:|
| Total instances | 40 | 40 |
| Passed | 37 | 38 |
| Failed | 3 | 2 |
| Pass rate | 92.5% | 95% |
| NHI-001 ownership passed | 1/3 | 2/3 |
| NHI-002 credential expiry passed | 2/3 | 2/3 |
| ID-001 passed | 34/34 | 34/34 |
| Unknown | 0 | 0 |
| Graph requests (reported) | 45 | 7 |
| Latest evaluated instances | 40 | 40 |

CA-001 remained unevaluated. The original baseline had four failed instances; two remain after the two ownership remediations (50% fewer failed instances in this lab). The Graph request counters are not comparable efficiency measurements across a restart. No detection latency was measured in this experiment. It verifies dashboard rendering and the expected ownership-control result after a manual restart, not uninterrupted incremental or audit-triggered detection. A further controlled change with the collector continuously running is required. Screenshots were reviewed in the conversation; raw screenshots containing account and tenant identifiers are not published.

### Next engineering milestones

Add collector heartbeat, explicit online/offline and authentication status, friendly missing-configuration errors, separate poll and assessment timestamps, trigger telemetry and a unified startup workflow. These are planned, not implemented.

## Experiment 003 — Continuous application lifecycle validation (2026-12-27)

See [Experiment 003 lab journal](EXPERIMENT-003.md) for the five observed discovery, remediation, regression, repeatability, and deletion scenarios, timed results, five actual dashboard screenshots, console evidence, code review and limitations. The deletion test removed two findings; the final report evaluated 4 of 42 retained instances. Across four selected timed reports, 60 of 174 comparator evaluations were performed (65.5% fewer). Exact audit triggers and independent equivalence remain unverified.


## Experiment 004 — Human identity lifecycle (27 December 2026)

[Read the live experiment journal]( docs/EXPERIMENT-004.md) for user discovery, account disablement, direct role violation and remediation. Four selected change cycles evaluated 20/172 instances (88.4% fewer than full-instance evaluation); API savings and exact detection latency remain unverified.
