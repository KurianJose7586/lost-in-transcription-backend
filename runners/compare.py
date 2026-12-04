"""Score two transcript files on the clips both have, and count the identical transcripts.

    uv run python runners/compare.py CLIPS A.jsonl B.jsonl

runners/kaggle_fp16.sh uses it to check Omnilingual in float16 against bfloat16.
"""

import sys

from atlas_eval.normalize import normalise
from atlas_eval.score import align, counts, read_jsonl, strip_unheard


def compare(clips, a, b):
    """(WER of a, WER of b, identical transcripts, clips compared)."""
    hyps = [{t["id"]: t["hyp"] or "" for t in read_jsonl(p)} for p in (a, b)]
    clips = [c for c in read_jsonl(clips) if c["id"] in hyps[0] and c["id"] in hyps[1]]
    if not clips:
        sys.exit(f"{a} and {b} have no clips in common")
    wers = []
    for h in hyps:
        errors, words = map(sum, zip(*(counts(align(normalise(c["text"]), strip_unheard(c["text"], h[c["id"]]))) for c in clips)))
        wers.append(errors / words)
    same = sum(hyps[0][c["id"]] == hyps[1][c["id"]] for c in clips)
    return *wers, same, len(clips)


if __name__ == "__main__":
    wa, wb, same, n = compare(*sys.argv[1:4])
    print(f"{n} clips\n{sys.argv[2]}: WER {wa:.1%}\n{sys.argv[3]}: WER {wb:.1%}\nidentical transcripts: {same} of {n}")
