"""Build test.jsonl from the hand labels in test_labeling.xlsx.

test = the 53 real buyer requests (data/raw_real/real_original.jsonl), labeled by hand
in the "labels" sheet of test_labeling.xlsx. Every value is checked against schema.json;
test.jsonl is written only when there are no problems.

Run from experiments/midterm-llm:  python data/make_test.py
"""
import json
from pathlib import Path

import openpyxl

DATA = Path(__file__).resolve().parent
SCHEMA = json.load(open(DATA / "schema.json", encoding="utf-8"))
ORDER = SCHEMA["params_order"]


def empty(v):
    return v is None or (isinstance(v, str) and not v.strip())


def parse_row(r):
    """One sheet row -> (gold, list of problems)."""
    params, problems = {}, []
    for k in ORDER:
        v = r[k]
        if empty(v):
            params[k] = None
        elif k in SCHEMA["int_ranges"]:
            lo, hi = SCHEMA["int_ranges"][k]
            try:
                f = float(str(v).replace(",", "").strip())
                if f != int(f):
                    raise ValueError
                params[k] = int(f)
                if not lo <= params[k] <= hi:
                    problems.append(f"{k}={v} is outside {lo}-{hi}")
            except ValueError:
                params[k] = None
                problems.append(f"{k}={v!r} is not a whole number")
        elif k in SCHEMA["list_enums"]:
            items = list(dict.fromkeys(x.strip().lower() for x in str(v).split(",") if x.strip()))
            bad = [x for x in items if x not in SCHEMA["list_enums"][k]]
            if bad:
                problems.append(f"{k}: unknown value {bad}")
            params[k] = [x for x in items if x not in bad] or None
        elif k == "gearbox":
            s = str(v).strip().lower()
            if s not in SCHEMA["single_enums"]["gearbox"]:
                problems.append(f"gearbox={v!r}")
            params[k] = s if s in SCHEMA["single_enums"]["gearbox"] else None
        elif k == "drive_4x4":
            s = str(v).strip().lower()
            if s != "true":
                problems.append(f"drive_4x4={v!r}")
            params[k] = True if s == "true" else None
    tags = [] if empty(r["tags"]) else list(dict.fromkeys(x.strip().lower() for x in str(r["tags"]).split(",") if x.strip()))
    bad = [t for t in tags if t not in SCHEMA["tags"]]
    if bad:
        problems.append(f"tags: unknown value {bad}")
    tags = [t for t in tags if t not in bad]
    for a, b in [("budget_min", "budget_max"), ("year_min", "year_max")]:
        if params[a] is not None and params[b] is not None and params[a] > params[b]:
            problems.append(f"{a} > {b}")
    return {"params": params, "tags": tags}, problems


def main():
    real = {}
    for line in open(DATA / "raw_real/real_original.jsonl", encoding="utf-8"):
        r = json.loads(line)
        real[r["id"]] = r["text"]
    sheet = openpyxl.load_workbook(DATA / "test_labeling.xlsx", data_only=True)["labels"]
    header = [c.value for c in sheet[1]]
    rows, problems = [], {}
    for cells in sheet.iter_rows(min_row=2, values_only=True):
        r = dict(zip(header, cells))
        if empty(r["id"]):
            continue
        gold, probs = parse_row(r)
        if real.get(r["id"]) != r["text"]:
            probs.append("text differs from real_original.jsonl")
        if probs:
            problems[r["id"]] = probs
        rows.append({"id": r["id"], "text": real.get(r["id"], r["text"]), "gold": gold})
    missing = sorted(set(real) - {r["id"] for r in rows})
    if missing:
        problems["missing ids"] = missing
    if problems:
        for k, v in problems.items():
            print(f"PROBLEM {k}: {v}")
        raise SystemExit("test.jsonl was not written")
    rows.sort(key=lambda r: r["id"])
    with open(DATA / "test.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"test: {len(rows)} rows, no problems")


if __name__ == "__main__":
    main()
