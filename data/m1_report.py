"""Summarise a scored M1 Hindi round: overall WER, spread across districts, agreement between
models, the draft worst-20 set, and M0 against M1 in the districts both have.

    uv run python data/m1_report.py

Reads the published rounds in ../frontend/data/ (m1.json and M0's baseline.json) and M1's
transcripts in results/m1/. The numbers in notes/results.md ("M1 Hindi") come from it.
"""
import json
import sys
from collections import defaultdict

import numpy as np

from atlas_eval.normalize import lenient, normalise
from atlas_eval.score import align, counts, rank_corr, read_jsonl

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
for c in clips:
    for k, m in enumerate(models):
        h = hyp[m][c["id"]]
        per[c["speaker"]][k] += [*counts(align(normalise(c["text"]), normalise(h))), *counts(align(lenient(c["text"]), lenient(h)))]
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

m0 = json.load(open("../frontend/data/baseline.json", encoding="utf-8"))
m0r = {d["id"]: d["results"].get("Hindi", {}) for d in m0["districts"]}
both = [d for d in ids if d in m0r]
print(f"\nM0 against M1 in the {len(both)} districts in both (other clips, other speakers):")
for m, m0m in ((ic, ic), ("whisper-large-v3", "whisper-large-v3"), ("omniASR_LLM_3B_v2-float16", "omniASR_LLM_3B_v2")):
    pairs = [(m0r[d][m0m]["wer"], R[d][m]["wer"]) for d in both if m0m in m0r[d]]
    print(f"  {short[m]}: rank correlation {rank_corr(*zip(*pairs)):.2f}; " + ", ".join(f"{name[d].split(',')[0]} {p:.1%}→{q:.1%}" for d, (p, q) in zip(both, pairs)))
