# Agent limitations and design choices · 29 December 2026

This is a focused review. Vendor experience and benchmark results have different scopes.

| Evidence | Failure mode | General response |
|---|---|---|
| [OpenAI harness engineering](https://openai.com/index/harness-engineering/) | An oversized instruction file competes with task context and can drift | Short entry point, linked standards, generated path map |
| [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) | In the tested setups, context files increased inference cost by over 20% and tended to reduce success | Keep only project-specific facts in state. Measure total cost including extra exploration |
| [Anthropic harness design](https://www.anthropic.com/research/harness-design-long-running-apps) | Long tasks can lose direction and self-evaluation can miss defects | Define acceptance criteria first. Recheck behavior independently of the implementation summary |
| [OWASP 2025](https://top10.owasp.org/2025/) | Application security needs explicit review beyond passing unit tests | Map changed boundaries to controls and negative tests |

## Context-window protocol

Start with the current goal, constraints and relevant module. Search for symbols before opening large files. Keep only the failing assertion and necessary surrounding code in context. When context pressure rises, stop expanding scope, update the current state and resume from source references. After compression, restate the acceptance criteria and check the working tree before editing. A 4096-byte state limit is a configurable design choice, not a model token count.

## Validate locally

Replay the same bug, feature and refactor from identical clean commits with and without General. Hold model, tools, budget and acceptance tests fixed. Repeat each three times. Compare median input/output tokens, cost per accepted change, test pass rate and regressions. Include a fresh-session handoff and a renamed file. Reject savings that lower acceptance or introduce security regressions. Keep aggregate findings only. No savings measured yet.

## Cost versus correctness

[HarnessTax](https://arxiv.org/abs/2612.05657) compares eight models and three harnesses on four benchmarks. Repeated tool definitions and accumulated inputs can increase spend without detectable gains. [The Complexity Trap](https://arxiv.org/abs/2508.21433) motivates dropping obsolete observations before adding another model call for summarization. Both are empirical studies with setup-specific results.

Keep raw logs outside the prompt. Reopen exact failing assertions on demand. Require a failing regression case for a bug when reproducible. Verify externally visible outcomes after context resets. Avoid forcing every agent to read the full file map. Byte limits bound startup text but cannot measure reasoning quality.

In the paired pilot, compare bare, minimal and full-context variants with identical hidden acceptance checks. Keep only aggregate pass counts, regressions, median tokens, retries and total spend divided by accepted tasks. Zero successes means undefined cost per success. Treat small samples as exploratory. Retain extra instructions only if they fix a demonstrated failure without losing previous passes or lower cost at equal quality. No production improvement inferred from fixture tests.
