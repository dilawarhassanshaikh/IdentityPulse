# IdentityPulse

**Dependency-aware, event-assisted identity security posture assessment.** Research prototype v0.1 • Microsoft Entra ID lab + deterministic offline demonstration.

IdentityPulse compares authoritative identity snapshots and reruns security checks whose declared dependencies changed. It uses directory audit events as wake-up signals in lab watch mode and periodic reconciliation for missed changes.

> Research prototype, not a production security product. No write permissions or automated remediation. Offline results are synthetic, not customer or real-tenant evidence.

## Architecture

```mermaid
flowchart LR
  A[Entra audit logs] --> B[Poll / event trigger]
  C[Microsoft Graph] --> D[Read authoritative snapshot]
  B --> D
  R[Reconciliation timer] --> D
  D --> E[Calculate state difference]
  E --> F[Control dependency index]
  F --> G[Selective assessment]
  G --> H[Findings and evaluation counts]
```

## Run the demo (Python 3.10+)

```sh
python -m identitypulse demo
python -m unittest discover -s tests -v
```

Open [docs/index.html](docs/index.html) in a browser for the interactive replay of actual synthetic engine output. No Azure account needed.

The included fixture covers 50 users, one application and one baseline policy. It compares every incremental result against a fresh full evaluation, including a simulated missed notification recovered by reconciliation. It counts evaluations, not API savings or detection latency.

## Step-by-step lab evidence

See the [Windows setup and live validation walkthrough](docs/WALKTHROUGH.md) for installation evidence, the synthetic replay, the verified aggregate live baseline, and ongoing controlled-change experiments.

## Latest live lab milestone — 27 December 2026

Five application lifecycle scenarios were observed in an authorized Entra test tenant: discovery, owner addition, owner removal, a second-app ownership change, and deletion. The four selected timed reports evaluated 60 of 174 full-comparator control instances (65.5% fewer); the final deletion report evaluated 4/42 (90.5% fewer). These counts are not API savings or a production benchmark.

![Actual live dashboard after application deletion, with authentication details masked](docs/images/003e-app-deleted.webp)

[Read the complete experiment journal with all five screenshots, timings and limitations](docs/EXPERIMENT-003.md).

## Live Entra lab

Follow [the tenant setup and safety guide](docs/LAB.md). Authenticate using Microsoft device-code sign-in. Only use an authorized isolated lab.

Modes:
- `snapshot`: one full read-only assessment.
- `watch`: audit log polling wakes the snapshot collector; periodic full reconciliation refreshes all findings. Credential expiry is checked each assessment.
- `demo`: offline replay with synthetic identifiers.

## Implemented controls

| Control | Evidence | Scope |
|---|---|---|
| ID-001 | accountEnabled, direct active directory role assignments | Disabled user |
| NHI-001 | Application registered owners | App registration |
| NHI-002 | Password/certificate expiry metadata | App registration |
| CA-001 | State of explicitly nominated baseline policy | CA policy |

A disabled user with a direct role is flagged for review, not declared compromised. CA-001 only checks enabled state, not coverage or effectiveness. Scope excludes eligible PIM assignments, transitive group privilege, service principal permissions, Azure RBAC and other providers.

## Research limitations and roadmap

The prototype selectively evaluates controls **after a full Graph snapshot**. Live watch mode uses audit polling, not Event Hubs push; it does not yet reduce Graph requests, model relationship propagation or persist queue checkpoints across restarts. The next milestone adds scoped refresh strategies, a graph dependency resolver, durable event cursors, missed-event repair and measured detection latency. See [research design](docs/RESEARCH.md).

Never publish live reports, tenant identifiers, application configuration, passwords or tokens. All live reports default to the git-ignored private-output directory. No tenant data is sent to GitHub by the code.

## References
- [Microsoft Graph directory audit API](https://learn.microsoft.com/graph/api/directoryaudit-list)
- [Directory role assignments](https://learn.microsoft.com/graph/api/rbacapplication-list-roleassignments)
- [Graph throttling](https://learn.microsoft.com/graph/throttling)
- [Entra diagnostic settings](https://learn.microsoft.com/entra/identity/monitoring-health/howto-configure-diagnostic-settings)

## Cite this software

See [CITATION.cff](CITATION.cff) for software citation metadata. The software is a research prototype; a peer-reviewed article and DOI have not yet been assigned.

## License

Distributed under the [Apache License, Version 2.0](LICENSE).


## Experiment 004 — Human identity lifecycle (27 December 2026)

[Read the live experiment journal]( docs/EXPERIMENT-004.md) for user discovery, account disablement, direct role violation and remediation. Four selected change cycles evaluated 20/172 instances (88.4% fewer than full-instance evaluation); API savings and exact detection latency remain unverified.
