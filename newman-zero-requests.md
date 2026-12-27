# A green API test that sent zero requests

*Technical reproduction note. AIGov-authored reference data; AI-generated explanation; code executed against verified public fixture data. No third-party endorsement or production claim.*

A CLI can exit zero while a collection's guard rejects all network requests. That may be desirable for an out-of-scope environment, but an ordinary smoke test must not treat a zero-request run as a passing API contract. The expected behavior depends on which test you are running.

The pinned local Newman 6.2.3 fixture performs seven actual HTTP requests with eleven assertions against the native Core binary. A separately executed canary supplies a disallowed base URL; its global guard suppresses all traffic, and the canary confirms zero calls. A zero exit in the latter run is not evidence that the actual API was tested. Use two different report predicates, based on the request/response counts and on the canary, rather than checking CLI status alone.

## Reproduce the analysis

The example inspects previously published fixture output, pinned to [commit 057a4318](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/examples/postman/TEST_RESULTS.json). It does not rerun native Core or a model. Use Python 3 and a fresh working directory; the offline analysis uses only Python's standard library.

```bash
set -euo pipefail
curl --fail --location --output TEST_RESULTS.json https://raw.githubusercontent.com/AIGovDev/aigov-integrations/057a43180bd27ca8014b43b4ffef562b8fc47eeb/examples/postman/TEST_RESULTS.json
printf '%s  %s\n' 6fcafce090ed310760f7cb424c6080a083bf4835dd262f5482c8bbaf771d3d49 TEST_RESULTS.json | sha256sum -c -
```

```python
import json
from pathlib import Path
x = json.loads(Path('TEST_RESULTS.json').read_text())
native = x['native_core_run']; canary = x['local_canary_guard']
assert native['exit'] == 0 and native['failures'] == 0
assert native['request_stats']['total'] == 7
assert native['assertion_stats']['total'] == 11 and native['assertion_stats']['failed'] == 0
assert [r['status'] for r in native['executions']] == [200]*6 + [401]
assert canary['calls_received'] == 0 and canary['request_stats']['total'] == 0
print('native contract:', native['request_stats']['total'], 'requests;', native['assertion_stats']['total'], 'assertions')
print('out-of-scope canary:', canary['exit'], 'exit;', canary['calls_received'], 'calls')
```

Expected output:

```text
native contract: 7 requests; 11 assertions
out-of-scope canary: 0 exit; 0 calls
```

The last native HTTP 401 is the expected wrong-token control, not a failed authorized action. This is a loopback contract test of historical evidence inspection and synthetic event ingest, not proof of permitted execution or hosted API security. Make the test runner fail its normal contract path when no expected requests execute. Test the scope guard on a dedicated local canary instead; never probe an actual external endpoint using credentials.

The original source and native reproduction instructions are available through the pinned [integration hub](https://github.com/AIGovDev/aigov-integrations/blob/057a43180bd27ca8014b43b4ffef562b8fc47eeb/README.md). Historical results are not newly independent evaluations. No product or licensing changes are required.
