# Experiments still worth doing

**These are hypotheses and proposals. No results are implied.** A useful next experiment can end with a decision to leave the code alone.

## Why did the three reference choices differ?

Recreate approved fixed histories with full reference scores if available. Record the top-two margins, identities and total variation at mismatches. Force a scalar projection, identical KV representation and the same chunking one factor at a time. At the earliest differing layer compare pre- and post-routing activations. A large margin would challenge a simple rounding account. If only the winning ID is observable, the margin hypothesis remains untested.

## Can short generation recover without splitting the arithmetic?

Hold the model, draft settings, prompts and matched completion lengths fixed. Compare target-only single rows, verification slabs and accepted tokens per round. Time input packing, dispatch submission, memory traffic and output-head work separately. A short tile that changes summation needs the same split, warm and rejection checks as the wide path. Report wall time even if a kernel speeds up. If the gap persists with drafting disabled, improving draft acceptance alone cannot fix it.

## Did the default cache choice explain the speed difference?

Run a two-by-two comparison of target-only and draft-enabled operation at matched FP16 cache and each product’s default where supported. Verify startup logs, context and memory. Interleave order and use untouched documents. Re-run a subset with identical prompts as a positive cache control. A lead that disappears under matched precision is still a configuration result. Do not call it a kernel win.

## Would loop scheduling work elsewhere?

Compare pass-pair route overlap by layer, workload and context. Keep the number of active rows and total live state constant. Model partial fills, compute locality and the cost of retaining three active histories. First test a simulation. Only build a scheduler if the expected benefit covers synchronization and extra state. Never reuse an output just because its expert ID appears twice.

## Can a smaller Mac run it well?

Measure peak resident memory during expansion, prompt fill and long generation separately. Distinguish working set estimates from actual pressure. Measure a shorter context before changing the representation. Use fallback matrix tests on a real earlier GPU. A passed compiler invocation or forced fallback on one M4 cannot establish older-device behavior.

## Challenge the publication

Try to explain the entire 10.8% result with stream buffering, run order, thermal history or the six chosen cases. Which paired measurement would rule out each explanation? Then challenge the transfer itself. If another model needs cross-attention and outputs audio frames, which parts of **05** remain valid? Keep a record of what this guide failed to predict. The strongest evaluation is a new, independently validated port reviewed by its maintainers.
