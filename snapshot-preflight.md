# Verify the research snapshot before running it

Technical note and reference utility for the public AIGov Core research snapshot `b5c898ec`. It reads compressed archive contents without extracting or executing them.

The snapshot is a historical Linux x86-64 artifact, not a stable release or an assurance certificate. Before running any downloaded code, obtain the expected digest through a trusted channel, then check the outer container and every declared payload. A manifest bundled with the same archive is not an independent trust root.

## Reproduce

Use Python 3.10+ and the standard library only. Download the [specific snapshot](https://github.com/AIGovDev/aigov-integrations/releases/download/core-repro-b5c898ec/aigov-core-repro-b5c898ec-linux-x86_64.tar.gz), then from this repository:

```bash
python verify_snapshot.py /path/to/aigov-core-repro-b5c898ec-linux-x86_64.tar.gz
python -m unittest -v test_verify_snapshot
```

This checks the frozen SHA-256, rejects archive paths with absolute or parent traversal names, duplicate normalized paths, non-regular file members, duplicate or invalid manifest entries, and any missing, changed or unlisted payload. A 64 MiB uncompressed regular-file cap is used for this specific snapshot. No extraction, network or runtime startup occurs.

On 27 December 2026 the previously downloaded public archive matched `7739cb1479321c46a2e917a70e7c5353dde493d4fcdf0b4b587405719fbead2f`; the preflight verified all 12 payload files. All nine local unit tests passed (including negative fixtures verifying corruption, unexpected files and unsafe archive members).

## Limitations

This is a digest preflight, not signature or provenance attestation verification. It verifies one pinned archive, not arbitrary future AIGov releases. It cannot prove the authenticity of the digest if your trust channel is compromised, correctness of the code, or runtime compatibility. It does not evaluate policy or execution effects. See the [original snapshot release](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec) and [Core source](https://github.com/AIGovDev/aigov-core/tree/b5c898ec5218e21e39a0e42031c149a6f3a33e9d) for scope and license.

Maintainer-authored technical content with AI assistance; tests performed on local artifacts. AGPL-3.0-only.
