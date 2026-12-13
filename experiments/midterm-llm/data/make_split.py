"""Split the data into train, val and test.

test  = the 53 real buyer requests (data/raw_real/real_original.jsonl), labeled by hand.
train + val = 200 new Gemini requests (data/raw_new/gold_*.jsonl)
              + 150 requests drawn at random from the first 400 Gemini requests
                (data/raw_old/old_400_reviewed.jsonl), mixed and split at random: 300 / 50.

Run from experiments/midterm-llm:  python data/make_split.py
"""
import glob
import json
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent
SEED = 42
N_OLD = 150
N_VAL = 50


def read(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def write(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    rng = random.Random(SEED)
    old = read(DATA / "raw_old/old_400_reviewed.jsonl")
    old = rng.sample(old, N_OLD)
    for r in old:
        r["source"] = "synthetic_old"
    new = [r for f in sorted(glob.glob(str(DATA / "raw_new/gold_*.jsonl"))) for r in read(f)]
    for r in new:
        r["source"] = "synthetic_new"
        r.setdefault("gold_source", "gemini")
    pool = old + new
    rng.shuffle(pool)
    keys = ["id", "text", "gold", "source", "gold_source"]
    pool = [{k: r[k] for k in keys} for r in pool]
    val, train = pool[:N_VAL], pool[N_VAL:]
    write(DATA / "train.jsonl", train)
    write(DATA / "val.jsonl", val)
    for name, rows in [("train", train), ("val", val)]:
        n_new = sum(r["source"] == "synthetic_new" for r in rows)
        print(f"{name}: {len(rows)} rows ({n_new} new, {len(rows) - n_new} old)")
    print("test: the 53 real requests, written after manual labeling")


if __name__ == "__main__":
    main()
