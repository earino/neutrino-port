# Evaluation of edition 1.0.0

## What the independent sessions saw

Four fresh AI agent contexts evaluated downloaded-format files in isolated review directories. They received representative requests, the artifact assigned to them and scope instructions. They did not receive our working conversation, the original repository as input, an answer key or the other reviews. We instructed them to use only the assigned material. These were tool-scoped exercises, not a sandbox isolation claim or a study of human subjects. The first three evaluated the initial candidate. A fourth tested the revised skill.

| Perspective and input | Observed result | Editorial action |
|---|---|---|
| Python beginner, single Markdown file | Explained slots 6, 18 and 30 with list indices, recovered the equal-capacity scheduling reversal and proposed a redacted config excerpt for an offline assessment. | Made the visit question and recurrence edit unambiguous. |
| Inference engineer and skeptical reviewer, complete ZIP | Recalculated both timing tables and replay counts. Identified the 514–516-token tail case, cache confounders and absence of score margins. Distinguished a difference between two medians from the median paired difference. | Clarified the article’s statistic, used a feasible router-tail fixture and qualified the second-token diagnosis. |
| Coding agent planning a speech encoder plus causal decoder, extracted skill | Separated source and target masks, cross-attention and cache ownership. Proposed CPU tests without claiming a real forward pass. Identified a missing transfer case. | Added case D in chapter 08 with three masks, subsampling, source edits and an executable probe. |
| Coding agent with fused QKV and a biased router, revised skill | Correctly separated shape from layout. Ran the packaged examples and an additional uneven-probability routing check. Flagged the weakness of equal probabilities alone. | Added that distinguishing check and a one-hot output-row ordering example. |

All three initial reviews identified an axis error in the original exercise. For output-major fused weights the **output rows** can be ordered by projection or by head. A one-hot input selects a **column**. We corrected it before publication.

These evaluations show that agents retrieved and transferred specific lessons. Nobody implemented a second production port in this evaluation. We have no evidence about hours of engagement, acceptance by maintainers or behavior of every chat product. A stronger follow-up would give independent teams a new model, compare against the original source alone, record which failures each catches, and ask maintainers to review the resulting patches.

## Product checks and boundaries

- Local Chromium checks covered 320, 393, 795 and 1,350 CSS pixels, article and chapter navigation, file downloads, copied values, selection fallback and reading without JavaScript. We inspected screenshots and ran axe-core on all desktop pages and selected narrow layouts. Duplicate region labels on wide tables were fixed and rechecked. This is not a full accessibility certification.
- The build check recomputes all public bytes, checks relative links and fragments, verifies each ZIP manifest, extracts the files, runs both Python examples and checks the skill name and frontmatter. We also used the Codex skill creator’s validator. No local skill installation was necessary.
- The source review matched target, draft, tokenizer and config digests to the revisions in chapter 11. Only public case IDs, counts, timing, finish reason and aggregate replay evidence are distributed. The original implementation, weight files, private traces, local directories, assistant conversation and benchmark answers are excluded.
- The assistant shortcut uses the [documented Claude Code mobile link](https://support.claude.com/en/articles/14898120-open-the-claude-mobile-app-with-a-link). Its query decodes to the displayed prompt. Automated access encountered service verification. No authenticated handoff was observed. We omitted speculative links for other clients. The file, prompt and manual selection flow are independent of any one service.
