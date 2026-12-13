"""Listening audit: are a district's errors in its speech or in its transcripts?

    uv run python audit/audit.py pick m1   # data/manifests/audit_m1.jsonl
    uv run python audit/audit.py page m1   # runs/audit_m1/listener.zip, once the audio is in runs/audit_m1/audio
    uv run python audit/audit.py page m1 "Tehri Garhwal" Saharanpur   # check.zip: those districts only
    uv run python audit/audit.py score m1 RESULTS.jsonl   # the file the listener sends back
    uv run python audit/audit.py agree A.jsonl B.jsonl    # two listeners on the same clips

A round is m0 (all ten M0 districts, 30 clips each) or m1 (15 clips from each of the
draft worst-20 districts, where the best model does worst, and from the 10 where it
does best, so the two ends can be compared). Have a second listener redo a few
districts (check.zip), so the audit also says how far two careful listeners differ.

Up to half of each district's clips are suspects: somewhere in the clip, all three
models wrote the same word in place of a reference word (or all dropped it), after
lenient normalisation. The rest are drawn at random from the district's other clips.
Each row keeps its stratum and the stratum's size, so a reference error rate found
in the sample can be weighted back to the whole district.

The page is one self-contained HTML file next to its audio folder: send the zip, and
the listener unzips it and opens index.html in a browser. No server needed.

`score` treats what the listener heard as the truth. Per district it prints the
reference WER (Vaani's transcript scored against the listener's) and the share
of clips with any reference error. Then, per model, the district's lenient WER
as atlas-eval scores it from results/m0, and that WER corrected: minus the gap between scoring
the audited clips against Vaani and against the listener. Correcting the full
district's WER by the gap is steadier than rescoring 30 clips. Everything is
lenient, since listeners don't follow Vaani's spelling. Each audited clip is
weighted by its stratum's size over the clips audited from it, and intervals
redraw clips within each stratum. Clips marked "Can't tell" are left out.
"""

import json
import random
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from atlas_eval.normalize import lenient, normalise
from atlas_eval.score import BOOTSTRAP, align, build, counts, read_jsonl, spaced, strip_unheard

ROOT = Path(__file__).resolve().parents[1]
MODELS = {"whisper": "Whisper", "omnilingual": "Omnilingual", "indicconformer": "IndicConformer"}
ROUNDS = {
    "m0": {"manifest": "data/manifests/m0.jsonl", "audit": "data/manifests/m0_audit.jsonl", "runs": "results/m0", "out": "runs/audit", "per": 30},
    "m1": {"manifest": "data/manifests/m1_hindi.jsonl", "audit": "data/manifests/audit_m1.jsonl", "runs": "results/m1", "out": "runs/audit_m1", "per": 15,
           "worst": 20, "easiest": 10},
}


def hyps(R):
    return {m: {r["id"]: r["hyp"] or "" for r in read_jsonl(ROOT / R["runs"] / f"{m}.jsonl")} for m in MODELS}


def scores(R):
    """(district, state), spelt as on the site -> {model: its result there, as atlas-eval scores the round}."""
    raw = {m: read_jsonl(ROOT / R["runs"] / f"{m}.jsonl") for m in MODELS}
    ids = {m: rows[0]["model"] for m, rows in raw.items()}
    out = build({c["id"]: c for c in read_jsonl(ROOT / R["manifest"])}, {ids[m]: {r["id"]: r["hyp"] for r in rows} for m, rows in raw.items()})
    return {(d["name"], d["state"]): {m: d["results"]["Hindi"][ids[m]] for m in MODELS} for d in out["districts"]}


def where(c):
    return spaced(c["district"]), spaced(c["state"])


def disputed(ref, hs):
    """Positions of reference words that every model replaced with the same word, or every model dropped."""
    seen = defaultdict(list)  # reference position -> what each model wrote there (None if dropped)
    for h in hs:
        pos = 0
        for op, _, w in align(ref, h):
            if op != "I":
                seen[pos].append(w if op != "C" else "=")
                pos += 1
    return {p for p, ws in seen.items() if len(ws) == len(hs) and "=" not in ws and len(set(ws)) == 1}


