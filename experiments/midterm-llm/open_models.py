"""Approaches 3-6: the open models (DictaLM-3.0-1.7B-Instruct and Qwen3-1.7B), zero-shot and few-shot.

Runs in Colab on a GPU (notebook 03b). Same prompt, same parsing and same metrics
as every other approach (midterm_lib.py). Greedy decoding, no thinking.
"""
import json
import time

from midterm_lib import (FEWSHOT_SETS, RESULTS, SYSTEM_PROMPT, build_messages, evaluate, load_split,
                         parse_output, write_predictions)

MODELS = {"dictalm": "dicta-il/DictaLM-3.0-1.7B-Instruct", "qwen3": "Qwen/Qwen3-1.7B"}


def load(model_id):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model_id)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=dtype).to(device).eval()
    return tok, model


def prompt_text(tok, text, shot_ids=()):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + build_messages(text, shot_ids)
    # enable_thinking=False turns off Qwen3's reasoning mode; templates without it ignore the flag
    return tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)


def generate(tok, model, prompts, batch_size=16, max_new_tokens=320):
    """Greedy generation in batches. Returns (outputs, seconds per request)."""
    import torch
    outs, t0 = [], time.perf_counter()
    for i in range(0, len(prompts), batch_size):
        batch = tok(prompts[i:i + batch_size], return_tensors="pt", padding=True).to(model.device)
        with torch.no_grad():
            gen = model.generate(**batch, do_sample=False, max_new_tokens=max_new_tokens, pad_token_id=tok.pad_token_id)
        new = gen[:, batch["input_ids"].shape[1]:]
        outs += tok.batch_decode(new, skip_special_tokens=True)
    return outs, (time.perf_counter() - t0) / max(len(prompts), 1)


def run(tok, model, rows, shot_ids=(), batch_size=16):
    prompts = [prompt_text(tok, r["text"], shot_ids) for r in rows]
    outs, per_req = generate(tok, model, prompts, batch_size=batch_size)
    recs = []
    for r, raw in zip(rows, outs):
        pred, ok = parse_output(raw)
        recs.append({**r, "pred": pred, "raw_output": raw, "json_valid": ok, "latency_s": per_req, "cost_usd": 0.0})
    return recs


def single_latency(tok, model, rows, shot_ids=(), n=10):
    """Seconds for one request at a time (no batching), comparable to the Claude API latency."""
    times = []
    for r in rows[:n]:
        _, sec = generate(tok, model, [prompt_text(tok, r["text"], shot_ids)], batch_size=1)
        times.append(sec)
    return sum(times) / len(times)


def run_model(name, val_limit=None, test_limit=None, batch_size=16):
    """Full protocol for one model: choose the few-shot set on val, then score test once."""
    tok, model = load(MODELS[name])
    val, test = load_split("val")[:val_limit], load_split("test")[:test_limit]
    hard = load_split("test_hard")[:test_limit]
    log = {"model": MODELS[name], "val_f1_macro": {}}

    # 1. zero-shot and each few-shot candidate on val
    for label, shots in [("zeroshot", ())] + [(f"fewshot_{k}", tuple(v)) for k, v in FEWSHOT_SETS.items()]:
        recs = run(tok, model, val, shots, batch_size)
        write_predictions(f"{name}_{label}", recs, "val")
        log["val_f1_macro"][label] = evaluate(recs)[0]["f1_macro"]
        print(f"{name} val {label}: f1_macro={log['val_f1_macro'][label]:.3f}")
    best = max(FEWSHOT_SETS, key=lambda k: log["val_f1_macro"][f"fewshot_{k}"])
    log["chosen_fewshot_set"], log["chosen_fewshot_ids"] = best, FEWSHOT_SETS[best]
    print(f"{name}: chosen few-shot set {best} (by val only)")

    # 2. test, once per approach
    latency = {}
    for label, shots in [("zeroshot", ()), ("fewshot", tuple(FEWSHOT_SETS[best]))]:
        recs = run(tok, model, test, shots, batch_size)
        write_predictions(f"{name}_{label}", recs, "test")
        s = evaluate(recs)[0]
        latency[f"{name}_{label}"] = single_latency(tok, model, test, shots)
        log[f"test_{label}"] = s
        print(f"{name} test {label}: f1_macro={s['f1_macro']:.3f} json_valid={s['json_valid']:.2f} "
              f"latency={latency[f'{name}_{label}']:.2f}s")
        # the hard test set: same approach, same examples, run once
        recs = run(tok, model, hard, shots, batch_size)
        write_predictions(f"{name}_{label}", recs, "hard")
        log[f"hard_{label}"] = evaluate(recs)[0]
        print(f"{name} hard {label}: f1_macro={log[f'hard_{label}']['f1_macro']:.3f}")

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"selection_{name}.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    lat_path = RESULTS / "latency_open_models.json"
    all_lat = json.loads(lat_path.read_text()) if lat_path.exists() else {}
    all_lat.update(latency)
    lat_path.write_text(json.dumps(all_lat, indent=2), encoding="utf-8")
    del model
    return log
