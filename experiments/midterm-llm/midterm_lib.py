"""Shared code for the midterm LLM experiment notebooks.

One home for: loading the data, the prompt every LLM approach gets, parsing a
model's answer, and the metrics. Notebooks 03 (local) and 03b (Colab) both
import it, so every approach is prompted and scored the same way.
"""
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA, RESULTS, FIGURES = ROOT / "data", ROOT / "results", ROOT / "figures"
SCHEMA = json.loads((DATA / "schema.json").read_text(encoding="utf-8"))
KEYS = SCHEMA["params_order"]
TAGS = SCHEMA["tags"]
LIST_FIELDS = list(SCHEMA["list_enums"])
FIELDS = KEYS + ["tags"]  # the 11 scored fields; tags is scored as one list field


def load_split(name):
    path = DATA / f"{name}.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# ---------------------------------------------------------------- prompt

SYSTEM_PROMPT = f"""You convert an Israeli used-car buyer's request (Hebrew, sometimes mixed with English) into a JSON profile.

Return ONLY one JSON object, with no explanation and no code fences, in exactly this shape:
{{"params": {{"budget_min": ..., "budget_max": ..., "year_min": ..., "year_max": ..., "seats_min": ..., "fuel": ..., "gearbox": ..., "body_type": ..., "brands": ..., "drive_4x4": ...}}, "tags": [...]}}

"params" always has all 10 keys. A key the buyer did not mention is null. Never use an empty list in params; use null. "tags" is always a list, possibly empty.

Allowed values:
- budget_min, budget_max: integer in ILS, 10000-500000
- year_min, year_max: integer, 2000-2026
- seats_min: integer, 2-9
- fuel: list of: {", ".join(SCHEMA["list_enums"]["fuel"])}
- gearbox: one of: automatic, manual
- body_type: list of: {", ".join(SCHEMA["list_enums"]["body_type"])}
- brands: list of: {", ".join(SCHEMA["list_enums"]["brands"])}
- drive_4x4: true or null
- tags: list of: {", ".join(TAGS)}

Rules:
1. Fill a param only from what the buyer states explicitly. Never infer a param from a vague word: "משפחתי" is the tag family, not seats_min.
2. Add a tag only when the buyer expresses that wish. family: משפחתי, לילדים | spacious: מרווח, גדול, תא מטען גדול | compact: קטן, עירוני, קל לחנות, רכב מיני | economical: חסכוני, לא שותה דלק | sporty: חזק, ספורטיבי, כיף לנהוג | offroad: לשטח, טיולים בשטח | safe: בטיחותי, לנהג חדש | reliable: אמין, שלא יתקלקל | luxury: יוקרתי, מפנק | cheap: זול, לא יקר.
3. Money: thousands are implicit in price talk ("עד 80", "שמונים אלף", "80K", "80 א'" -> 80000). "עד X", "מקסימום X", "בסביבות X" -> budget_max X. "לפחות X", "מעל X" -> budget_min X. "בין X ל-Y" -> budget_min X and budget_max Y.
4. Years: the current year is 2026. "משנת 2018 ומעלה" -> year_min 2018. "לא יותר מבן 5" -> year_min 2021. "לא חדש מ-2022" -> year_max 2022.
5. Fuel: "היברידי" -> hybrid. "פלאג אין" -> plugin_hybrid. "חשמלי" -> electric. "בנזין" -> petrol. "דיזל", "סולר" -> diesel.
6. Body: "ג'יפ", "ג'יפון", "קרוסאובר", "SUV" as a type -> suv. "מיניוואן" -> mpv. A sunroof ("גג נפתח") is not convertible.
7. Brand vs type: "ג'יפ רנגלר" or "של ג'יפ" -> brands jeep. "רכב מיני" -> tag compact, but "מיני קופר" -> brands mini. Nationality ("יפני") is not a brand.
8. "4X4", "4 על 4", "הנעה כפולה", "AWD" -> drive_4x4 true. "לשטח" alone -> tag offroad only.
9. A preference ("עדיף טויוטה") counts like a requirement. A negation or a waiver ("לא דיזל", "לא חובה 4X4", "לא אכפת לי") never fills a field.
10. Ignore everything outside the schema: mileage, owners (יד), color, accidents, equipment, exclusions, nationality."""

# Few-shot candidates, all from train. Chosen on val only, never on test.
FEWSHOT_SETS = {
    # hand-picked, one per hard phenomenon: words+range+age, negation, Heb-Eng+AWD, vague
    "A": ["b4-01", "b1-21", "b1-28", "b5-03"],
    # random control: 4 train ids with a fixed seed
    "B": sorted(random.Random(7).sample([r["id"] for r in load_split("train")], 4)),
}


def gold_json(gold):
    return json.dumps(gold, ensure_ascii=False)


def build_messages(text, shot_ids=()):
    """Chat messages for one request: optional solved examples, then the request."""
    by_id = {r["id"]: r for r in load_split("train")} if shot_ids else {}
    messages = []
    for sid in shot_ids:
        messages.append({"role": "user", "content": by_id[sid]["text"]})
        messages.append({"role": "assistant", "content": gold_json(by_id[sid]["gold"])})
    messages.append({"role": "user", "content": text})
    return messages


