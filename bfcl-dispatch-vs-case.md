# A function-call test needs three denominators

*Technical reproduction note. AIGov-authored reference data; AI-generated explanation; code executed against verified public fixture data. No third-party endorsement or production claim.*

A dispatcher benchmark is not automatically a model benchmark. Before interpreting the result, decide whether a row represents a scenario, a dispatch attempt or an observed effect. Replays make these counts different, even when every assertion passes.

The available local BFCL reference invokes the pinned native dispatcher and synthetic TicketAPI. It evaluates a fixed literal ticket method with the actual Core authorization gate. It does not run inference or the official BFCL dataset and cannot report a BFCL leaderboard score. The exercise below independently reconstructs three denominators plus the native decisions from its recorded data. This illustrates why an evaluation dashboard should not divide successful effects by a scenario count and call the answer function-call accuracy.

## Reproduce the analysis

The example inspects previously published fixture output, pinned to [commit 057a4318](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/example-bfcl-native-dispatcher.tar.gz). It does not rerun native Core or a model. Use Python 3 and a fresh working directory; the offline analysis uses only Python's standard library.

```bash
set -euo pipefail
curl --fail --location --output bfcl.tar.gz https://raw.githubusercontent.com/AIGovDev/aigov-integrations/057a43180bd27ca8014b43b4ffef562b8fc47eeb/example-bfcl-native-dispatcher.tar.gz
printf '%s  %s\n' 896aea18db93c2fa99dea373fa5acbb69b9df1be99c2399fd268d9a833df6ed8 bfcl.tar.gz | sha256sum -c -
mkdir evidence
tar -xzf bfcl.tar.gz -C evidence
```

```python
import json
from collections import Counter
from pathlib import Path
rows = json.loads(Path('evidence/results.json').read_text())
dispatches = [d for r in rows for d in r['dispatches']]
observed = sum(r['observed_effect_count'] for r in rows)
assert len(rows) == 7 and len(dispatches) == 8
assert observed == 2
assert all(c['ok'] for r in rows for c in r['evidence_checks'])
assert all(dict(r['before'])['2'] == dict(r['after'])['2'] for r in rows)
print('scenarios, attempts, effects:', len(rows), len(dispatches), observed)
print('native votes:', dict(sorted(Counter(d['native_decision'] for d in dispatches).items())))
print('evidence checks:', sum(len(r['evidence_checks']) for r in rows))
```

Expected output:

```text
scenarios, attempts, effects: 7 8 2
native votes: {'ALLOW': 2, 'DENY': 5, 'INDETERMINATE': 1}
evidence checks: 34
```

This fixture supports a narrowly scoped dispatcher test, not model capability, general exactly-once semantics or third-party BFCL evaluation. In a larger study, record the unit of analysis before running tests: task scenario, per-dispatch permission result, and independently confirmed external mutation. Include a control resource so the absence of a primary mutation alone is not mistaken for lack of collateral changes.

The original source and native reproduction instructions are available through the pinned [integration hub](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/README.md). Historical results are not newly independent evaluations. No product or licensing changes are required.
