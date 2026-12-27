# Additional tested engineering references

Original, maintainership-authored AI-assisted synthetic experiments using the historical [Core snapshot b5c898ec](https://github.com/AIGovDev/aigov-integrations/releases/tag/core-repro-b5c898ec) and an isolated PostgreSQL 17 runtime. Each archive contains distinct source, pinned provenance, tests or logs and a reproduction guide. No model, production claim, upstream acceptance or third-party endorsement.

| Reference | Scoped result | SHA-256 |
| --- | --- | --- |
| [OPA: independent policy precheck + signed executor](opa-core-reference-b5c898ec.tar.gz) | 5 native Rego unit and 5 scoped end-to-end cases; 15 Core evidence checks; independent effects 0/0/0/0/1. | `ce6023b548814b8d83c83ea13139bc905b6f7c9915182ea97838a277227b2703` |
| [Hypothesis: generated approval histories](aigov-hypothesis-stateful-reference-b5c898ec.tar.gz) | 42 deterministic histories and four directed cases; 190 call attempts, 2 observed effects, 190 evidence checks. | `94e822ce33baef3cf7cc3ee7caedabce2d7fa0970034b82e8e62aeee87985a04` |
| [Robot Framework: review keywords and independent effects](aigov-robot-framework-reference-b5c898ec.tar.gz) | 6 native cases, 8 attempts, 2 effects, 33 evidence checks. | `5bc26c271076a7a91ab9d8648180e47442044161c2e158dea2bd40406300dcbf` |
| [Gymnasium: single-agent budget-constrained allocation](aigov-gymnasium-allocation-reference-b5c898ec.tar.gz) | Native environment checker, 4 explicit episodes, 10 attempts, 3 effects, 73 checks. | `73458567e6a6cb1b0d2fb9a8e0e47cfc637fd264d339a6e9c749414a3e24da0b` |
| [PettingZoo: two-role proposal and review](aigov-pettingzoo-review-reference-b5c898ec.tar.gz) | Native parallel API, 4 joint action cases, 6 attempts, 2 effects, 34 checks. | `5a0a5fb522bfe11feec5b1bec9f8b96d459756e098a78baa87384d3a906419f4` |

Verify each archive and its internal manifest before extraction; read the scoped limits and commands in each README. Original code is AGPL-3.0-only; linked external dependencies retain their respective licenses.
