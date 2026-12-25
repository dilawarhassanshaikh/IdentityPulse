# Research design v0.1

Question: Can dependency-driven selective identity assessment preserve the correctness of full assessment while reducing unnecessary control evaluations?

Hypothesis, not established novelty or result. Baseline: full evaluation of every implemented control instance against the same snapshot. Proposed: re-evaluate dirty instances based on declared field dependencies, with time-triggered expiry and full reconciliation. Compare per-instance status and detail after every replay step. The current benchmark does not measure live latency, API volume, total runtime, or enterprise-scale correctness.

The implementation stores previous state in memory keyed by entity type and object ID. It unions old/new keys to detect removals, compares referenced fields, deletes results for deleted objects, and reevaluates missing designated baseline policies. Expiry is evaluated on every assessment; one full reconciliation is forced in the final simulated step. Failure semantics: a collection failure invalidates the complete output; an incomplete field must yield unknown.

Next: a systematic literature and tools comparison, typed relationship graph and transitive dependency closure; replay hundreds of seeded workloads including duplicates, delays, missed events and high fanout; compare outcomes against independently verified ground truth; measure API request count, evaluation count, end-to-end detection time, and resource consumption. Capture Microsoft log ingestion and consistency delay separately. Report limits and negative results. A real test tenant does not itself establish independent adoption or research impact.
