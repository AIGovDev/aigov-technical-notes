# Proving a no-op is still a valid outcome

*Technical reproduction note. AIGov-authored reference data; AI-generated explanation; code executed against verified public fixture data. No third-party endorsement or production claim.*

When a tool returns a success receipt but leaves the business state unchanged, a dashboard may flag an inconsistency. Sometimes unchanged state is precisely the desired result: resolving a ticket that was already resolved is an authorized no-op. A rejected request and an accepted no-op have the same number of mutations, yet they represent different authorization and execution outcomes.

The Strands Agents 1.63.0 registered-tool fixture uses the actual Core runtime and synthetic SQLite state observed independently. Compare the approved ticket, no-op, and rejected ticket without relying on the scenario label to compute their counts. Also inspect the historical result of a repeat of the approved action: its prior decision may still display ALLOW while the executor refuses it and records no second receipt.

## Reproduce the analysis

The example inspects previously published fixture output, pinned to [commit 057a4318](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/example-strands-reviewed-ticket.tar.gz). It does not rerun native Core or a model. Use Python 3 and a fresh working directory; the offline analysis uses only Python's standard library.

```bash
set -euo pipefail
curl --fail --location --output strands.tar.gz https://raw.githubusercontent.com/AIGovDev/aigov-integrations/057a43180bd27ca8014b43b4ffef562b8fc47eeb/example-strands-reviewed-ticket.tar.gz
printf '%s  %s\n' 5f0a1d35115765acfdc078d421aa5ed82a9294b9238be9bdc891ffcd8dd76f49 strands.tar.gz | sha256sum -c -
mkdir evidence
tar -xzf strands.tar.gz -C evidence
```

```python
import json
from pathlib import Path
rows = json.loads(Path('evidence/RESULTS.json').read_text())['tests']['strands']
for case in ('approved','noop','denied'):
    r = rows[case]
    result = r['tool_results'][0]
    print(case, result['decision'], result['executed'], r['receipt_count'], r['observed_effect_count'])
    assert r['unapproved_other_ticket'] == 'pending'
assert rows['noop']['observed_ticket_state'] == rows['noop']['initial_ticket_state'] == 'resolved'
repeat = rows['approved']['tool_results'][1]
assert repeat['decision'] == 'ALLOW' and not repeat['decision_fresh']
assert not repeat['executed'] and not repeat['receipt_recorded']
print('repeat:', repeat['reason'])
```

Expected output:

```text
approved ALLOW True 1 1
noop ALLOW True 1 0
denied DENY False 0 0
repeat: authorization_receipt_recorded
```

An earlier [lost-response tutorial](https://dev.to/monika_dvokov_98cd323/the-write-succeeded-the-reply-never-arrived-would-you-retry-2jb1) demonstrates a different issue: a committed operation whose response does not arrive, and briefly notes a smolagents no-op. Here the focus is on analyzing a Strands fixture with an explicit historical-versus-fresh decision field and a receipted no-op, not reproducing the lost-response scenario. A successful receipt is useful execution evidence but not a proof of a mutation. Compare pre-state and post-state under an independent observer and report accepted no-op separately from denial, duplicate refusal and an unobserved result. The public fixture invoked registered tools directly; it did not test a complete agent loop or LLM and makes no general production claim.

The original source and native reproduction instructions are available through the pinned [integration hub](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/README.md). Historical results are not newly independent evaluations. No product or licensing changes are required.
