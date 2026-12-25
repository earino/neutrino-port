# From a working branch to a reviewable change

**Historical evidence.** The published proposal has three commits covering the backend, integration, and benchmarks plus the recipe. In total 15 files, 4,042 additions and 13 deletions. The independent backend is substantial. The changes to existing model dispatch, tokenizer and chat rendering are narrow. Other models’ GPU kernels were left alone. A reviewer can read the model without the server, then inspect each shared branch, then reproduce the tests.

## What came from the project

At our revision inspect root `AGENTS.md`, the workspace manifests, `.github/workflows/ci.yml`, `recipes/` and comparable PRs. Always reread those in the current repository. Local instructions and supported targets change. The repository’s guide for **segmented decision batching** is particularly specific. It is not a universal architecture for new engines.

- A batch scorer must isolate suffixes and keep prefix state read-only. Distinguish exact-prefix priming from next-logit paths that need an uncached final position. Guard unused frame words on ordinary runs.
- Protect live sliding-window rows. In the guide’s segmented scheme the packed suffix total cannot exceed ring capacity minus the live window. Do not mix segment lengths across thresholds that change reduction shapes. Follow the project’s multiple-item guard on eager decision priming.
- When changing a shared frame or shader ABI, update the corresponding Metal and Vulkan paths and affected variants together. Keep the safe sequential fallback. The Neutrino implementation has its own Metal kernels and takes a sequential fallback for batch scoring. We did not add a segmented path to it.
- Test sequential equivalence, reversed order, an unchanged prefix, multiple sub-batches, zero/one suffix, context overflow, singleton tails and chat after scoring. Look up the current per-engine numerical checks directly. Do not copy a tolerance from an unrelated test.

**CI evidence.** GitHub’s macOS Metal and Linux Vulkan/CUDA jobs passed for the submitted head. A runner can skip GPU work it cannot execute. The M4 Max full workspace comparison was different. The branch had 846 passes, 3 failures and 77 ignored. The unchanged base had 840 passes, 4 failures and 71 ignored. All three branch failures also occurred on the base.

| Test target | Observation on both revisions |
|---|---|
| `qwen35_ops` | GQA 8/2 error 0.03534756, limit 0.02 |
| `all_engines_batch_parity` | Qwen35Metal sequential difference 0.005428314, limit 0.005 |
| `moe_streaming_http` | Qwen4 fixture had 128-wide Q4K expert rows where the backend required a multiple of 256 |

A cancelled prefill affected one additional HTTP prefix test on the base. It passed in isolation and on the branch. This does not prove a fix. We left other models and their thresholds alone. All ten Neutrino model tests (including six normally ignored hardware checks) and seven selected server tests passed separately on the Mac.

## Reproduce the historical checks

These are revision-specific commands to review before use. The model tests expect a local directory with the target, v4 draft, config and tokenizer. They can allocate many GiB. Never assume a checkpoint can be downloaded or redistributed. The recipe and script in **11** provide exact filenames, client options and public input digests.

```sh
cargo build --release --locked --features metal --bin lunatic-local --bin perf_neutrino
cargo check --release --locked --features metal --bins
cargo test --locked -p model --lib --no-default-features neutrino::
cargo test --release --locked -p model --lib --features metal neutrino:: -- --include-ignored --test-threads=1
cargo test --release --locked -p serve --lib --features metal inkling
CARGO_PROFILE_DEV_DEBUG=0 cargo test --workspace --locked --features metal --no-fail-fast
```

`perf_neutrino` takes the target file path and one JSON array `[prompt_ids, continuation_ids]` per standard-input line. For this runner the prompt is nonempty, continuation has at least two IDs and combined length is at most 2,048. Use fresh, authorized reference sequences. The evaluator reads full logits and checks finiteness. Its speeds cannot replace HTTP results. The HTTP workload client takes local input and output paths, server ports, seed, caps and optional LongBench tasks. It refuses to overwrite a run. Try the package's offline examples first if the artifacts are unavailable.

## A review format that worked here

**Recommendation, not a repository mandate.** We followed the three-level description used in PRs #117 and #100. Make each level useful to someone who stops reading there. A ready-to-fill outline:

```text
## TL;DR
Adds [model + checkpoint] for [platform]. [Largest measured benefit].
[Most important trade-off or unsupported feature].

## High-Level Summary & Critical Numbers
Build, reference revision, device, memory, flags, paired sample sizes.
Workload | Metric and unit | Baseline | Candidate | Direction
First text, generation and end-to-end results. State cache differences.
Numerical disagreements, capacity, scope and untested hardware.

<details>
<summary>Technical Details &amp; Verification Matrix</summary>

1. File map, shared changes and state ownership
2. Reference protocol, exact commands and public fixtures
3. Checks run, skipped, failed on base and failed only here
4. Alternatives rejected, remaining risks and reviewer focus

</details>
```

## Before handing off

- [ ] Trace the current default branch. Record the base and candidate SHAs. Resolve conflicts without discarding other architectures. Recheck all matched arms and changed interfaces.
- [ ] Provide a small, independent parser or operator test, an optional hardware test and a user-facing smoke test. Keep failures meaningful when hardware is absent.
- [ ] Audit dependency, memory, feature and packaging changes. Inspect the complete diff and staged files for secrets, local paths, weights, unlicensed code, traces and generated user content.
- [ ] Pin the benchmark cases and explain what was actually timed. Publish failures as well as wins. Give reviewers one command or fixture that could disprove the central claim.
- [ ] Separate code needed to run the model from optional profiling and discarded experiments. Write commit messages that explain why. Include setup and limitations in a recipe.
- [ ] Confirm permission before pushing, opening a PR or contacting maintainers. After authorized submission check the live head, rendered details, CI and mergeability. Approval and merge are separate decisions.
