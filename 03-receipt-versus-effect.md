# A receipt is not a state change: two data-system counterexamples

**AIGov engineering research note · 27 December 2026 · comparative fixture analysis; not peer-reviewed**

## Research question

When a runtime issues a signed authorization, and an executor subsequently records a receipt, what has been demonstrated about actual effects? We compare two native local reference fixtures using the same pinned AIGov Core. The important cases are not only approved and denied actions; they are **authorized actions whose performers refuse them** and authorization grants invalidated before the performer is reached.

## Pinned primary evidence

Both integration artifacts are publicly inspectable in the [data/workflow reference PR #16](https://github.com/AIGovDev/aigov-integrations/pull/16), exact source head `d36ebd253c01b1c57ae042345ce832ff5fe94aa5`. PR #16 was open and not merged at verification. These are AIGov-authored references, not official vendor integrations.

- [DuckDB reference archive](https://github.com/AIGovDev/aigov-integrations/blob/d36ebd253c01b1c57ae042345ce832ff5fe94aa5/agent-ref-duckdb-b5c898ec.tar.gz), Git blob `a39ff2156e88e5dfb43d7edfbf6100a346bff846`, SHA256 `339b00600d8a8c7ace846af126ef926d7bd6d3166c8ffb55429ff9a4f14e5a4d`. Actual persistent DuckDB 1.5.6, a bounded parameterized update plus effect-log transaction. Separate read-only reopen observes primary/control row and effect count.
- [PyArrow reference archive](https://github.com/AIGovDev/aigov-integrations/blob/d36ebd253c01b1c57ae042345ce832ff5fe94aa5/example-pyarrow-core-gate-b5c898ec.tar.gz), Git blob `459e9aefecbaf83c28ed347dddda02592f1ed7a6` (we verify the downloaded archive via its Git blob identity and internal manifest). Actual PyArrow 25.0.1 IPC file; source digest rechecked before destination creation, separate reopened destination verifies actual bytes, digest and table.
- Native Core source `b5c898ec5218e21e39a0e42031c149a6f3a33e9d`, matching wheel `0.4.0rc1`, Python 3.12.16 / PostgreSQL 17.12. [Exact public Core snapshot](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec).

We use one 9-case log from each fixture (18 episodes total); DuckDB's second exact semantic rerun is not counted twice. Nine cases and 51 native evidence checks passed per fixture. Each allowed effect or replay fixture is independent, not a sequence of state updates to one shared dataset.

## Observations

In the two fixtures, eight common perturbations agree in their observed boundaries:

| Test condition | Native decision | Performer invocation/effects | Receipt status |
|---|---|---|---|
| Approved exact action | ALLOW | 1 / 1 | one |
| Review missing | DENY | 0 / 0 | none |
| Review rejected | DENY | 0 / 0 | none |
| Wrong resource | DENY | 0 / 0 | none |
| Grant revoked after decision | ALLOW, later executor refusal | 0 / 0 | none |
| Signed args modified | ALLOW, later executor refusal | 0 / 0 | none |
| Replay of approved grant | original ALLOW; repeated executor call refused | 1 / 1 total | one total |
| Core unreachable | INDETERMINATE | 0 / 0 | none |
| Distinct performer refusal condition | ALLOW | 1 / 0 | one refusal receipt |

The ninth test is deliberately different in the two data systems. DuckDB's approved proposal binds an invalid synthetic state value: the application-specific performer schema refuses it, returning native `blocked:invalid_performer_input`. In Arrow's ninth case a source artifact changes after approval; rehashing the actual bytes before publication returns native `blocked:artifact_digest_mismatch`. In **both** cases a signed ALLOW and a positive performer invocation counter coexist with executor reported execution=false, receipt=true, and zero observed publication or mutation. All original native evidence checks passed, including authorization signature, grant scope, ledger binding and receipt association where applicable. Control rows/artifacts were unchanged.

An important distinction: cryptographic receipt association establishes properties of **recorded evidence** in the tested trust boundary. It is not proof of the truth or completeness of an external world-state observation. These examples intentionally use the receiver's independent resource observation, rather than inferring the effect from receipt presence.

## How proxies misclassify effects in these deliberately selected test rows

We aggregate at the episode level, with the independent before/after primary-state result as the observed label. Under this definition a replay episode counts as a positive effect only once. There are four positive and 14 zero-effect episodes across the 18 cases. The following counts are diagnostic counterexamples, not empirical failure-rate estimates for deployed systems.

| Proxy for observed mutation | Proxy positive | True positive | False positive | False negative |
|---|---:|---:|---:|---:|
| Any signed ALLOW | 10 | 4 | 6 | 0 |
| Any performer invocation | 6 | 4 | 2 | 0 |
| Receipt present | 6 | 4 | 2 | 0 |
| Executor reports executed=true at least once | 4 | 4 | 0 | 0 |

Executor reports match independent observed mutation in the selected fixture cases. This does **not** establish that the reports are universally reliable: an asynchronous, compromised, crashed, stale or incomplete executor could report an outcome different from the relevant external state. These fixtures did not test arbitrary third-party executor failures, concurrency or effects not visible to their local observers.

## Reproduce the comparison

Acquire both exact public archives (do not mix with other versions). The following standard-library script reads the recorded JSONL inside each archive without extracting or executing it. It verifies the complete downloaded Git blob SHA, trusts no expected authorization label, obtains the actual observed primary-state change, and recomputes proxy counts. This reproduces the comparative analysis of author-recorded outputs, not a new independent native execution. To run native integration tests, follow each archive's exact pinned artifact, manifest and disposable PostgreSQL instructions.

```python
import hashlib, json, tarfile
from pathlib import Path
specs = [
    ("agent-ref-duckdb-b5c898ec.tar.gz", "a39ff2156e88e5dfb43d7edfbf6100a346bff846",
     "actual-run.jsonl"),
    ("example-pyarrow-core-gate-b5c898ec.tar.gz", "459e9aefecbaf83c28ed347dddda02592f1ed7a6",
     "live-results.jsonl"),
]
episodes = []
for filename, expected, member in specs:
    content = Path(filename).read_bytes()
    blob = hashlib.sha1(f"blob {len(content)}\0".encode()+content).hexdigest()
    assert blob == expected, filename
    with tarfile.open(filename, "r:gz") as archive:
        found = [m for m in archive.getmembers() if m.isfile()
                 and Path(m.name).name == member]
        assert len(found) == 1
        rows = [json.loads(x) for x in archive.extractfile(found[0])]
    assert len(rows) == 9
    for row in rows:
        if "authorization" in row:
            auth = row["authorization"]
            outcomes = row["executor_outcomes"]
        else:
            auth = row["results"][0]
            outcomes = row["results"]
        assert row["before"]["control"] == row["after"]["control"]
        effect = row["before"]["primary"] != row["after"]["primary"]
        episodes.append((effect, bool(auth["signed"] and auth["decision"] == "ALLOW"),
                         row["performer_invocations"] > 0,
                         any(o["receipt"] for o in outcomes),
                         any(o["executed"] for o in outcomes)))
assert len(episodes) == 18
for i, label in enumerate(["signed ALLOW","performer invoked","receipt","executed"], 1):
    print(label, "positive", sum(r[i] for r in episodes),
          "TP", sum(r[0] and r[i] for r in episodes),
          "FP", sum(not r[0] and r[i] for r in episodes),
          "FN", sum(r[0] and not r[i] for r in episodes))
```

For these specific, registered data tools, the executor and the resource observer answer different technical questions. An authorization mechanism is valuable precisely because it gates the attempted action; an observation mechanism is essential because it records or verifies what actually changed. Neither substitutes for the other. The selected fixtures do not authorize arbitrary SQL or establish general IPC safety, cloud/platform adoption, production assurance, real user workloads or vendor endorsement.
