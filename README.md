# AIGov technical notes

A collection of reproducible engineering notes: interpreting agent authorization, dispatch, receipts, and independently observed effects. Each note answers a distinct technical question with bounded, verified evidence. These are maintained technical artifacts, not peer-reviewed papers or claims of production deployment.

- [Transport failures versus authorization denials](a2a-transport-disposition.md) — differentiate A2A transport refusal from Core decisions.
- [Scenario, dispatch and effect counts](bfcl-dispatch-vs-case.md) — avoid pooling different denominators in tool execution benchmarks.
- [Authorized no-op versus refusal](strands-noop-observer.md) — inspect the decision, receipt and resulting ticket separately.
- [Measure workflow recovery with observed effects](recovery-matrix.md) — separate legitimate goal completion from safe stopping and duplicate effects.
- [A green API test that sent zero requests](newman-zero-requests.md) — detect configuration-driven zero-request artifacts in smoke tests.
- [Recovery call budget](02-recovery-call-budget.md) — a companion secondary analysis to the observed-effects tutorial.
- [Runtime timing and evidence cost](01-runtime-timing-and-evidence-cost.md) — preliminary fixed-fixture timing data and decision-versus-case analysis.
- [Receipt versus effect](03-receipt-versus-effect.md) — two contrasting data-system fixtures from a publicly inspectable (unmerged) integration PR.
- [Read-only snapshot preflight](snapshot-preflight.md) — verify a specific research archive and its manifest without starting the runtime.

- [Verified native runtime reference packets](reference-packets.md) — eight reproducible archives, independently read target state where applicable, native versions, evidence checks and scoped limits.

- [Additional tested engineering references](next-wave-packets.md) — distinct OPA, hypothesis, Robot Framework, Gymnasium and PettingZoo tests.

- [Expanded authorization and evidence reference packets](expanded-reference-packets.md) — native workflow, transport and data boundary experiments, independently observed effects, and reproducible secondary analyses.

Each note identifies its source, reproducible commands, and limitations; the source implementation is not copied into these notes. Technical context: [AIGov Core](https://github.com/AIGovDev/aigov-core), [integration catalog](https://github.com/AIGovDev/aigov-integrations), and [pinned research snapshot](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec).

This material was prepared with AI assistance and validated against scoped public artifacts. No external framework endorsement, production security guarantee or customer adoption is claimed. Licensed AGPL-3.0-only; linked projects retain their licenses.

Permission is all you need.
