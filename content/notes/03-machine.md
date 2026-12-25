# What had to be true for Neutrino-2

These are **implementation facts** from the submitted revision. They describe the Mac checkpoint accepted by our engine. They are unsuitable defaults for a different model.

## File contract and working memory

The target reader expects the eight-byte signature `FV51MAC1`, then a little-endian 64-bit JSON byte count. Header plus prefix is bounded to 4 MiB. `neutrino::parse` checks the declared format, nonempty directory, dtype and checked product of storage dimensions and element width. After sorting by offset it rejects overlaps, out-of-file ranges, arithmetic overflow and duplicate or empty names. A v4 draft has its own signature `FEAG3M01` and layout. The successful target inspection reported 1,149 tensors. The model loader also checks lengths and expert payload spans before GPU expansion.

The 4,841,920,896-byte target file is not a memory budget. At 32,768 positions the CLI estimated 15,488 MiB including scratch with draft. The run logged 14,466 MiB in Metal buffers. CPU embeddings, OS and other allocations are additional. The estimate and the logged allocation answer different questions. Neither establishes the minimum viable Mac.

Cyclic codes store groups of four coefficients. During loading, independent 576-column tiles expand packed symbols to 16-bit codes. The expert path uses a codebook and signs, with rotations around the expert transforms. Other projections use separate formats, including 4-bit NF4 indices with a scale per 128 input columns on the attention projection path. Changing a bit width in a generic integer dot product cannot reproduce these conventions. The CPU prepares embeddings in disjoint rows of unified memory, parallelizing for chunks of at least 64. Width D is 2,304. The final head maps back to public vocabulary order. Verify the permutation before comparing token numbers.

## One weight index, three clocks

The construction in `Engine::open` uses *physical layer*, *pass* and *logical visit* independently. With zero-based indices:

| Visit slots | Physical weights | Meaning |
|---|---|---|
| 0–5 | 0–5 | Prelude |
| 6–17 | 6–17 | First middle pass |
| 18–29 | 6–17 | Second middle pass |
| 30–41 | 6–17 | Third middle pass |
| 42–47 | 18–23 | Tail |

Physical layer 6 thus uses visit slots 6, 18 and 30. The same token position is evaluated at all three. No extra tokens are inserted by repeating a block. On a return, the engine saves the preceding pass output and intermediate block information, restores the prelude and mixes messages through learned gates. Weights can be loaded once. K/V rows and three-sample causal convolution histories use the **visit slot**. Using physical layer 6 as their key would let the next pass overwrite the first pass’s history for the next token.

Every sixth physical layer (index modulo 6 equals 5) uses global attention. That gives 8 global and 40 local visits. Each local ring reserves up to min(context, 1,024 + 512) rows. A whole batch can write keys before its first query is evaluated. If a ring held only the window length, the last write could evict a key the first query still needs. The shader also applies learned relative bias and a zero-value sink. Sharing K/V loads across query heads must preserve those scores and normalization.

## Follow the routes

In `OP_Route` each of 128 scores goes through sigmoid. Selection ranks that probability **plus** the expert bias, breaking ties toward the smaller ID. For the eight winners the mixture weights use the **unbiased** probabilities scaled by 8 divided by their sum plus a tiny denominator guard. For a toy top-two analogue, probabilities [0.8, 0.6, 0.4] and biases [0, 0, 0.3] select IDs 0 and 2. Scaling to two would give 4/3 and 2/3. Softmax over the biased scores would give different weights.

`OP_LinkRoutes` groups up to 32 inputs for one expert. Both projections use the same grouping. Results scatter to their original token and rank. Every valid slot must appear exactly once. Send 33 tokens to the same eight distinct IDs. Expect one full group and one singleton per selected expert. A nearly uniform router tests the bound on partially filled groups. Verify the set of occupied slots, not the incidental order in which workgroups ran.

The submitted matrix paths use FP32 accumulation, staged weight tiles and two SIMD groups. Supported Metal 4 devices can use Metal Performance Primitives. A SIMD-group fallback handles other supported builds. Short NF4 projections split output columns between groups. Larger ones split rows. This preserves the sequence of products along the reduction dimension in the tested alternatives. It is not a guarantee of equality on an untested device.

## What survives a turn

`Engine::prompt` leaves the last input token for a forward step. Earlier positions run in chunks of at most 512. Residual convolutions use 16-row blocks. Only the first block needs the live preceding history. Later blocks read three preceding inputs. The engine can retain a base checkpoint and up to 16 prompt checkpoints at 64-row boundaries, saving convolution state while sharing live attention storage. A saved history becomes useless if required K/V rows were overwritten. Even rejected speculative writes affect ring retention. A restored cursor cannot recover overwritten memory.

The draft observes four target representations, including layer 17 on successive passes. For greedy requests it proposes IDs, then the target checks a block with 3, 5 or 10 input rows according to confidence, prior acceptance and available room. Width includes the anchor. It is not an accepted-token count. Commit only the verified portion. A rejection or stop can require restoring convolution history and moving the cursor back. Near the end use a smaller path. Sampling uses the target alone.

**Boundary of support.** Text, one GPU, one slot, FP16 KV. The config has a 131,072-position ceiling. The timing runs used 32K capacity, not a 131K validation. Tokenizer checks include `model_type=neutrino2`, vocabulary size 200,058 and EOS 200006. The chat path shares Inkling machinery with separate identity and generation handling. A content-block terminator need not end the turn. Test direct answers, reasoning and follow-ups independently.
