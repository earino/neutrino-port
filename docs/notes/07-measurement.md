# Benchmark the wait a reader experiences

**Observed, submitted build.** One Apple M4 Max, 40 GPU cores, 128 GB, macOS 27.2. Release binary at `7961a87` with Metal, `LUNATIC_ICB=1`, v4 draft and FP16 KV. Separate Fermion 0.3.27 server with its default Balanced KV and draft. Single requests, 32K context capacity, greedy, reasoning disabled. Both servers warm. No inference speed measured here is a property of all Macs.

| Through the client | Lunatic | Fermion | Interpretation |
|---|---:|---:|---|
| LongBench pooled prompt tokens/s | 706.8 | 637.8 | +10.8% with zero cached tokens |
| Six documents, sum of waits to first text | 66.95 s | 74.19 s | 7.24 s saved |
| Six documents, sum to finish | 68.68 s | 75.24 s | 16-token output cap |
| HumanEval median first text | 213.6 ms | 346.5 ms | Earlier on all six |
| GSM8K median first text | 174.2 ms | 300.9 ms | Earlier on five of six |
| HumanEval generation | 119.6 tok/s | 172.9 tok/s | 30.8% lower |
| GSM8K generation | 90.0 tok/s | 114.5 tok/s | 21.4% lower |
| HumanEval median finish | 931.7 ms | 838.9 ms | 92.8 ms later |
| GSM8K median finish | 1,114.2 ms | 1,095.5 ms | 18.7 ms later |

Changes use unrounded values. Fermion finished four of six prompts sooner in each short suite. The first six LongBench examples here mean one first complete document and question from each of six tasks. No quality score was computed.

| LongBench task | Tokens | Lunatic tok/s | Fermion tok/s |
|---|---:|---:|---:|
| multifieldqa_en | 1,616 | 740.5 | 685.6 |
| qasper | 4,150 | 738.4 | 658.4 |
| triviaqa | 6,039 | 726.1 | 661.4 |
| 2wikimqa | 7,596 | 738.7 | 643.0 |
| qmsum | 10,754 | 702.0 | 647.2 |
| repobench-p | 17,159 | 680.3 | 613.5 |

## Recalculate before interpreting

For each request let P be reported prompt tokens, N output tokens, F seconds from request to first nonempty visible content, E seconds to stream completion. For this experiment, document rate = sum(P)/sum(F). Compute 47,314/66.946 ≈ 706.8. A 750 target implies 63.09 seconds, so another 3.86 seconds would have to disappear on this workload. A 10.8% higher rate gives about 9.8% less time. Do not mix the denominators.

After-first throughput = sum(N−1)/sum(E−F). It approximates generation because a streamed event can contain several tokens and finishing includes transport. On the capped document replies the rates were 48.4 vs 81.7 tok/s over just 84 vs 86 tokens after first text. Even with that gap, Lunatic finished all six documents sooner. Longer answers could reverse this. Medians of first text and total time describe distributions, not necessarily the same request. Never add or subtract separate medians to infer a phase median.

HumanEval and GSM8K used a seeded shuffle (42), six prompts each, cap 128. Our server reported 29 reused header tokens per request, Fermion zero. This complicates the short first-text result. All six HumanEval pairs had matching output counts, but only five matched text. Two GSM8K pairs matched length and two matched text. We did not execute generated code. These are small timing probes. Treating them as benchmark accuracy, full suites or statistically stable leads would be unjustified.

The earlier pre-rebase run on the same documents measured 714.5 vs 638.3 (+11.9%). Its HumanEval generation rates were 120.1 vs 175.4 and GSM8K 90.3 vs 115.8. These are two runs with different repository bases, not independent samples of new documents. The client timing CSVs in the package allow recalculation without any prompts. The archive’s `examples/recount.py` needs only Python.

## Design the next comparison

1. State the estimand. Cold launch, warm process with fresh content, exact prefix extension, late edit, total solution time and sustained generation answer different questions. Separate them. Define what gets warmed and how stale prompts are evicted. Verify flags from startup and cache counts from each response.
2. Before tuning, reserve representative prompts and a holdout. Archive public dataset revision or digest and case IDs. Match template, context, reasoning, sampler, draft, output cap and concurrency or name each difference. Compare the user defaults and, separately, matched precision with drafts disabled. Record input IDs where allowed. Counts alone cannot prove identical inputs.
3. Interleave order within pairs and reverse it in independent repetitions. Keep a quiet machine. Record hardware, thermal conditions, server versions, toolchain and competing work. Do not profile during wall-clock trials. Keep raw per-request times, lengths, finish reasons and cache counts. Exclude cases only under stated rules, record exclusions, and do not silently select favorable repeats.
4. Check correctness first. Compare same-output subsets as a diagnostic alongside all prompts. Different response lengths affect total latency. Report failures, first text, pooled throughput and per-request distributions. Estimate paired uncertainty over independent cases when enough cases exist. Do not count tokens as independent replicates.
5. Pick the next target by time budget. If a fraction f of time can run s times as fast, the best modeled speedup is 1/((1−f)+f/s) with other costs fixed. Include packing, synchronization and transfers. Re-profile after a large change. A candidate that wins a kernel screen and loses an end-to-end trial has not improved that workload.

**Challenge.** Could the entire small-prompt benefit come from cached header tokens or stream buffering? Run a factorial comparison with no reuse vs controlled reuse, target-only vs draft, matched KV where available, and trace first model token separately from first displayed text. If those controls are unavailable, label the comparison as a product configuration comparison. Never add a dataset-specific fast path.
