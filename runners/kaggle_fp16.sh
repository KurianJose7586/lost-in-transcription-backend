#!/usr/bin/env bash
# Does Omnilingual transcribe the same in float16 as in bfloat16? A T4 runs bfloat16 slowly
# (7–12 s a clip), so M1 would like float16 (README, "Omnilingual in float16").
#
# 100 M0 clips, ten from each district, in float16, scored against the published bfloat16
# transcripts (results/m0/omnilingual.jsonl). In a notebook set up as in runners/kaggle_m0.sh,
# run this interactively (about 20 minutes; no need to Save Version):
#
#   !cd lost-in-transcription-backend && git pull -q && bash runners/kaggle_fp16.sh
#
# It prints both WERs, how many transcripts are identical, and seconds per clip. If the WERs
# match, run M1 with OMNI_DTYPE=float16 (runners/kaggle_m1.sh).
set -euo pipefail
pip install -q uv
uv sync -q --group data

D=runs/fp16
mkdir -p $D
python3 -c "
import collections, json, sys
n = collections.Counter()
for line in open('data/manifests/m0.jsonl', encoding='utf-8'):
    d = json.loads(line)['district']
    n[d] += 1
    if n[d] <= 10: sys.stdout.write(line)" > $D/clips.jsonl
uv run --group data python data/vaani.py fetch $D/clips.jsonl $D
CUDA_VISIBLE_DEVICES=0 uv run runners/omnilingual.py $D/manifest.jsonl $D/omnilingual.jsonl --dtype float16
uv run python runners/compare.py $D/clips.jsonl results/m0/omnilingual.jsonl $D/omnilingual.jsonl
