# Experiment 003 — Application lifecycle validation

**Lab journal — 2026-12-27 (IST, UTC+05:30) | IdentityPulse v0.2**

## Method

In an authorized Entra ID lab, the operator started watch mode with `python -m identitypulse watch --interval 15 --reconcile-seconds 600` and opened the local dashboard (five-second report refresh). Two disposable application registrations, TestIdentityPulse001 and TestIdentityPulse002 (A and B below), were created without owners. The operator then added and removed an approved owner on A, added an approved owner on B, and deleted B while leaving A unchanged. The operator kept watch mode running during the tests; the final console screenshot shows the sequence of assessments. No live report or unredacted screenshot is published.

The comparator is a hypothetical full engine evaluation of every retained control instance in each observed report, not a separately timed baseline or a comparison of API calls. Pass rates refer only to the evaluated control catalogue (not overall tenant compliance). CA-001 was not evaluated.

## Observations

| Stage | Applications | Total | Pass | Fail | ID-001 pass | NHI-001 pass | NHI-002 pass |
|---|---:|---:|---:|---:|---:|---:|---:|
| Starting baseline | 3 | 40 | 38 | 2 | 34/34 | 2/3 | 2/3 |
| 003A: discover A and B | 5 | 44 | 40 | 4 | 34/34 | 2/5 | 4/5 |
| 003B: add owner to A | 5 | 44 | 41 | 3 | 34/34 | 3/5 | 4/5 |
| 003C: remove owner from A | 5 | 44 | 40 | 4 | 34/34 | 2/5 | 4/5 |
| 003D: add owner to B | 5 | 44 | 41 | 3 | 34/34 | 3/5 | 4/5 |
| 003E: delete B | 4 | 42 | 39 | 3 | 34/34 | 2/4 | 3/4 |

Observed unknown findings: zero. Deleting B removes two passing findings; it does not remediate any of the remaining failures. These are aggregate outcomes consistent with the intended changes; independent object-level/full-assessment equivalence remains untested.

## Timed experiments

Times are operator-recorded action timestamps and the latest saved report timestamp displayed by the dashboard, in IST on 2026-12-27. Report timestamps have one-second display resolution. The elapsed values are approximate change-to-observed-report latencies; the first matching report could have been overwritten. They do not isolate audit ingestion, poll time, engine processing, or browser refresh delay.

| ID | Change time | Observed report time | Approx. seconds | Evaluated / total | Reduction |
|---|---|---|---:|---:|---:|
| 003B | 18:01:43.616 | 18:03:09 | 85.4 | 6/44 | 86.4% |
| 003C | 18:05:52.766 | 18:07:38 | 105.2 | 6/44 | 86.4% |
| 003D | 18:09:41.998 | 18:11:38 | 116.0 | 44/44 | 0.0% |
| 003E | 18:29:08.948 | 18:32:43 | 214.1 | 4/42 | 90.5% |

Mean of these four approximate latencies: 130.2 seconds. Across the four selected reports: 60 evaluations versus 174 full-instance evaluations (65.5% reduction). Not a measurement of overall workload, API savings or production-scale performance. Discovery latency was not timed.

The final dashboard/console screenshot directly shows 42 instances, 39 passed, 3 failed, 0 unknown, 147 cumulative Graph requests, 4/42 evaluated and a 92.9% pass rate. Earlier screenshots show the intermediate aggregate results. The final console also shows the following sequence (evaluated/total, passed/failed), without per-line timestamps:
```text
40/40  38/2
7/44   40/4
5/44   40/4
44/44  40/4
5/44   40/4
6/44   41/3
6/44   40/4
44/44  41/3
4/42   39/3
```
Only the four timed reports above are used in the selected-report comparison. No complete poll-by-poll history was retained. Raw evidence contains identifiers and device-flow information; it is retained privately, not published.

## Interpretation and code review

- `__main__.py` polls audit IDs, takes a complete configuration snapshot on new events or reconciliation, and passes the reconciliation-due boolean to the engine. If both are present, reconciliation takes precedence.
- `engine.py` indexes dependencies by object kind and field; new objects are evaluated, changed inputs invalidate relevant controls, all NHI-002 instances are evaluated on every assessment because time can change their result, and absent objects have cached findings removed.
- `graph.py` collects paginated Microsoft Graph responses, retrieves owners per application, and polls audit IDs with a 30-minute lookback. A failed collection raises rather than returning partial rows. Full snapshots are still used in selective cycles.
- For a single owner change among five apps, one NHI-001 plus five NHI-002 evaluations explains the observed six, assuming no unrelated field changes. For deletion, removing the cached findings for B leaves four time-dependent credential evaluations, consistent with 4/42.
- In 003D, the saved report recorded one new audit event and affected all 44 instances (34 ID-001, five NHI-001 and five NHI-002). The Entra audit entry showed a successful Add owner to application operation with both User and Application targets. The present collector retrieves audit IDs, not target semantics. Scheduled reconciliation overlapping an audit event is a plausible explanation, not a proven trigger; the flag was not recorded.
- The Graph request counter is cumulative. The snapshot retrieval workload has not been optimized or independently benchmarked.

## Screenshot evidence (actual lab output)

The five operator-supplied screenshots below show actual live results, not mockups. 003E is cropped and the authentication/setup area is masked; the assessment data and console evaluation lines are unchanged. The other four captures show only aggregate dashboard data. No tenant or identity IDs are included.

### 003A — Discovery

![Actual dashboard: 44 instances, 40 passed, 4 failed](images/003a-discovery.webp)

### 003B — Owner addition

![Actual dashboard: 41 passed, 3 failed; 6 of 44 evaluated](images/003b-owner-added.webp)

### 003C — Owner removal

![Actual dashboard: 40 passed, 4 failed; 6 of 44 evaluated](images/003c-owner-removed.webp)

### 003D — Second application ownership

![Actual dashboard: 41 passed, 3 failed; full 44 of 44 evaluation](images/003d-full-assessment.webp)

### 003E — Application deletion

![Actual dashboard and redacted console: 42 instances, 39 passed, 3 failed; 4 of 42 evaluated](images/003e-app-deleted.webp)

## Next research phase

Add explicit assessment triggers (including overlap), unique assessment IDs, heartbeat and authentication/collection status, timestamps and bounded local history, then repeat lifecycle tests with object-level full-assessment equivalence and correlated audit events. Subsequent research may evaluate targeted Graph retrieval and time-aware credential scheduling, with safe full reconciliation fallback. These are planned enhancements, not existing capabilities or established novel contributions.
