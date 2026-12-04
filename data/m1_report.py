"""Summarise the scored M1 round. For Hindi: overall WER, spread across districts, agreement
between models, the draft worst-20 set, what [unintelligible] tags and clip length do to district
WER, and M0 against M1 in the districts both have. Then every language's WER.

    uv run python data/m1_report.py

Reads the published rounds in ../frontend/data/ (m1.json and M0's baseline.json) and M1's
transcripts in results/m1/. The numbers in notes/results.md ("M1 Hindi" and "M1, all 30
languages") come from it.
"""
import json
import sys
from collections import defaultdict
from glob import glob

import numpy as np

from atlas_eval.normalize import lenient, normalise
from atlas_eval.score import align, char_errors, counts, rank_corr, read_jsonl, spaced, strip_unheard

sys.stdout.reconfigure(encoding="utf-8")
A = json.load(open("../frontend/data/m1.json", encoding="utf-8"))
models = A["models"]
short = {"indicconformer-rnnt": "IndicConformer", "omniASR_LLM_3B_v2-float16": "Omnilingual", "whisper-large-v3": "Whisper"}
D = [d for d in A["districts"] if "Hindi" in d["results"]]
R = {d["id"]: d["results"]["Hindi"] for d in D}
name = {d["id"]: f'{d["name"]}, {d["state"]}' for d in D}
state = {d["id"]: d["state"] for d in D}

# Overall WER with a speaker bootstrap
clips = read_jsonl("data/manifests/m1_hindi.jsonl")
hyp = {m: {t["id"]: t["hyp"] or "" for t in read_jsonl(f"results/m1/{f}.jsonl")}
       for m, f in zip(models, ["indicconformer", "omnilingual", "whisper"])}
per = defaultdict(lambda: np.zeros((len(models), 4)))
rows = defaultdict(list)  # model -> (district, words, errors, insertions, has [unintelligible]) per clip
for c in clips:
    for k, m in enumerate(models):
        h = hyp[m][c["id"]]
        h = strip_unheard(c["text"], h)
        al = align(normalise(c["text"]), h)
        e, n = counts(al)
        per[c["speaker"]][k] += [e, n, *counts(align(lenient(c["text"]), lenient(h)))]
        rows[m].append(((c["state"], c["district"]), n, e, sum(o == "I" for o, _, _ in al), "[unintelligible]" in c["text"]))
a = np.array(list(per.values()))
tot = a.sum(0)
boot = a[np.random.default_rng(0).integers(0, len(a), (1000, len(a)))].sum(1)
print(f"{len(clips)} clips, {len(a)} speakers, {len(D)} districts, {int(tot[0, 1])} reference words\n")
print("| Model | WER | Lenient |\n|---|---|---|")
for k, m in enumerate(models):
    lo, hi = np.percentile(boot[:, k, 0] / boot[:, k, 1], [2.5, 97.5])
    print(f"| {short[m]} | {tot[k, 0] / tot[k, 1]:.1%} ({lo:.1%}–{hi:.1%}) | {tot[k, 2] / tot[k, 3]:.1%} |")

print("\nClips and speakers per district:", "min", min(r[models[0]]["clips"] for r in R.values()),
      "median", int(np.median([r[models[0]]["clips"] for r in R.values()])),
      "| speakers min", min(r[models[0]]["speakers"] for r in R.values()),
      "median", int(np.median([r[models[0]]["speakers"] for r in R.values()])))

print("\nSpread across districts (raw WER):")
for m in models:
    w = sorted(((r[m]["wer"], i) for i, r in R.items()))
    (bw, b), (ww, wd) = w[0], w[-1]
    sep = sum(R[i][m]["ci"][0] > R[b][m]["ci"][1] for _, i in w)
    print(f"  {short[m]}: best {name[b]} {bw:.1%} {R[b][m]['ci']}, worst {name[wd]} {ww:.1%} {R[wd][m]['ci']}, "
          f"ratio {ww / bw:.1f}, median {np.median([x for x, _ in w]):.1%}, "
          f"IQR {np.percentile([x for x, _ in w], 25):.1%}–{np.percentile([x for x, _ in w], 75):.1%}; "
          f"{sep} districts' intervals lie wholly above the best district's")

