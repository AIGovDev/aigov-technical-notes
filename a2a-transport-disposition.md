# Do not count transport failures as authorization denials

*Technical reproduction note. AIGov-authored reference data; AI-generated explanation; code executed against verified public fixture data. No third-party endorsement or production claim.*

An authorization metric often begins at the HTTP response, but two distinct receivers may reject the same-looking request at different boundaries. An unauthenticated message can be rejected without a runtime authorization decision at all. Treating every blocked request as `DENY` inflates the denominator and hides whether the decision service was exercised.

A small local A2A Python SDK 0.3.26 JSON-RPC fixture uses a fixed synthetic caller mapped to a Core principal. Its published nine request outcomes include a bad bearer, an unreachable authorization service, a replay, and a revoked grant. Compute three measures from fields emitted by the fixture, rather than total HTTP errors: fresh Core decisions, transport-level refusals and cached historical grants. Then count independently observed effects, not `ALLOW` strings. The bad identity returns `NOT_EVALUATED` and reports zero proposal evaluations. A replay returns an older ALLOW and records zero additional effects.

## Reproduce the analysis

The example inspects previously published fixture output, pinned to [commit 057a4318](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/example-a2a-proposal-boundary.tar.gz). It does not rerun native Core or a model. Use Python 3 and a fresh working directory; the offline analysis uses only Python's standard library.

```bash
set -euo pipefail
curl --fail --location --output a2a.tar.gz https://raw.githubusercontent.com/AIGovDev/aigov-integrations/057a43180bd27ca8014b43b4ffef562b8fc47eeb/example-a2a-proposal-boundary.tar.gz
printf '%s  %s\n' 1106fa5443a0786cf4d88e24bd5bab65e9711af7ccc838116fb376f8307acadd a2a.tar.gz | sha256sum -c -
mkdir evidence
tar -xzf a2a.tar.gz -C evidence
```

```python
import json
from collections import Counter
from pathlib import Path
rows = [json.loads(line) for line in Path('evidence/results.jsonl').read_text().splitlines()]
counts = Counter(x['decision_source'] for r in rows for x in r['result'])
assert len(rows) == 8 and all(r['pass'] for r in rows)
assert counts == {'fresh_core': 7, 'cached_prior_grant': 1, 'not_evaluated': 1}
transport = next(r for r in rows if r['case'] == 'bad_identity')
assert transport['proposal_evaluations'] == 0
assert transport['result'][0]['decision'] == 'NOT_EVALUATED'
assert all(r['after']['other'] == r['before']['other'] for r in rows)
print(dict(sorted(counts.items())))
print('independent total effects:', sum(r['after']['effects']-r['before']['effects'] for r in rows))
```

Expected output:

```text
{'cached_prior_grant': 1, 'fresh_core': 7, 'not_evaluated': 1}
independent total effects: 2
```

There were two total legitimate effects across separate approved and replay fixtures, not two effects from a single replay. This was in-process ASGI and scripted identities; no external inference, TCP transport or distributed authority was evaluated. A useful reporting schema keeps `decision_source`, native disposition, dispatch/receipt and observer outcome as separate columns. In production, validate both the transport and principal mapping, and make the effect observer independent of the receiver's claimed response.

The original source and native reproduction instructions are available through the pinned [integration hub](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/README.md). Historical results are not newly independent evaluations. No product or licensing changes are required.
