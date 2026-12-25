# Try a different architecture

These are **constructed exercises**, not reports of ports. Give the reader the question before the answer. A useful answer changes the plan when an assumption changes. Numbers below are fixture inputs or analytical consequences.

## Case A · The file looks familiar

A new text decoder has 24 distinct layers, width 2,048, 16 query heads, four KV heads, head width 128, rotary positions, dense gated MLPs and a tied output head. It is delivered in two safetensors shards. There is no separate output tensor. A volunteer suggests copying the 24-weight Neutrino loader. Where do you start?

**First pass.** Find the exact upstream forward function and tokenizer. Check whether a supported dense decoder can express the head mapping, rotary convention (base, scaling, interleaving and fraction), normalization location and epsilon, gate order, biases, residual path and output tying. Obtain a real key list, shapes, storage types, shard index and reference IDs. If a current loader plus metadata already supports it, demonstrate that first. The number 24 alone is immaterial. There is no basis for adding recurrent visits, FV51 unpacking, routing or draft heads.

**Concrete ledger.** Assuming weights stored output-major, separate Q/K/V shapes should be [2048,2048], [512,2048], [512,2048]. A fused [3072,2048] array has the right total but does not tell you whether output rows are grouped by head or concatenated by projection. A one-hot input picks a column and reveals the ordering of the output rows. Give each head a distinct value to catch a swapped group. Confirm tying explicitly before aliasing the embedding rows as output. If tying is false, a missing head is a load error. Test a missing second shard and a duplicated key before using a GPU.

**Budget.** For full causal attention, FP16 K and V and one slot, each position costs 24 × 2 × 4 × 128 × 2 = 49,152 bytes for K/V. At 8,192 positions this is 384 MiB before allocator, weights and scratch. A different KV dtype changes the estimate. A sliding window changes which positions count. Neither makes a 384 MiB machine sufficient.

**Acceptance.** Compare a one-layer CPU reference on positions 0 and 1, check the last head of each group, then check full logits, short and split prompts, context limit and an exact extension. First-row success followed by diverging later positions points to rotary layout or offsets as well as caching. Disable caching and recompute first. No checkpoint is needed to test the synthetic ledger. Real compatibility remains unknown until the approved artifact is exercised.

## Case B · A classifier that reads both ways

A document encoder attends to every unmasked token and emits one pooled embedding. Can a chat generator’s fast prefix path speed up repeated edits?

**Counterexample.** Use two valid input values [2, 6] with uniform attention. Row zero averages to 4. Append 10 as a third valid token and it becomes 6. Reusing the first row is already wrong. With the third token masked, it should stay 4. This distinguishes padding and causal masks. A decoder’s invariance test is backwards for this model.

**Plan.** Identify the correct task contract first. Check whether the current repository has an embedding or classification path. If it lacks one, discuss API scope before wiring a chat endpoint. Trace segment IDs, pooling, truncation, mask, padding side and output normalization. Compare per-token states plus pooled results, batch padding invariance and cosine **and** magnitude. Measure sequences/s or input tokens/s at fixed lengths and batch size, latency and memory. Skip next-token replay, draft, EOS generation and causal prefix claims.

## Case C · State without attention

A causal model has a linear recurrence hₜ = aₜ hₜ₋₁ + bₜ xₜ and a short convolution. Imagine a = 2, b = 1, h₀ = 0 and inputs [1, 3, 5]. States are [1, 5, 15]. Change the second value from 3 to 4, giving [1, 4, 5]. A correct continuation from the first boundary reaches 17. Reusing the old second boundary still gives 15. A rollback must restore the recurrent value and any convolution taps at the same position. There may be no K/V cache.

**Plan.** Implement a serial reference, test a reset between independent samples, compare a parallel scan across uneven partitions, test a rejected step and verify the next accepted step. If parameters vary by input, caching a single transition matrix is suspect. A parallel scan may reorder floating operations. Derive error gates from that recurrence and precision. Report state bytes per sequence and cost to snapshot independently of attention.

## Case D · Audio in, text out

A speech encoder downsamples a sequence, attends both ways and conditions a causal text decoder. The following **toy** definition picks every other frame starting at zero. For L valid frames the count is ceil(L/2). Real convolutions need their own kernel, stride, dilation and padding formula. Fix sample rate and preprocessing before inspecting decoder scores.

Give a batch item five valid frames [2, 0, 6, 0, 10] plus padding [0, 999]. Stride two leaves three valid source positions and a padded fourth. Use two target values [3, 9] and uniform scores. Now test three different masks.

- Encoder self-attention averages all valid source positions. Even row zero sees 6. With only three original valid frames, it would see 4.
- Decoder self-attention sees only the target prefix. First row 3, second row 6. Changing 9 must leave the first row alone.
- Cross-attention has **two queries by three valid keys**. Each query sees all valid source rows, so both averages are 6. A triangular text mask copied to this operation would produce 2 then 4 when using the downsampled values directly as test keys and values.

These are isolated operator fixtures, not a forward pass through a trained encoder. Hide the 999, vary padding and test just before and after stride boundaries. With unchanged text but the final valid source frame changed from 10 to 16, the source mean becomes 8. Invalidate encoder outputs, projected cross-attention K/V and any dependent text state. A text-only cache key would silently reuse 6. See the executable toy in the package’s `examples/probes.py`.

Trace exactly where cross-attention is inserted. “Every third layer” alone is ambiguous without an index origin. For a tied output, compare lookup and projection against the same embedding values, including the tokenizer’s vocabulary order. With only a design, these tests specify behavior. They cannot establish actual checkpoint compatibility.

## An exercise for a real candidate

Start a one-page port record and leave evidence gaps visible.

```text
Target revision / artifact hashes / allowed use
Current engine revision / device / build features
Input bytes and IDs / output contract / position semantics
Reference access and first observable stage
Closest existing path / one behavior that rules out a blind alias
Required tensors / physical layout / logical consumer / independent check
State owners / valid range / reset and rollback
Smallest counterexample / expected result / observation
Correctness gate / reasons for that gate
Paired performance control / excluded conditions
Unsupported capabilities / next decision / who can authorize it
```

If the only input is a model name, a valuable first deliverable is a short list of competing explanations and the single config excerpt that would decide between them. Name precisely which conclusions are provisional.
