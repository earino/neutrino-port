"""Recalculate the Neutrino-2 request and replay tables. Python 3.10+, no network."""
from collections import Counter
import csv
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1] / "evidence"


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def compare(name):
    rows = read(name)
    print(name)
    assert len(rows) == 36
    for suite in ("LongBench", "humaneval", "gsm8k"):
        subset = [r for r in rows if r["suite"] == suite]
        assert len(subset) == 12
        cases = Counter((r["case"], r["server"]) for r in subset)
        assert all(n == 1 for n in cases.values())
        for case in {r["case"] for r in subset}:
            pair = [r for r in subset if r["case"] == case]
            assert {r["server"] for r in pair} == {"Lunatic", "Fermion 0.3.27"}
            assert pair[0]["prompt_tokens"] == pair[1]["prompt_tokens"]
        for server in ("Lunatic", "Fermion 0.3.27"):
            group = [r for r in subset if r["server"] == server]
            first = [float(r["first_text_ms"]) for r in group]
            total = [float(r["total_ms"]) for r in group]
            assert all(0 < a < b for a, b in zip(first, total))
            after = sum(int(r["output_tokens"]) - 1 for r in group)
            rate = 1000 * after / (sum(total) - sum(first))
            print(suite, server, f"median first {median(first):.1f} ms",
                  f"median finish {median(total):.1f} ms", f"generation {rate:.1f} tok/s")
            if suite == "LongBench":
                assert all(int(r["cached_tokens"]) == 0 for r in group)
                tokens = sum(int(r["prompt_tokens"]) for r in group)
                assert tokens == 47314
                print(f"  {tokens} tokens / {sum(first)/1000:.3f} s = "
                      f"{1000*tokens/sum(first):.1f} prompt tok/s")


def replay():
    items = read("replay.csv")
    assert len(items) == 12
    for r in items:
        misses = [int(x) for x in r["differences_1_based"].split()]
        assert len(set(misses)) == len(misses)
        assert all(1 <= i <= int(r["decisions"]) for i in misses)
        assert int(r["agreements"]) + len(misses) == int(r["decisions"])
    print("Fixed-history agreements", sum(int(r["agreements"]) for r in items),
          "/", sum(int(r["decisions"]) for r in items))


if __name__ == "__main__":
    compare("requests.csv")
    compare("earlier.csv")
    replay()
