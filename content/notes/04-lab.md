# The experiments that changed the port

A chronological reconstruction from source, local research commits, retained measurements and the decisions recorded during the work. **Observed** means a recorded result on the test Mac or a visible implementation choice. **Reading** means a proposed explanation. The experiment labels here identify local evidence summarized in this publication, not promises that unpublished branches are retrievable. See **11**.

## A. Start with an independent target

**Decision.** The simplest route raised at the start was to keep Fermion’s installed GPU library and put scheduling around it. We chose to own the Metal implementation. Fermion remained a separately run reference. We needed a decoder, a faithful loop and a direct score path before speed comparisons could mean much. Initial work used small probes around the packed data, including separate up/down products and symbol widths, and comparisons to a scalar reconstruction. A useful small-tool pattern was to fill a matrix with the numbers 0 through 63 and watch where lanes put them. That observation was specific to the tested GPU. We did not make that register mapping a portability requirement.

**Observed.** The first target-only backend used 64-row batches. In one early warm, 128-output-token screen it generated counting text at 79.24 tok/s versus 80.03 for Fermion FP16 without a draft and 231.75 for Fermion’s default. On prose the same three figures were 79.10, 80.64 and 73.22. Each is a median of three requests. Short prompts reused a header on our side.

**Reading.** A single synthetic stream could make the same backend look competitive or hopeless. Predictability may help a draft, but those configurations differ in multiple ways. We moved to public workloads, recorded cache use and separated first text from generation. The optional draft came after the target.

## B. A convincing cache win answered a different question

**Observed.** Across six source excerpts, median total time for a changed question fell from 2,107 to 763 ms after checkpointing. Late edits fell from 2,103 to 1,157 ms. New excerpts went from 2,108 to 2,196 ms. The two builds gave the same 24 answer hashes. A separate two-order check over fresh excerpts measured **19.19 vs 19.21 seconds** summed to first text. The checkpoint win applied to a particular edit pattern.

**Decision.** Keep that useful ability and open a separate investigation into fresh prefill. The client now rejects any document with nonzero or missing cached counts. In one later trial Qasper still had **29 reused tokens** after a short document. We excluded that trial. Starting with longer documents cleared the prefix in that setup. Ordering alone is never a cache check.

## C. Measure the bottleneck twice

**Observed.** A blocked profiling service prevented attachment. The local log records that moving from the old Xcode 16.4 service to 27.3 fixed recording on macOS 27.2. The first successful trace still exposed only zero RT-unit readings in the raw counter table. GPU activity intervals proved compute happened. They did not measure why it was slow.

A saved Instruments recording with the GPU device selected under Metal GPU Counters and Performance Limiters gave usable values when another run was appended. In a 2,048-token request with 29 cached, device bandwidth rose from 15.00 to 108.52 GB/s and last-level cache utilization from 7.80% to 95.50%. The comparison used an idle second ending 100 ms before submission and the request interval with 250 ms trimmed at both ends. **Different recording:** resolving cross-references in exported counter samples and aligning pause edges gave a kernel-occupancy sample mean of about 30.9% in a partial 0.2–2.2 s window. That alignment matched 462 gaps with a maximum residual around 0.13 ms. These are device samples, not occupancy of our expert kernel. Other clients can contribute. Do not copy trace IDs, assume a time origin or publish a machine trace.

**Cross-check.** We repeated selected read-only-input projections with a barrier, overwriting their output, never repeating a state update. We bracketed extra work with ordinary chunks, interpolated a baseline, divided the excess by repetitions and checked all final logits. In the 256-row QMSum profile the estimated expert share spanned 48.1–57.4%. Attention rose from 8.5% in the first group to 22.6% in the last. Repetition changes cache and synchronization costs. These estimates are directional.

**Reading.** At a 52.5% share, even doubling expert speed cuts total time by only 26.25% under fixed costs elsewhere. A budget requiring roughly 43% less time called for more than wider expert kernels. We would collect unprofiled controls and an operation-level cost budget earlier next time.

## D. Failures worth preserving

All figures below are **local screens**, not the final comparison in **07**. Keep the denominators and controls with the numbers.

