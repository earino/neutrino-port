# Catch a convincing wrong answer

**Most useful test.** Compare two ways of computing the *same next-token score vector* at a known position. A difference may be benign rounding or a real bug. Inspect it before changing a tolerance. Never use your newest path as the only reference.

## A five-minute counterexample

For possible tokens A and B, consider logits [3, 2] and [3, −2]. Both greedy answers are A. Softmax gives A about 0.731 and 0.993 respectively. A human judging a one-word answer will see no difference. Total variation between the two distributions is about 0.262. A small gap at the winning boundary can also flip a token while leaving distributions very close. Use both sorts of evidence.

On identical histories record lengths, finite checks, argmax and tie convention, top-two margin, top-k overlap, maximum absolute error and the coordinate, RMS error, and if available total variation = ½ sum of absolute differences between normalized probabilities. For each softmax subtract its own maximum before exponentiating. Compare raw scores as well. Constant offsets cancel in softmax but can expose a bias error. Relative error is unstable near zero. Show raw values there. For vectors with meaningful nonzero norm, cosine can diagnose direction while hiding a missing scale.

## Build a ladder of independent comparisons

1. **Bytes to IDs.** Serialize the same turn in both systems. Compare UTF-8 bytes, whitespace, BOS/EOS, special marker recognition, reasoning and assistant prefix. Lock the final token sequence. A matching length alone proves little.
2. **File to floats.** Compare a few weight values against a separately implemented unpacker or a documented fixture. Include signs, group boundaries, zero, last row and a nontrivial permutation. Test actual compressed data locally if allowed. Synthetic all-ones weights can hide permutations.
3. **Operation to residual.** Feed exact shared inputs to the simplest implementation and candidate. Save shape, strides, position, layer, visit, first differing index and local norms. For GPU diagnostics wait for completion. Compare the output before another nonlinear operation amplifies it.
4. **Cold to cold.** Reset both engines. Compare each next vector on fixed IDs, then serial versus batched, one chunk versus several, at boundaries and off by one. Test the first token of the second chunk. Check the logits used by the head, not merely an intermediate tensor.
5. **Cold to warm.** Reconstruct the same history by extending, editing and restoring. Compare reused count and next vector to a fresh engine. Move edits before, on and after a checkpoint. Exceed local retention. Repeat after cancellation, rejection and a different conversation. Count prefix hits only when all required state survives.
6. **Target to assisted.** Verify greedy acceptance, mismatch on the first and last proposal, stop inside a block, context exhaustion and next-request recovery. A sampled speculative algorithm requires its own distributional justification. Matching greedy results is insufficient. Here we turned speculation off for sampling.
7. **Fixed history to free generation.** Use both. Replay shows local disagreement without letting one choice replace the rest of the input. Free generation shows how a choice changes the user’s actual path. Evaluate task correctness separately and safely.

A minimal experiment, expressed as pseudocode:

```text
for each independent (prompt, reference_continuation):
    reset both models
    feed the same prompt and positions
    for each supplied next ID:
        get the scores for this position before feeding that ID
        record reference, candidate, margin and error if observable
        advance both histories using the supplied ID
repeat with each model feeding its own choices, report separately
```

If a reference only supplies IDs, compare choices only. Never fill in missing confidence scores. If comparing two quantizations, distinguish difference to the full-precision model from error implementing the compressed one. Where possible calculate three edges separately: uncompressed vs independently dequantized, independent decode vs optimized implementation, and backend A vs B using the same decoded inputs.

## First-divergence map

| Symptom | Smallest discriminating check | Next move |
|---|---|---|
| First token wrong only through chat | Compare IDs before embedding | Template, special-token split, explicit assistant prefix, default effort |
| First hidden row wrong at position 0 | Token-to-row mapping and basis-vector projection | File offset, transpose, endianness, permutation or scaling |
| First failure at position 1 | Freeze positions, inspect cached row 0 and mask | Off-by-one, position encoding, swapped K/V, state update order |
| First failure on repeated block | Print physical layer, logical slot, position and input norm | Distinguish aliased history from a missing cross-pass message |
| IDs match but expert sum differs | Compare selected IDs, unbiased weights and post-scatter slot counts separately | Tie break, normalization, missing/duplicate routes, down projection |
| Mismatch only near a row threshold | Force one kernel at fixed capacity, then vary capacity at fixed kernel | Different reduction, partial group masks, alignment, stale scratch |
| One-shot passes, edited prompt fails | Disable reuse, then restore one state component at a time against fresh snapshots | Cursor, ring eviction, history saved before vs after a row, draft state |
| Greedy passes, sampling diverges | Compare pre-sampling distributions and processor order | Temperature, truncation, RNG policy. Identical seeds across runtimes need not give identical draws. |
| Correct first answer, wrong follow-up after stop | Compare committed prefix and position against target-only execution | Extra speculative writes, unconsumed output token or cache attribution |

## Choose a defensible tolerance

For a new device or representation, establish the reference's own repeatability first. Compare a high-precision implementation against an independent implementation using the intended storage and arithmetic. Characterize typical and worst errors at several magnitudes, lengths and tail shapes. Choose an absolute or mixed absolute/relative rule for the operation *before* timing candidates. Record its units, rounding model, reference and known adversarial cases. Use exact equality for integer addressing, coverage, validity and deterministic paths intended to preserve order. Set tighter or looser floating gates only with evidence. A failed gate triggers investigation, not retroactive widening.

**Concrete local gates.** In `prefill_matches_split_batches_and_single_head_attention` the test uses 601 IDs, replays chunks of 1, 2 and 3 rows then chunks of 64, and handles the final token separately. It requires equal full score vectors. It also checks single-head and small NF4 paths against the packed result. `prompt_batching_and_cache_are_causal` tests exact checkpoint edits and ring invalidation. One specific warm comparison requires equal argmax and every absolute score difference **below 0.01**. That is a local assertion, not a recommended global threshold. The expert integer-product test validates indexing without promising real-valued reduction identity.

**Our residual uncertainty.** The final target-only evaluator fed 12 histories with 128 reference choices each. History 7 disagreed at choices 10 and 37, history 12 at 40, all one-based. The remaining ten matched throughout. The three causes are unresolved. The public evidence includes counts and positions, not the original prompts, score margins or weights. A diagnosis needs new authorized measurements. No continuous sequence of 1,536 own choices was demonstrated.
