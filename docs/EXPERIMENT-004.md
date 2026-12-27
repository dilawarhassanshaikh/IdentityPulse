# Experiment 004 — Human identity security lifecycle
27 December 2026 | Authorized Microsoft Entra ID lab | IST (UTC+05:30)

Watch configuration: 15-second polling, 600-second reconciliation. A dedicated unlicensed test user was created, disabled, temporarily assigned a direct active Directory Readers role, and the role was removed while the account remained disabled.

| Stage | Total | Pass | Fail | ID-001 pass | Selected change-cycle evaluations |
|---|---:|---:|---:|---:|---:|
| Baseline | 42 | 39 | 3 | 34/34 | — |
| 004A creation | 43 | 40 | 3 | 35/35 | 5 |
| 004B disable | 43 | 40 | 3 | 35/35 | 5 |
| 004C role assignment | 43 | 39 | 4 | 34/35 | 5 |
| 004D role removal | 43 | 40 | 3 | 35/35 | 5 |

Unknown findings: zero in observed reports. CA-001 not evaluated. Application controls remained at 2/4 ownership passes and 3/4 credential expiry passes.

## Timing evidence
| Stage | Operator action | Observed saved report | Approximate interval |
|---|---|---|---:|
| A | 18:50:13.684 | 18:51:19 | 65.3 s |
| B | 18:54:48.567 | 18:55:46 | 57.4 s |
| C | 18:58:51.362 | 18:59:40 | 48.6 s |
| D | 19:05:22.430 | 19:07:57 | 154.6 s |

The operator confirmed C at 19:00:11.078 (79.7 s). For D the operator reported 19:07:48.255 (145.8 s), earlier than the displayed saved report timestamp; this discrepancy is unresolved. The original removal timestamp 19:02:20.565 was corrected by the operator and is excluded from latency calculations. A and D screenshots show subsequent 4/43 cycles; console output establishes preceding 5/43 cycles but their exact timestamps were not retained. These intervals are not exact first detection or engine processing times.

## Evaluation workload
Four selected change cycles evaluated 20/172 full-instance comparator checks, 88.4% fewer. One changed user check and four time-sensitive credential checks are consistent with each five-evaluation cycle. Subsequent four-evaluation cycles retained the aggregate results. Full reconciliation cycles also occurred and are excluded from this selected-cycle comparison. Graph snapshots remain full; no API savings or production-scale performance claim is made.

## Evidence and limitations
Operator-supplied dashboard and console captures were reviewed. They show the expected aggregate and control-level transitions. Independent object-level equivalence, exact audit-trigger correlation and first matching report timestamps remain unverified. Raw screenshots are not included in this commit because authentication prompts and local identifiers require sanitization before publication. No claim of overall tenant compliance, independent adoption or established research novelty is made.

Next: credential expiry and Conditional Access lifecycle tests, assessment trigger and heartbeat telemetry, timestamped history, independent full-assessment equivalence.