| Trial | Observation | Decision |
|---|---|---|
| Share more routes per weight | GPU-only six-route screen 582–584 tok/s, eight 564–565, twelve 489–490 on 512/1,024-token excerpts | Wider tiles can reduce useful parallel work. The exact cause was not isolated. |
| Expand signed coefficients at load | Three-document rate 428 to 446 tok/s, Metal buffers 14,111 to 25,775 MiB | Reject the memory trade on this evidence. |
| Store alternate trellis states | Reconstructed version matched 7,202,088 control logits on 36 histories, slower in both 2,048-token trials | Fewer stored bytes need not repay reconstruction. |
| Tile eight attention queries | Matched only 21 of 36 next choices in the diagnostic | Throw away timing evidence from the failed path. |
| Hybrid matrix for big chunks | 24/24 short replies matched the previous build. Only 7/9 tests passed. | Full vs 64-row chunk scores differed. A warm vs fresh score check also exceeded its limit. Keep the failure visible. |
| Common expert matrix path | Staged version 450 to 473 pooled prompt tok/s, registers 454 to 521 in a separate run | Register version cut HumanEval generation from 154.0 to 131.5 tok/s, matched 11/12 code and 8/12 math replies, and depended on a lane layout. Leave the prototype out. |

**Isolation.** With the larger 512-row capacity still allocated, forcing the experimental matrix decision off restored both failing tests. Coverage of routed slots passed in both layouts. The remaining suspects included reduction order and placement of scales. Moving a scale outside a sum changes rounding. The experiment did not identify a unique faulty instruction. Passing with a common arithmetic path proves internal consistency, not agreement with a separate reference.

## E. Could the loop pay for itself?

**Observed.** We recorded eight router IDs per token and physical middle layer on the first 42 full 256-token chunks of the QMSum case. That is 10,752 positions × 12 layers = **129,024 comparisons per pass pair**. The instrumented and control score vectors matched. Results:

| Passes | Mean IDs shared out of eight | Same set | Same order |
|---|---:|---:|---:|
| 1 and 2 | 5.020 | 1.771% | 0.012% |
| 2 and 3 | 4.678 | 1.241% | 0.005% |
| 1 and 3 | 3.831 | 0.237% | 0.001% |

**Simulation.** Combine chunk c on pass one, c−1 on pass two, c−2 on pass three. Count per-expert groups including partially filled starts and ends. Compare both to separate chunks and to three consecutive chunks within a single pass. At widths 6, 16 and 32 the mixed schedule used 6.83%, 18.27% and 30.75% fewer groups than separate chunks. Against the capacity-matched control it used **0.40%, 1.26% and 2.55% more**. These are counts, not measured GPU speedups. We did not build that scheduler.

**Judgment.** Only invariant inputs and parameters justify exact result reuse. A prototype retained the layer-6 prelude projection and shared part of a gate normalization. Five final score vectors matched its control. A small timing screen mixed prompt length with run order. It did not justify a speed claim. Cross-pass locality remains a hypothesis on other workloads.

## F. Borrow the scheduling idea, keep the math local

**Observed.** A Qwen4 change suggested packing expert rows and staging weight tiles in alternating buffers. On the same 512-row chunk schedule, a GPU-only test went from 645 to 792 tok/s for 512 input tokens and from 661 to 765 for 1,024. A single 1,024-row chunk reached only 532. These measurements excluded the head and last token. A separate three-document HTTP run changed both chunk size and kernels, from 458 to 597 tok/s against Fermion’s 649. Attributing the whole gain to either change would be wrong.

**The tail trap.** When the head consumes the last token separately, lengths 514, 515 and 516 leave 1, 2 and 3 prefill rows after 512. The alternate small path moved scores by up to 0.02955 while preserving the top token. Forcing prefill pipelines for every nonempty chunk in a diagnostic removed the difference across five tested lengths and chunk capacities 256, 512 and 640. Several dispatch decisions changed together. We did not infer a single culprit.

**What shipped in the PR.** Grouped routes, common expert and NF4 projection arithmetic, specialized short projection width, 16-row convolution blocks and parallel input expansion. The final tree has no dependency on an experimental dispatch switch or benchmark identity. We would put tiny tails, equal-capacity controls and the independent continuation replay in place before the next performance sweep.