def pick(rnd):
    R = ROUNDS[rnd]
    H, per = hyps(R), R["per"]
    group = None
    if "worst" in R:  # only the districts at either end, by the best model's WER there
        s = scores(R)
        ranked = sorted(s, key=lambda d: min(r["wer"] for r in s[d].values()))
        group = {d: "easiest" for d in ranked[: R["easiest"]]} | {d: "worst" for d in ranked[-R["worst"] :]}
    strata = defaultdict(lambda: ([], []))  # district -> (suspects, others)
    for c in read_jsonl(ROOT / R["manifest"]):
        if group is None or where(c) in group:
            ref = lenient(c["text"])
            strata[c["district"], c["state"]][not disputed(ref, [lenient(H[m][c["id"]]) for m in MODELS])].append(c)
    rng, rows = random.Random(0), []
    for (district, state), (suspects, others) in sorted(strata.items()):
        k = min(per // 2, len(suspects))
        extra = {"group": group[spaced(district), spaced(state)]} if group else {}
        for name, pool, n in (("suspect", suspects, k), ("other", others, per - k)):
            rows += [{**c, "stratum": name, "stratum_size": len(pool), **extra} for c in rng.sample(pool, n)]
        print(f"{district}: {len(suspects)} suspects, {len(others)} others; took {k} and {per - k}")
    path = ROOT / R["audit"]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print(f"{len(rows)} clips -> {path}")


def page(rnd, *districts):
    """Build the listening page as a folder, and zip it to send as is.

    The page is blind: one random order across districts, no district names, and numbered
    audio files (Vaani's names can hold the district), so a listener who knows which
    districts are hard can't treat them differently. With no districts it holds every
    audited clip (listener.zip). Given district names as on the site, it holds only theirs
    (check.zip), for a second listener: `agree` compares the two on those clips. The check
    page keeps its answers apart from the full page's, even in the same browser.
    """
    R = ROUNDS[rnd]
    H, OUT = hyps(R), ROOT / R["out"]
    audio = {p.stem: p for p in (OUT / "audio").glob("*") if p.suffix != ".part"}
    rows = [r for r in read_jsonl(ROOT / R["audit"]) if not districts or spaced(r["district"]) in districts]
    unknown = set(districts) - {spaced(r["district"]) for r in rows}
    if unknown:
        sys.exit(f"Not in the audit: {', '.join(sorted(unknown))}")
    missing = [r["id"] for r in rows if r["id"] not in audio]
    if missing:
        sys.exit(f"{len(missing)} clips have no audio in {OUT / 'audio'}, e.g. {missing[0]}")
    random.Random(1).shuffle(rows)  # so neither districts nor suspects come in runs
    key = f"{rnd}-check" if districts else rnd
    dest = OUT / f"lost-in-transcription-audit-{key}"
    shutil.rmtree(dest, ignore_errors=True)
    (dest / "audio").mkdir(parents=True)
    clips = []
    for n, r in enumerate(rows, 1):
        src = audio[r["id"]]
        shutil.copyfile(src, dest / "audio" / f"{n:03}{src.suffix}")
        ref = normalise(r["text"])
        flagged = disputed(lenient(r["text"]), [lenient(H[m][r["id"]]) for m in MODELS])
        clips.append({
            "id": r["id"], "audio": f"audio/{n:03}{src.suffix}",
            "ref": ref, "disputed": sorted(flagged),  # lenient() keeps normalise()'s word positions
            "models": {name: align(ref, normalise(H[m][r["id"]])) for m, name in MODELS.items()},
        })
    data = json.dumps(clips, ensure_ascii=False).replace("</", "<\\/")
    html = (Path(__file__).parent / "listen.html").read_text(encoding="utf-8").replace("__ROUND__", key).replace("__CLIPS__", data)
    (dest / "index.html").write_text(html, encoding="utf-8")
    zipped = shutil.make_archive(str(OUT / ("check" if districts else "listener")), "zip", OUT, dest.name)
    print(f"{len(clips)} clips -> {dest / 'index.html'}, zipped as {zipped}")


def estimate(strata, rng):
    """Weighted column totals for one district, and BOOTSTRAP resamples of them.

    strata: [(stratum_size, array of audited clips × columns)]. Each clip stands for
    stratum_size / audited clips of its stratum; resamples redraw clips within each stratum.
    """
    # ponytail: clips, not speakers, are resampled; fine while audited clips rarely share a speaker.
    point = sum(n / len(a) * a.sum(0) for n, a in strata)
    boot = sum(n / len(a) * a[rng.integers(0, len(a), (BOOTSTRAP, len(a)))].sum(1) for n, a in strata)
    return point, boot


def score(rnd, path):
    R = ROUNDS[rnd]
    rows = {r["id"]: r for r in read_jsonl(ROOT / R["audit"])}
    H, full = hyps(R), scores(R)
    per, skipped = defaultdict(lambda: defaultdict(list)), Counter()
    for r in read_jsonl(path):
        m = rows.get(r["id"])
        if not m:
            continue
        heard, vaani = lenient(r["heard"]), lenient(m["text"])
        if r["unclear"] or not heard:
            skipped[where(m)] += 1
            continue
        e, w = counts(align(heard, vaani))
        cols = [e, w, e > 0, 1, len(vaani.split())]  # reference errors, heard words, clip has one, clip, Vaani words
        for model in MODELS:
            hyp = lenient(H[model][r["id"]])
            cols += [counts(align(vaani, lenient(strip_unheard(m["text"], H[model][r["id"]]))))[0], counts(align(heard, hyp))[0]]
        per[where(m)][m["stratum_size"], m["stratum"]].append(cols)
    group = {where(r): r.get("group") for r in rows.values()}

    rng, fixed, ends = np.random.default_rng(0), defaultdict(dict), defaultdict(list)
    pct = lambda x: f"{x:.1%}"
    print("| District | Clips (can't tell) | Reference WER | Clips with an error | "
          + " | ".join(f"{n}: WER → corrected" for n in MODELS.values()) + " |")
    print("|---" * (4 + len(MODELS)) + "|")
    for (name, state), strata in sorted(per.items()):
        point, boot = estimate([(n, np.array(c, float)) for (n, _), c in strata.items()], rng)
        lo, hi = np.percentile(boot[:, 0] / boot[:, 1], [2.5, 97.5])
        cells = [f"{sum(map(len, strata.values()))} ({skipped[name, state]})",
                 f"{pct(point[0] / point[1])} ({pct(lo)}–{pct(hi)})", pct(point[2] / point[3])]
        for k, (m, label) in enumerate(MODELS.items()):
            ev, eh = 5 + 2 * k, 6 + 2 * k  # errors against Vaani, against the listener
            gap = point[ev] / point[4] - point[eh] / point[1]
            gaps = boot[:, ev] / boot[:, 4] - boot[:, eh] / boot[:, 1]
            r = full[name, state][m]
            # ponytail: the two errors are added as if independent; the audited clips are a subset of the full set.
            half = 1.96 * np.hypot(gaps.std(), (r["ci_lenient"][1] - r["ci_lenient"][0]) / 3.92)
            wer = r["wer_lenient"] - gap
            fixed[label][name] = wer, wer - half, wer + half
            cells.append(f"{pct(r['wer_lenient'])} → {pct(wer)} ({pct(wer - half)}–{pct(wer + half)})")
            ends[group[name, state], label].append((r["wer_lenient"], wer))
        ends[group[name, state]].append(point[0] / point[1])
        print(f"| {name} | " + " | ".join(cells) + " |")

    if None not in group.values():  # M1: does correcting for reference errors close the gap between the two ends?
        mean = lambda key: np.mean(ends[key], 0)
        print(f"\nMean over each group's districts: reference WER, worst {pct(mean('worst'))}, easiest {pct(mean('easiest'))}. Lenient WER → corrected:")
        for label in MODELS.values():
            (w0, w1), (e0, e1) = mean(("worst", label)), mean(("easiest", label))
            print(f"  {label}: worst {pct(w0)} → {pct(w1)}, easiest {pct(e0)} → {pct(e1)}; gap {pct(w0 - e0)} → {pct(w1 - e1)}")

    print("\nGate on corrected WER:")
    for name, d in fixed.items():
        worst, best = max(d, key=lambda k: d[k][0]), min(d, key=lambda k: d[k][0])
        (w, lo, _), (b, _, hi) = d[worst], d[best]
        apart = "overlap" if lo <= hi else "don't overlap"
        print(f"  {name}: {worst} {pct(w)} ÷ {best} {pct(b)} = {w / b:.2f}×; intervals {apart}")


def agree(a, b):
    """WER between two listeners on the clips both heard (neither said "Can't tell"), lenient."""
    heard = [{r["id"]: lenient(r["heard"]) for r in read_jsonl(p) if not r["unclear"] and lenient(r["heard"])} for p in (a, b)]
    both = sorted(heard[0].keys() & heard[1].keys())
    if not both:
        print("No clip was heard by both listeners.")
        return None
    e, w = map(sum, zip(*(counts(align(heard[0][i], heard[1][i])) for i in both)))
    print(f"{len(both)} clips heard by both listeners: they differ by {e / w:.1%} WER (lenient). "
          "A district's reference WER is only meaningful above this.")
    return e / w


if __name__ == "__main__":
    {"pick": pick, "page": page, "score": score, "agree": agree}[sys.argv[1]](*sys.argv[2:])
