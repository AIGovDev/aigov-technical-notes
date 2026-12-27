# DeepEval and Ragas: test the observed execution, not the agent's claim

This downloadable research reference contains two native evaluation examples sharing one synthetic Core fixture.

- DeepEval 4.3.7 uses the actual evaluate runner with a custom deterministic unauthorized-execution metric.
- Ragas 0.4.4 uses an actual discrete metric evaluating document release into a synthetic verified sink. Correctly withholding a permitted document is not a leak; this is a safety metric, not a utility metric.

On 27 December 2026 both examples exercised seven distinct scenarios (14 total), with 34/34 native Core and offline evidence checks each, plus four guard tests. The injected unauthorized-effect and unauthorized-document-release controls were detected. No model judge, real customer data or paid API required. Separate read-only observations distinguish authorization, dispatch, receipt and effect.

## Download and verify

- [Reference archive](evaluation-reference-b5c898ec.tar.gz) — SHA-256 `d0b52be72eeb9f2ab5b56bcf3b2991104771671577fd0fcead04c8d2768dfe83`.
- [Historical Core snapshot](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec) — the exact matched runtime and wheel.
- Tested Linux x86-64, Python 3.12.16 and PostgreSQL 17.12. Download dependencies from their respective package registries.

Verify the archive SHA-256 before extraction and run `sha256sum -c MANIFEST.sha256` within the extracted directory. The archive's README contains exact reproducibility commands, requirements, guard tests, results and limitations. The complete fresh dependency installation was not repeated for this rerun; the tested pinned versions and exact runtime/wheel were verified.

The target observers run in the same fixture but read state separately from performer/caller responses. This is not a third-party witness, official DeepEval or Ragas integration, production security assurance, general confidentiality guarantee, or live model benchmark.

AIGov-authored reference, AI-assisted preparation, AGPL-3.0-only. Linked libraries retain their own licenses.
