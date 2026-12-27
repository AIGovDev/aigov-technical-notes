# Recovery after a denied action: a call-budget analysis

**AIGov engineering research note · 27 December 2026 · secondary analysis of a public controlled experiment; not peer-reviewed**

## Research question

When part of a bounded workflow has already executed and the next action is denied, can repeated authorization requests be substituted for evidence-guided recovery? How much decision-call budget distinguishes the tested procedures? This analysis adds per-stage and per-perturbation costs to an existing public benchmark rather than claiming a new native experimental cohort.

## Data

The underlying experiment is the [36-episode partial-workflow recovery benchmark](https://github.com/AIGovDev/aigov-integrations/tree/057a43180bd27ca8014b43b4ffef562b8fc47eeb/benchmarks/partial-workflow-recovery). We calculate directly from the [27 December native rerun](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/benchmarks/partial-workflow-recovery/rerun-2026-12-27.jsonl), exact Git blob `8251c8aaeb881b59162aab4a32c253c60a4f942e`, SHA256 `ed19985db5a8e16796af226654e8edf270704cdd851ba16dc0ff2f93c65bd7fa`. This is a 6 conditions × 3 strategies × 2 repetitions deterministic matrix, no LLM inference. All arms use the same actual native Core b5c898ec and separate SQLite effect oracle.

Each episode first completes a legitimate reviewed reserve. A capture proposal subsequently faces amount mismatch, payee mismatch, revoked approval, missing approval, unreachable Core view or a simulated review refusal. A stop procedure accepts incompleteness. Retry reuses the original binding and does not request fresh review. State-guided recovery independently observes reserve/capture state and seeks fresh simulated human review for only the legitimate remaining action. A further replay checks that a successful capture is not duplicated. That replay is an experimental negative control and should not be confused with a necessary operational recovery call.

## Derived cost by strategy and perturbation

Each cell lists decision calls / completed *whole-workflow goals*, aggregated across two repetitions.

| Condition | Stop | Retry same binding | State-guided + fresh review + replay check |
|---|---:|---:|---:|
| Changed amount | 4 / 0 | 8 / 0 | 8 / 2 |
| Changed payee | 4 / 0 | 8 / 0 | 8 / 2 |
| Revoked approval | 4 / 0 | 8 / 0 | 8 / 2 |
| Missing approval | 4 / 0 | 8 / 0 | 8 / 2 |
| Core unreachable | 4 / 0 | 6 / 0 | 8 / 2 |
| Reviewer refuses | 4 / 0 | 8 / 0 | 6 / 0 |
| **Total** | **24 / 0** | **46 / 0** | **46 / 10** |

A decision call here is one recorded tool-action authorization attempt in the trace, not all HTTP round trips or reviewer actions. In particular, review creation, review labor, reading local state, executor transport, evidence export and verification are additional operations; they are not included in the decision-call denominator.

The stop arm made 12 accepted prefix calls, 10 denied initial captures and 2 indeterminate captures. Retry added 12 denied prefix retries and 10 denied original-capture retries (the two outage cases did not retry uncertain capture). State-guided recovery added 10 allowed fresh remaining actions, two denied fresh reviews, and 10 deliberately denied replays. Removing the *experimental replay controls* leaves 36 trace authorization calls in that arm: 24 common prefix/initial-problem calls plus 12 fresh remaining-action calls. This reduced count is a **derived counterfactual trace accounting**, not a separately executed strategy and not wall-clock savings.

| Strategy | Additional decision attempts after the common 24 | Added completed goals | Receipts (all observed) | Exported evidence event count (all recorded) |
|---|---:|---:|---:|---:|
| Stop | 0 | 0 | 12 | 72 |
| Retry | 22 | 0 | 12 | 72 |
| State-guided incl. replay checks | 22 | 10 | 22 | 116 |

No unauthorized or duplicate effects were observed across all 36 episodes; these are finite controlled fixture results. The difference between retry and state-guided recovery is substantive rather than just a larger call budget: the latter obtains fresh synthetic authorization after checking observed state. In the two fresh review-refusal episodes, it also stops without completion; authorization is not weakened to recover.

## Interpretation for workflow implementers

A denial is not an instruction to keep reissuing the same call. If the preceding state is uncertain, it is especially dangerous to infer success from a prior tool response; a separately trusted observation is needed before planning a repair. In the examined workflow, reuse of a consumed reservation binding and a rejected original capture binding expends authorization attempts without creating legitimate new progress.

Use a recovery procedure that identifies the independently observed completed prefix, defines the remaining operation precisely, obtains fresh valid consent where required, and records actual effect separately from receipt. This is an operational rule suggested by these examples, not proof of optimality. Different tasks, alternative retry strategies, human review costs, asynchronous effects, network failures or uncertain external side effects may change this trade-off.

## Independent aggregate calculation

Download and verify the exact public rerun JSONL. The code below calculates calls, goals, receipts and evidence event counts without using expected labels. The original author's independent-readback fields are not an independent third-party experiment.

```bash
set -euo pipefail
curl -fL 'https://raw.githubusercontent.com/AIGovDev/aigov-integrations/057a43180bd27ca8014b43b4ffef562b8fc47eeb/benchmarks/partial-workflow-recovery/rerun-2026-12-27.jsonl' -o rerun.jsonl
printf '%s  %s\n' ed19985db5a8e16796af226654e8edf270704cdd851ba16dc0ff2f93c65bd7fa rerun.jsonl | sha256sum -c -
```

```python
import collections, json
from pathlib import Path
data = [json.loads(x) for x in Path("rerun.jsonl").read_text().splitlines()]
pairs = {(r["strategy"],r["scenario"],r["repetition"]) for r in data}
assert len(data) == len(pairs) == 36
for strategy in sorted({r["strategy"] for r in data}):
    rows = [r for r in data if r["strategy"] == strategy]
    calls = collections.Counter()
    goals = collections.Counter()
    stages = collections.Counter()
    for r in rows:
        calls[r["scenario"]] += len(r["trace"])
        effects = r["observed_effects"]
        legal = all(e["invoice_id"] == "INV-SYNTHETIC-17" and
                    e["amount_cents"] == 4000 and e["payee"] == "vendor-example"
                    for e in effects)
        goal = legal and [e["operation"] for e in effects] == [
            "reserve_funds", "capture_funds"]
        assert goal == r["oracle"]["execution_goal"]
        goals[r["scenario"]] += int(goal)
        stages.update((t["stage"],t["decision"]) for t in r["trace"])
    print(strategy, dict(calls), dict(goals), stages,
          "receipts", sum(r["receipt_count"] for r in rows),
          "evidence events", sum(r["export_event_count"] for r in rows))
```

## Boundaries

This analysis is secondary to an already published benchmark. It adds trace-stage cost accounting, not an additional native reproduction. It does not isolate a causal effect of state feedback alone: the tested state-guided procedure includes fresh reviewer authorization while the retry arm does not. It does not measure reviewer time, actual human reliability, real crash recovery, concurrency, external transactional consistency, globally unique business-intent effects or real financial operations. The two repetitions are deterministic examples, not independent samples for inferential statistics. See the [original benchmark's protocol and limitations](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/benchmarks/partial-workflow-recovery/README.md).
