# A procedure for a different model

**Recommendation.** Work in small, falsifiable stages. The working document is a difference table with columns for target behavior, existing path and symbol, mathematical or layout difference, deciding test, observed result and remaining risk. Label every row **verified**, **inferred**, **unknown** or **proposed**. Revisit earlier rows when a test fails. A blocked GPU run does not block useful parser work.

## 1. Find out whether a port is needed

**Establish** the exact artifact, requested interface and gap. A family name alone does not determine file format or operators. Capture the model repo and immutable revision, file hashes, config, tokenizer, special IDs, intended hardware, context, output modes and access terms. Record the current lunatic-local remote, commit, dirty state, workspace instructions, feature graph and CI. Preserve local changes.

For a non-text input identify the frontend first. For speech, fix resampling, feature extraction, padding and valid lengths just as carefully as tokenization. See **08 D**.

**Investigate** by tracing a known model from input through generation. These are read-only starting points in a checkout with Git and ripgrep. Use ordinary file search if unavailable.

```sh
git status --short --branch
git rev-parse HEAD
git log -8 --oneline
rg -n 'enum ModelGraph|enum Backend|fn open_impl|fn eval_logits_batch' crates
rg -n 'model_type|general.architecture|from_hf_dir|is_inkling|is_dory2' crates
rg -n 'prepare_prompt|prime_prefix|reusable_prefix_len|set_prompt_hints' crates
```

**Pass or branch.** If detection, tensor mapping, math and semantics already agree, add a regression case or a recipe. If only a packaging format is missing, test an importer. If math differs, specify a new or extended model path. If access or rights are unresolved, use synthetic fixtures and public documentation. Do not fetch a gated checkpoint or execute upstream custom code on the strength of these notes.

## 2. Choose analogues by responsibility

**Establish** a precise reuse boundary. Compare the forward definition, saved state and tokenizer separately. At our revision `crates/model/src/dory2.rs` and `dory2_gpu.rs` illustrate a looped model with separate CPU/GPU work. `inkling_gpu.rs` and `serve/src/inkling_chat.rs` are useful for recurrence and protocol questions. `qwen4_gpu.rs`, `qwen4_prefill.rs` and Metal shaders in `crates/vk/metal_shaders` illustrate scheduling. `nemochonk_config.rs` and its loader path illustrate a different directory model. Inspect before reusing.

**Evidence.** Draw one layer on paper. Include normalization before or after residuals, epsilon, biases, tied outputs, activation, positions, head counts, Q/K scale, masking, routing normalization, recurrence, logits and sampling. Record where each quantity comes from in config, reference code or a distinguishing experiment.

Compare the dense decoder and bidirectional encoder exercises in **08 A–B**. Use **06** to localize disagreements and the optional package’s `examples/probes.py` to see why matching a winner is insufficient.

**Pass or branch.** Reuse an operator if input order, strides, dtype, mask, scale, state mutations and output order all match. Write a fixture that fails for the closest wrong alternative. A familiar architecture with a different softmax sink needs an explicit branch or operator. If the forward pass is undocumented, keep a list of hypotheses and the observations that discriminate them. Do not give a new model an existing name just to bypass dispatch.

## 3. Prove what the bytes mean

**Establish** a tensor ledger before allocating device buffers. For each required entry record file/shard, name, byte range, storage dtype and shape, logical shape, axis orientation, group size, scale and zero-point policy, permutation and consumer. Account for tied and intentionally unused entries. Keep a file-backed reader distinct from runtime preparation.

**Investigate.** For GGUF inspect metadata, architecture and tensor quantization independently. For a sharded safetensors model reconcile the index with all files. For a custom format bound the prefix before allocating, use checked arithmetic and validate ranges before GPU access. A byte count for a packed block includes scales and padding. For a candidate fixed-block layout, compute blocks per row using the documented tail rule, multiply by bytes per block and rows, then account for alignment. Some formats reject tails. Do not silently round.

**Evidence and branch.** Decode an independent known row by hand or with an independent scalar routine. Use a basis vector to pick an input column, a signed ramp to expose permutations and a final partial group to probe padding. Verify the last shard and, for a routed model, an expert other than zero. Duplicate names, impossible dimensions, unexpected offsets and unsupported dtypes should yield actionable errors. If rows agree but products fail, inspect transposition, scale placement, activation and accumulation. If precise decode is unknown, stop claiming numerical compatibility.

## 4. Specify memory and lifetime before optimizing