# ---------------------------------------------------------------- parsing

def parse_output(raw):
    """Read a model answer. Returns (profile, json_valid).

    json_valid means: one JSON object with a params object and a tags list.
    Light normalization only (numeric strings to int, [] to null). Values outside
    the allowed lists are kept, so they are scored as wrong, not hidden.
    """
    if not raw:
        return empty_profile(), False
    text = raw.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        return empty_profile(), False
    try:
        obj = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return empty_profile(), False
    if not isinstance(obj, dict) or not isinstance(obj.get("params"), dict) or not isinstance(obj.get("tags", []), (list, str)):
        return empty_profile(), False
    params = {}
    for k in KEYS:
        v = obj["params"].get(k)
        if isinstance(v, str) and re.fullmatch(r"\d+", v.strip()):
            v = int(v.strip())
        if isinstance(v, float) and v.is_integer():
            v = int(v)
        if isinstance(v, list):
            v = [str(x).strip().lower() for x in v] or None
        if isinstance(v, str):
            v = v.strip().lower() or None
            if v is not None and k in LIST_FIELDS:  # "suv" instead of ["suv"]
                v = [v]
        if k == "drive_4x4" and v is False:
            v = None
        params[k] = v
    raw_tags = obj.get("tags", [])
    tags = [str(t).strip().lower() for t in ([raw_tags] if isinstance(raw_tags, str) else raw_tags)]
    return {"params": params, "tags": tags}, True


def empty_profile():
    return {"params": {k: None for k in KEYS}, "tags": []}


# ---------------------------------------------------------------- metrics

def field_counts(gold, pred, field):
    """True positives, false positives, false negatives for one field of one request.

    Scalars: a wrong value is one FP and one FN. Lists (and tags): item by item.
    """
    if field == "tags":
        g, p = gold["tags"] or None, pred["tags"] or None
    else:
        g, p = gold["params"][field], pred["params"][field]
    if field in LIST_FIELDS or field == "tags":
        gs, ps = set(g or []), set(p or [])
        return len(gs & ps), len(ps - gs), len(gs - ps)
    if g is None and p is None:
        return 0, 0, 0
    if g is None:
        return 0, 1, 0
    if p is None:
        return 0, 0, 1
    return (1, 0, 0) if g == p else (0, 1, 1)


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else float("nan")
    r = tp / (tp + fn) if tp + fn else float("nan")
    f = 2 * p * r / (p + r) if tp and (p + r) else (0.0 if tp + fp + fn else float("nan"))
    return p, r, f


def evaluate(records):
    """records: dicts with gold, pred, json_valid. Returns (summary dict, per_field rows)."""
    import math
    rows, totals = [], [0, 0, 0]
    for field in FIELDS + [f"tag:{t}" for t in TAGS]:
        tp = fp = fn = support = 0
        for r in records:
            if field.startswith("tag:"):
                t = field[4:]
                g, p = t in r["gold"]["tags"], t in r["pred"]["tags"]
                c = (int(g and p), int(p and not g), int(g and not p))
            else:
                c = field_counts(r["gold"], r["pred"], field)
            tp, fp, fn = tp + c[0], fp + c[1], fn + c[2]
            gval = r["gold"]["tags"] if field == "tags" else (None if field.startswith("tag:") else r["gold"]["params"][field])
            support += (field[4:] in r["gold"]["tags"]) if field.startswith("tag:") else bool(gval)
        p, rc, f = prf(tp, fp, fn)
        rows.append({"field": field, "precision": p, "recall": rc, "f1": f, "tp": tp, "fp": fp, "fn": fn, "support": support})
        if not field.startswith("tag:"):
            totals = [totals[0] + tp, totals[1] + fp, totals[2] + fn]
    f1s = [r["f1"] for r in rows if not r["field"].startswith("tag:") and not math.isnan(r["f1"])]
    p, rc, f = prf(*totals)
    summary = {
        "n": len(records),
        "json_valid": sum(r["json_valid"] for r in records) / len(records),
        "f1_macro": sum(f1s) / len(f1s),
        "precision": p, "recall": rc, "f1_micro": f,
        "exact_match": sum(r["gold"]["params"] == r["pred"]["params"] and set(r["gold"]["tags"]) == set(r["pred"]["tags"]) for r in records) / len(records),
    }
    return summary, rows


def write_predictions(approach, records, split="test"):
    RESULTS.mkdir(exist_ok=True)
    name = f"predictions_{approach}.jsonl" if split == "test" else f"predictions_{approach}_{split}.jsonl"
    with open(RESULTS / name, "w", encoding="utf-8") as f:
        for r in records:
            keep = {k: r.get(k) for k in ["id", "text", "gold", "pred", "raw_output", "json_valid", "latency_s", "cost_usd"]}
            f.write(json.dumps(keep, ensure_ascii=False) + "\n")
    return RESULTS / name


def read_predictions(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