print("\nDo the models agree on which districts are hard? Rank correlation of district WER:")
ids = sorted(R)
for i in range(3):
    for j in range(i + 1, 3):
        print(f"  {short[models[i]]} vs {short[models[j]]}: {rank_corr([R[d][models[i]]['wer'] for d in ids], [R[d][models[j]]['wer'] for d in ids]):.2f}")

best = {d: min(models, key=lambda m: R[d][m]["wer"]) for d in ids}
print("\nBest model per district:", {short[m]: sum(b == m for b in best.values()) for m in models})

print("\nWorst 20 districts by the best model's WER there (draft of the worst-20 set):")
print("| # | District | Best model | Its WER (95%) | Clips | Speakers |\n|---|---|---|---|---|---|")
w20 = sorted(ids, key=lambda d: -R[d][best[d]]["wer"])[:20]
for n, d in enumerate(w20, 1):
    r = R[d][best[d]]
    print(f"| {n} | {name[d]} | {short[best[d]]} | {r['wer']:.1%} ({r['ci'][0]:.1%}–{r['ci'][1]:.1%}) | {r['clips']} | {r['speakers']} |")
ic = "indicconformer-rnnt"
w20ic = sorted(ids, key=lambda d: -R[d][ic]["wer"])[:20]
print(f"\nOverlap with the 20 worst for IndicConformer alone: {len(set(w20) & set(w20ic))} of 20")
print("\nBest 5 by the best model:", ", ".join(f"{name[d]} {R[d][best[d]]['wer']:.1%}" for d in sorted(ids, key=lambda d: R[d][best[d]]["wer"])[:5]))

belt = {"Uttar Pradesh", "Bihar", "Madhya Pradesh", "Rajasthan", "Haryana", "Delhi", "Jharkhand", "Chhattisgarh", "Uttarakhand", "Himachal Pradesh", "Chandigarh"}
print("\nHindi-belt states vs elsewhere (median district WER):")
for m in models:
    inb = [R[d][m]["wer"] for d in ids if state[d] in belt]
    out = [R[d][m]["wer"] for d in ids if state[d] not in belt]
    print(f"  {short[m]}: belt {np.median(inb):.1%} ({len(inb)} districts), elsewhere {np.median(out):.1%} ({len(out)})")
print("States outside the belt:", sorted({state[d] for d in ids if state[d] not in belt}))

def by_district(rs):
    t = defaultdict(lambda: np.zeros(2))
    for d, n, e, *_ in rs:
        t[d] += [e, n]
    return {d: e / n for d, (e, n) in t.items()}


EDGES = [6, 10, 15, 20, 30]  # bins of reference words per clip


def standardised(rs):
    """District WER as if every district had the same mix of clip lengths."""
    t = defaultdict(lambda: np.zeros((len(EDGES) + 1, 2)))
    for d, n, e, *_ in rs:
        t[d][np.searchsorted(EDGES, n)] += [e, n]
    share = sum(t.values())[:, 1]
    out = {}
    for d, b in t.items():
        ok = b[:, 1] >= 20  # skip a district's bins with under 20 words
        out[d] = (share[ok] * b[ok, 0] / b[ok, 1]).sum() / share[ok].sum()
    return out


print("\nClips whose reference has an [unintelligible] tag, against the rest:")
for m in models:
    cells = []
    for tag in (True, False):
        n, e, i = np.array([r[1:4] for r in rows[m] if r[4] == tag]).sum(0)
        cells.append(f"{'tagged' if tag else 'untagged'} WER {e / n:.1%}, insertions {i / n:.1%}")
    print(f"  {short[m]}: " + "; ".join(cells))
