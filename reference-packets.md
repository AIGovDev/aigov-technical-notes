# Verified native runtime reference packets

The following eight distinct downloadable research references were revalidated with the [public historical AIGov Core binary and SDK](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec) (source b5c898ec5218e21e39a0e42031c149a6f3a33e9d). These are AIGov-maintained references and not official integrations or endorsements.

Every archive contains its own README, dependency/version information, executable example, recorded results, license and SHA-256 manifest. The examples use disposable test infrastructure and synthetic data; do not generalize to production or claim whole-agent containment. The archives are bundled by distinct shared harness, not counted repeatedly by supporting files or framework names.

| Reference and result | Boundaries |
|---|---|
| [DeepEval and Ragas](evaluation-reference.md) — [archive](evaluation-reference-b5c898ec.tar.gz): 14/14 cases and 68 evidence checks; injected unauthorized controls detected | Actual evaluate runner/discrete metric; scripted state observations; no LLM judge |
| [Agno](agno-reference-b5c898ec.tar.gz): 9/9 cases and 45 evidence checks | Actual FunctionCall invocation, not a full agent/model evaluation |
| [DSPy and OGX](dspy-ogx-reference-b5c898ec.tar.gz): 14/14 cases and 68 evidence checks | Actual DSPy ReAct with scripted dummy LM; actual OGX tool routing + loopback MCP provider, not a broader server |
| [CloudEvents and AsyncAPI](agent-ref-cloudevents-asyncapi-b5c898ec.tar.gz): 16/16 native scoped cases in two paths; 82 evidence checks, 17 guard tests | CloudEvents SDK and native receiver; schema wrapper and actual AsyncAPI parser, no broker/gateway |
| [PostgreSQL RLS](agent-ref-postgresql-rls-b5c898ec.tar.gz): 9/9 cases, 54 evidence checks, 17 guard tests | Actual PostgreSQL 17.12 actor/observer roles, cross-tenant read/update controls and stale revision refusal; disposable local instance |
| [Ansible](example-ansible-core-reference-b5c898ec.tar.gz): 6/6 collection engine checks, 3/3 Core cases and 15 evidence checks | Native localhost task execution including check mode; no external infrastructure |
| [MLServer](example-mlserver-core-reference-b5c898ec.tar.gz): 7/7 actual HTTP scenarios and 34 evidence checks | Actual local MLServer V2 endpoint, synthetic model workflow |
| [Seldon manifest intent](example-seldon-core-reference-b5c898ec.tar.gz): 7/7 local native Core cases and 34 evidence checks; exact upstream schema validation | Local manifest intent only; no Seldon controller, cluster execution or deployment; BSL source excluded |

## Integrity and reproduction
Download one archive, compare its outer hash against the list below through a trusted channel, and extract to a fresh folder. Verify the archive-specific manifest and follow its README to run the test. The tests use separately observed target state where applicable; verification is not a general guarantee of external effects. Some dependency sets were reused with installed-byte or version checks; the specific README distinguishes fresh installation from reuse. A compatible local PostgreSQL 17 toolchain and pinned historical Core artifact are generally needed; consult each packet.

```text
f025c0e7326cbd958c2439ab8e24a38c202304482fac043707f5bf21ee953266  agent-ref-cloudevents-asyncapi-b5c898ec.tar.gz
1410cf3c695cb810b5eb31dc8db05efde22555ca1f8b7ba035f1192b29fc0d18  agent-ref-postgresql-rls-b5c898ec.tar.gz
3055a113ea4f449bd74f8bff1d4c3fbec087fa3ea7b9fb348ca5bd148266ca02  agno-reference-b5c898ec.tar.gz
660412d6a56e8642b54880d8a7a02c41116943750357e20c73823364643f6bbc  dspy-ogx-reference-b5c898ec.tar.gz
d0b52be72eeb9f2ab5b56bcf3b2991104771671577fd0fcead04c8d2768dfe83  evaluation-reference-b5c898ec.tar.gz
647640cd8c6a435dfc167f780f438cfc3b7555204eb9af9a9dfa38a62c53ee3b  example-ansible-core-reference-b5c898ec.tar.gz
901891cffff563edb1b3282529c5ac50b867e9f26facadb9578625201390a7d0  example-mlserver-core-reference-b5c898ec.tar.gz
710418eea4b2d8eb7601451765b7427cad839f5636157ede7f25cf85dad73feb  example-seldon-core-reference-b5c898ec.tar.gz
```

All examples are AGPL-3.0-only. Linked frameworks and their components retain their own licenses. Maintainer reproduction, with disclosed AI assistance; no third-party adoption, partner status, or academic peer review is claimed.