**Establish** which data is shared across tokens, layers, visits, requests and slots. Derive a budget for weights after conversion, persistent state, allocator padding, staging, scratch, logits, draft and load-time copies. A conventional uncompressed K/V estimate per visit is positions × KV heads × head dimension × 2 × bytes per element × slots, for equal K and V shapes. Sum per visit with each capacity. Adjust for quantization metadata, alignment, different K/V widths and recurrent state.

**Investigate.** Write owner, index, validity interval, reset and rollback rule for each buffer. Plot writes for an input longer than one window, including verification padding and in-flight work. Measure logged allocations, peak host memory and device budget independently. On unified memory account for shared physical pages without simply adding double-counted totals.

**Pass or branch.** Prove the smallest configuration fits before wider contexts. If it does not, reduce capacity, stream or repack only with new correctness tests. Release memory on failed setup. Reject unsupported slot counts and flags explicitly. A state-space recurrence may need a small snapshot per sequence instead of a K/V ring. A bidirectional encoder cannot generally reuse a causal prefix after new text arrives.

## 5. Build the minimum reference path

**Establish** a trusted answer without the optimized path as its own oracle. Prefer a documented reference implementation using the same weights. Pin revision, dtype, token sequence, cache policy and sampling. Save a small local trace of IDs, positions and selected per-stage values where permitted. With only a black box, query fixed histories and explicitly label the boundary beyond which you cannot observe.

**Implement** one unbatched example in a fresh state. Follow embedding → first transform → residual → one complete layer → full stack → final norm and output head. Compare a simple float or CPU path before a tiled GPU path if feasible. Keep logits callable separately from generation. Make a vertical slice reach the CLI with unsupported paths returning clear errors. Add synthetic CPU parser tests even when the real model requires a GPU.

**Pass or branch.** Match a reference next step, finiteness and agreed metrics on varied histories. If only the first token agrees, compare the first score vectors on identical inputs before blaming state or position. If the vectors agree, check position and state next. A failing first word with identical IDs calls for a first-divergence trace (**06**). If an oracle only exposes text, build independent operator checks and disclose the weaker gate.

## 6. Connect the real serving surface

**Establish** that a real request follows that exact path. Wire model discovery, type selection, safe defaults, startup information, context checks, tokenizer and chat template, stop behavior, streaming and completion accounting. Audit every match on graph variants and every capability advertised by CLI, model listing and server. Respect platform feature guards. Extend shared code narrowly and test the old dialects.

**Evidence.** Compare an encoded request and a direct ID replay for the same content. Capture response finish reason, reported input/output counts, cached count, and first visible text. Try empty content, literal control markers, multi-turn history, a request one token over capacity, early cancel and a subsequent clean request. Probe all API modes you intend to claim.

**Pass or branch.** If raw IDs pass and chat fails, diff byte strings, special IDs and generation headers first. If HTTP reports hits for invalid state, fix accounting and reuse together. The existence of a generic `eval_logits_batch` fallback does not prove a fast segmented implementation. If decisions are supported, test suffix order, prefix immutability and subsequent chat. Do not advertise batching, tools, images or multi-slot use without evidence.

## 7. Accelerate one dependency at a time

**Establish** the limiting phase with the procedure in **07**. Keep the known-good binary. Form one hypothesis with a predicted signal, a matched control and a rejection condition. Start with one projection or the longest expensive section. Keep weights, dispatch shape, math and input fixed except for the factor under test. Trace the updated operation through the next residual or router. Measure full requests again.

**Pass or branch.** Reject speed evidence for paths that break an invariant. If a matrix screen improves but user latency does not, count packing, padding, dispatches, host copies and tail work. If only warm prompts win, present a cache result. If decode regresses, show the trade and consider a separate narrow kernel with the same numerical tests. Add a draft only after the target is stable. Skip it if the architecture or workload offers no credible gain.

## 8. Transfer the result to a maintainer

**Establish** that another person can build, verify, challenge and back out the contribution. Use **09** for the test matrix and PR. Compare failing tests with an unmodified checkout of the exact base under matched conditions. Inspect the final diff including generated files, build dependencies and hardware-specific assumptions. Keep unpublishable traces, example replies and checkpoint files out.

**Pass or branch.** A reviewer should be able to repeat the smallest proof without the large weights and know exactly what requires them. If a platform is untested, say so and preserve a safe guard. If the patch changes unrelated behavior, isolate it or explain the dependency and add coverage. A clean branch, proposed body and test report are useful deliverables even without publication permission.
