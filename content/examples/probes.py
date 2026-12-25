"""Original microscopic teaching examples. No checkpoint or GPU needed."""
from math import exp, isclose, log


def softmax(values):
    top = max(values)
    exps = [exp(x - top) for x in values]
    return [x / sum(exps) for x in exps]


def routes(logits, bias, k):
    # Scaled sigmoid mixture with biased ranking, as in the case study.
    # This is small-input instructional math, not a numerically hardened kernel.
    assert 0 < k <= len(logits) == len(bias)
    prob = [1 / (1 + exp(-x)) for x in logits]
    order = sorted(range(len(prob)), key=lambda i: (-(prob[i] + bias[i]), i))[:k]
    total = sum(prob[i] for i in order)
    return [(i, k * prob[i] / (total + 1e-20)) for i in order]


def recurrent(inputs, initial=0):
    state = initial
    for x in inputs:
        state = 2 * state + x
        yield state


def visits():
    # Physical weight ID, visit ID. A Python list is enough to expose aliasing.
    physical = list(range(6)) + list(range(6, 18)) * 3 + list(range(18, 24))
    return [(p, v) for v, p in enumerate(physical)]


def audio_probe():
    def source(frames, valid):
        # Constructed stride-two frontend. Ignore padding, including a large sentinel.
        selected = frames[::2]
        n = (valid + 1) // 2
        return selected[:n]

    def attend(values, lengths):
        # Each query has uniform logits over its own valid prefix of keys.
        return [sum(values[:n]) / n for n in lengths]

    data = [2, 0, 6, 0, 10, 0, 999]
    keys = source(data, 5)
    assert [len(source(data, n)) for n in [3, 4, 5]] == [2, 2, 3]
    assert attend(keys, [3] * 3) == [6, 6, 6]  # encoder
    assert attend([3, 9], [1, 2]) == [3, 6]  # causal decoder
    assert attend(keys, [3, 3]) == [6, 6]  # cross-attention
    assert attend(keys, [1, 2]) == [2, 4]  # intentionally wrong mask
    assert attend(source(data, 3), [2, 2]) == [4, 4]
    new_keys = source([2, 0, 6, 0, 16, 0, 999], 5)
    assert attend(new_keys, [3, 3]) == [8, 8]
    print("Cross-attention with fresh and stale audio", 8, 6)


def check():
    audio_probe()
    a, b = softmax([3, 2]), softmax([3, -2])
    assert a.index(max(a)) == b.index(max(b)) == 0
    tv = sum(abs(x - y) for x, y in zip(a, b)) / 2
    print("Identical greedy winner. Total variation", tv)
    assert tv > 0
    assert [i for i, _ in routes([0, 0, 0], [0, 0, 0], 2)] == [0, 1]
    result = routes([0, 0, 0], [0, 0, 1], 2)
    assert result == [(2, 1.0), (0, 1.0)]
    # Different probabilities catch an implementation that always uses equal weights.
    weighted = routes([log(4), log(1.5), log(2 / 3)], [0, 0, 0.3], 2)
    assert [i for i, _ in weighted] == [0, 2]
    assert isclose(weighted[0][1], 4 / 3) and isclose(weighted[1][1], 2 / 3)
    # Two mock heads, one query, key and value row each. Same shape, different order.
    by_projection = [[1, 21], [2, 22], [3, 23], [4, 24], [5, 25], [6, 26]]
    by_head = [by_projection[i] for i in [0, 2, 4, 1, 3, 5]]
    one_hot = [0, 1]
    def apply(rows):
        return [sum(x * y for x, y in zip(row, one_hot)) for row in rows]
    assert apply(by_projection) == [21, 22, 23, 24, 25, 26]
    assert apply(by_head) == [21, 23, 25, 22, 24, 26]
    trace = visits()
    assert len(trace) == 48 and len(set(p for p, _ in trace)) == 24
    assert [v for p, v in trace if p == 6] == [6, 18, 30]
    original = list(recurrent([1, 3, 5]))
    expected = list(recurrent([1, 4, 5]))
    correct = list(recurrent([4, 5], initial=original[0]))
    stale = list(recurrent([5], initial=original[1]))
    assert correct == expected[1:] and stale[-1] != expected[-1]
    print("Fresh, correctly restored, stale", expected[-1], correct[-1], stale[-1])


if __name__ == "__main__":
    check()
