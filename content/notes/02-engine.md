# From a request to a score vector

**Mental model.** A text generator takes a list of integer token IDs and returns one real number per possible next token, plus state that makes a continuation cheap. Those numbers before normalization are *logits*. The useful debugging question is where two executions first stop representing the same function of the same history.

## Follow one request in the pinned tree

1. **Load once.** The CLI parses model path, context limit, slot count, draft and precision flags. In this revision `serve::Engine::open_impl` recognizes the Neutrino Mac file in a directory, checks tokenizer identity, builds a GPU engine and selects a `ModelGraph` variant. The CLI’s `info` route inspects the directory and estimates memory. Serving actually loads tensors and builds dispatches. A successful inspect need not imply successful generation.
2. **Serialize a turn.** `serve/src/http.rs` prepares messages. A model's template defines roles, control tokens, prior assistant messages, tool turns, reasoning settings and the exact boundary where generation starts. The tokenizer converts text to IDs and recognizes special markers. Control markers and literal user text may require different treatment. A missing newline changes model input. Compare IDs before comparing GPUs.
3. **Prefill.** Convert tokens to vectors via the embedding table. For each layer apply its defined sequence of transforms and state changes to many positions at once. A causal mask prevents a row from seeing the future. Batched projection uses a matrix of token rows so one weight tile can do useful work on many rows. For ordinary generation the final prompt position provides the first next-token distribution. Scoring every position is a separate workload.
4. **Decode.** Pick the maximum logit for greedy generation or use the requested sampler. Feed the chosen ID back to advance. Stop on the correct turn terminator, request limit, cancellation or context boundary. In a streaming API, bytes can arrive in groups. First visible text is later than some internal events. A sampled answer is a poor deterministic unit test.
5. **Continue or revise.** Cache state belongs to an exact sequence of IDs at positions, model parameters and execution settings. Reuse an existing prefix only while all state needed to continue from it is present. A client seeing repeated words is insufficient evidence.

In this codebase `Backend::Vulkan`, the `vk` crate and the `vulkan` Cargo feature also occur along the **macOS Metal** route. The `metal` feature enables shared interfaces. Inspect target-specific implementations, build features and `cfg` guards before drawing conclusions from names. Other routes include CUDA, GGUF, sidecars and model-specific directory loaders. A model name can select a tokenizer dialect without supplying the right math.

## Three small calculations

**A layer.** Let X have T rows of D numbers. A linear map with weights stored as O rows of length D computes Y = X Wᵀ, shape T × O. For x = [2, 1] and rows [1, 3], [4, 2], y = [5, 10]. If you silently transpose this square example you get [6, 8]. Both choose index 1. In a port use a *rectangular* matrix with distinct rows first, then a square one with a known answer. A quantized file may describe packed storage dimensions. Derive the logical operator independently of byte layout.

**Attention.** In ordinary scaled dot-product attention a query q at position t assigns each allowed key kᵢ a score q·kᵢ/√d, plus any required bias. Normalize over allowed positions with softmax, then sum their values vᵢ with those weights. Subtract the largest score before exponentiating. Saving K and V lets the next query use old positions without recomputing them. A sliding window restricts that set. Grouped-query attention shares K/V between several query heads. For two equal scores with scalar values 2 and 6 the result is 4. Add an equal-score sink with value zero and it becomes 8/3. Omitting that term can break parity with perfectly correct cache addresses.

**Expert routing.** A mixture-of-experts layer computes a small list of expert IDs and mixing weights per token. The result is a weighted sum of expert functions applied to the new input. A useful way to gather and scatter is an index `token × top_k + rank`. A tile is a bounded group of rows or columns a GPU works on together. If nine routes choose A and one chooses B at width eight, the work needs ceil(9/8) + ceil(1/8) = 3 groups, not ceil(10/8). The last group of each expert can waste space.

## Vocabulary to keep straight

- **Parameter / activation / state.** A learned constant, a value for this input, and information carried into the next evaluation. They can have different lifetimes even when they share dimensions.
- **Quantization / accumulation.** How coefficients are stored and how products are summed. A lower-bit file can expand to a larger layout. FP32 accumulation still depends on the order of addition.
- **KV / convolution history / cursor.** Attention’s saved keys and values, the recent inputs to a temporal filter, and the next committed position. Restoring any one in isolation can yield plausible stale text.
- **Draft / target.** A proposal mechanism and the authoritative predictor. Greedy verification and sampling have different correctness conditions.
- **TTFT.** Here the benchmark times from the client request to first nonempty visible content. This includes server work and transport. Confirm what another report means by “first token.”

**Exercise.** A port agrees at T = 1 but changes the first row when you append a second token. What can you exclude? The first test only constrained one position. Save that row before and after attention, compare against a serial execution, and check the causal mask, position offsets, row strides and in-place writes. If the discrepancy appears before attention, look at batching and embeddings first.