print(f"  {sum(r[4] for r in rows[ic])} tagged clips")
print("Leaving tagged clips out:")
for m in models:
    full, clean = by_district(rows[m]), by_district([r for r in rows[m] if not r[4]])
    ds = sorted(full)
    worst = lambda w: set(sorted(ds, key=lambda d: -w[d])[:20])
    moved = sorted(ds, key=lambda d: clean[d] - full[d])[:5]
    print(f"  {short[m]}: rank correlation with all clips {rank_corr([full[d] for d in ds], [clean[d] for d in ds]):.2f}, "
          f"worst 20 share {len(worst(full) & worst(clean))}; biggest drops " + ", ".join(f"{spaced(d[1])} {full[d]:.1%}→{clean[d]:.1%}" for d in moved))

print("\nClip length (reference words per clip):")
for m in models:
    full, std = by_district(rows[m]), standardised(rows[m])
    ds = sorted(full)
    wpc = by_district([(d, 1, n) for d, n, *_ in rows[m]])  # mean words per clip
    print(f"  {short[m]}: district WER against mean words per clip {rank_corr([full[d] for d in ds], [wpc[d] for d in ds]):.2f}; "
          f"rank correlation of raw and length-standardised WER {rank_corr([full[d] for d in ds], [std[d] for d in ds]):.2f}")

m0 = json.load(open("../frontend/data/baseline.json", encoding="utf-8"))
m0r = {d["id"]: d["results"].get("Hindi", {}) for d in m0["districts"]}
both = [d for d in ids if d in m0r]
print(f"\nM0 against M1 in the {len(both)} districts in both (other clips, other speakers):")
for m, m0m in ((ic, ic), ("whisper-large-v3", "whisper-large-v3"), ("omniASR_LLM_3B_v2-float16", "omniASR_LLM_3B_v2")):
    pairs = [(m0r[d][m0m]["wer"], R[d][m]["wer"]) for d in both if m0m in m0r[d]]
    print(f"  {short[m]}: rank correlation {rank_corr(*zip(*pairs)):.2f}; " + ", ".join(f"{name[d].split(',')[0]} {p:.1%}→{q:.1%}" for d, (p, q) in zip(both, pairs)))

print("\nEvery language: WER over all its clips (95% speaker bootstrap) and CER; a dash where the model doesn't support it.")
print("Reliability is the best model's split-half reliability, for languages in 5 or more districts.\n")
out = {m: {t["id"]: t["hyp"] for t in read_jsonl(f"results/m1/{f}.jsonl")} for m, f in zip(models, ["indicconformer", "omnilingual", "whisper"])}
lang = defaultdict(lambda: defaultdict(lambda: np.zeros((len(models), 4))))  # language -> speaker -> [errors, words, char errors, chars] per model
n_clips = defaultdict(int)
for c in (c for f in sorted(glob("data/manifests/m1_*.jsonl")) for c in read_jsonl(f)):
    n_clips[c["language"]] += 1
    s, ref = lang[c["language"]][c["speaker"]], normalise(c["text"])
    for k, m in enumerate(models):
        if out[m][c["id"]] is not None:
            h = strip_unheard(c["text"], out[m][c["id"]])
            s[k] += [*counts(align(ref, h)), char_errors(ref, h), len(ref)]
print(f"| Language | Clips | Speakers | Districts | {' | '.join(short[m] for m in models)} | Reliability |\n|---|---|---|---|{'---|' * len(models)}---|")
rng = np.random.default_rng(0)
for L in A["languages"]:
    a = np.array(list(lang[L].values()))
    tot, boot = a.sum(0), a[rng.integers(0, len(a), (1000, len(a)))].sum(1)
    ok = [k for k in range(len(models)) if tot[k, 1]]
    cells = ["—"] * len(models)
    for k in ok:
        lo, hi = np.percentile(boot[:, k, 0] / boot[:, k, 1], [2.5, 97.5])
        cells[k] = f"{tot[k, 0] / tot[k, 1]:.1%} ({lo:.1%}–{hi:.1%}), CER {tot[k, 2] / tot[k, 3]:.1%}"
    rel = A["reliability"].get(L, {}).get(models[min(ok, key=lambda k: tot[k, 0] / tot[k, 1])]) if ok else None
    print(f"| {L} | {n_clips[L]} | {len(a)} | {sum(L in d['results'] for d in A['districts'])} | {' | '.join(cells)} | {'—' if rel is None else f'{rel:.2f}'} |")
