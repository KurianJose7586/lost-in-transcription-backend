# Results

Newest first. Every number here can be rebuilt with `atlas-eval` from the raw transcripts. Those live outside git, in `runs/`, until a round is frozen.

## M1, all 30 languages, 4 Dec 2026: three baselines in 149 districts

**Setup.** Every M1 draft, `data/manifests/m1_*.jsonl` (not frozen yet):
- 28,370 clips from 7,903 speakers in 149 districts of 29 states, in 30 languages.
- 100–153 clips per district and language.
- 43 districts have clips in two languages, such as Pune (Marathi and Hindi) and Dakshina Kannada (Kannada and Tulu). Each language is scored on its own.

**Runs.** After Hindi (next entry), two more saved Kaggle runs with `LANGS='*'` did the other 29 languages' 14,493 clips:
- The first, on 3 Dec, finished IndicConformer and Omnilingual. Whisper had reached 25,669 of the 28,370 clips when the 10-hour limit stopped it.
- The second, on 4 Dec, did Whisper's last 2,701 clips in under two hours.

Each run left the earlier lines unchanged, so Hindi's transcripts and numbers stay as in the next entry, and so does the draft worst-20 set.

**Rebuilding.** `cat data/manifests/m1_*.jsonl > runs/m1/clips_all.jsonl`, then `atlas-eval runs/m1/clips_all.jsonl results/m1/*.jsonl -o m1.json --round m1`, rebuilds Kaggle's `atlas.json` exactly. The figures come from the last table of `data/m1_report.py`, which also gives each WER's interval.

WER and CER (%) over all of a language's clips; a dash where the model doesn't support the language:

| Language | Districts | Clips | IndicConformer | Omnilingual | Whisper |
|---|---|---|---|---|---|
| Hindi | 93 | 13,877 | 17.4 / 7.3 | 23.1 / 10.2 | 30.8 / 15.1 |
| Kannada | 13 | 1,973 | 45.9 / 17.2 | 60.4 / 24.8 | 84.4 / 41.4 |
| Telugu | 13 | 1,963 | 36.1 / 12.5 | 54.5 / 21.1 | 81.2 / 37.7 |
| Bengali | 12 | 1,816 | 23.3 / 7.7 | 42.1 / 17.5 | 68.4 / 28.6 |
| Marathi | 8 | 1,212 | 32.3 / 11.0 | 47.6 / 20.3 | 81.0 / 35.7 |
| Chhattisgarhi | 5 | 731 | 52.6 / 22.5 | 49.6 / 21.1 | 64.0 / 28.0 |
| Bhojpuri | 5 | 706 | 42.4 / 19.2 | 44.9 / 19.6 | 57.4 / 25.4 |
| Odia | 4 | 606 | 44.8 / 14.2 | 88.5 / 37.4 | – |
| Maithili | 4 | 555 | 33.4 / 14.6 | 45.2 / 21.3 | 55.6 / 29.6 |
| Tamil | 3 | 453 | 56.2 / 16.3 | 65.7 / 24.5 | 69.9 / 31.0 |
| Malayalam | 3 | 415 | 36.0 / 9.3 | 48.7 / 14.2 | 116.4 / 84.4 |
| Punjabi | 3 | 400 | 22.9 / 8.3 | 32.3 / 13.5 | 75.2 / 32.4 |
| English | 3 | 390 | – | 15.1 / 7.1 | 11.8 / 5.7 |
| Nepali | 2 | 304 | 33.1 / 8.2 | 48.7 / 14.3 | 87.3 / 29.0 |
| Magahi | 2 | 230 | 41.6 / 23.3 | 51.0 / 26.3 | 60.3 / 34.1 |
| Rajasthani | 1 | 153 | 52.8 / 33.6 | 53.2 / 28.2 | 64.2 / 35.8 |
| Garhwali | 1 | 152 | 64.8 / 32.6 | 62.7 / 28.4 | 74.5 / 38.5 |
| Marwari | 1 | 152 | 49.7 / 26.2 | 53.1 / 27.2 | 61.8 / 32.8 |
| Nagamese | 1 | 152 | – | 97.8 / 74.5 | – |
| Assamese | 1 | 151 | 21.6 / 5.7 | 39.3 / 19.2 | 116.4 / 96.2 |
| Bajjika | 1 | 151 | 52.3 / 22.7 | 60.5 / 25.2 | 70.2 / 35.4 |
| Gujarati | 1 | 151 | 19.5 / 5.2 | 26.2 / 8.1 | 46.6 / 16.9 |
| Konkani | 1 | 151 | 49.8 / 19.2 | 69.6 / 32.1 | 81.6 / 38.5 |
| Mizo | 1 | 150 | – | 87.5 / 35.7 | – |
| Halbi | 1 | 116 | 69.3 / 37.2 | 66.8 / 28.0 | 76.8 / 34.6 |
| Khortha | 1 | 109 | 51.1 / 29.7 | 51.1 / 23.6 | 62.2 / 32.3 |
| Tulu | 1 | 103 | 77.1 / 36.7 | 81.9 / 32.8 | 91.2 / 43.7 |

No model supports Chakma (456 clips, 3 districts), Garo (440 clips, 3 districts) or Wancho (152 clips, 1 district).

**Findings:**

- **IndicConformer has the lowest WER in 21 of the 24 languages it supports**, and in 173 of the 185 district-and-language pairs that some model supports.
  - Omnilingual is lower in Chhattisgarhi, Garhwali and Halbi, which it has its own codes for while IndicConformer is told Hindi.
  - Omnilingual's own Bhojpuri, Magahi and Marwari don't beat IndicConformer's Hindi there.
  - Rajasthani and Khortha are ties within the intervals.
  - Whisper is best only in English (11.8% against Omnilingual's 15.1%); IndicConformer has no English.
- **Some numbers measure the wrong script, not mishearing.**
  - Told Malayalam, Whisper writes Malayalam script in only 95 of 415 clips, and mostly Gurmukhi or Devanagari in the rest. Told Assamese, it writes none of 151 clips in Assamese script. So nearly every word is wrong, and since it also writes more words than the references hold, WER passes 100% (116.4% in both).
  - Told Nagamese in Latin script (`nag_Latn`), Omnilingual writes Devanagari in 96 of 152 clips (97.8% WER).
  - Each model was told a language it lists, in Vaani's script, so these are its own failures and are scored.
  - Omnilingual also writes Odia in non-standard spellings and splits Mizo into words differently from the references, so many of its words are a letter or two off: WER 88.5% and 87.5%, CER 37.4% and 35.7%.
- **Neither WER nor CER compares languages.** In languages that build long words, one wrong letter costs a whole word, and CER depends on how a script spells a syllable. For example, IndicConformer's Assamese has a higher WER than its Hindi (21.6% against 17.4%) but a lower CER (5.7% against 7.3%). The map compares districts within one language, and the site doesn't rank languages.
- **Within the bigger languages, districts differ widely and rank consistently.**
  - IndicConformer ranges from 24.7% (Bangalore) to 55.1% (Bijapur) in Kannada, 19.8% (Mahabubabad) to 44.2% (Srikakulam) in Telugu, 15.3% (Alipurduar) to 35.6% (Hailakandi) in Bengali, and 25.1% (Gondia) to 36.5% (Chandrapur) in Marathi.
  - Split-half reliability for the best model is 0.87–0.90 in Hindi, Kannada and Telugu, 0.84 in Bhojpuri, 0.80 in Marathi and 0.73 in Chhattisgarhi, but only 0.52 in Bengali.
  - The other 23 languages are in fewer than five districts, too few to rank, so their maps show one number per district.
- **Kannada and Tamil are hard for every model.** In the errors we read, most were colloquial or dialect forms that Vaani writes as spoken and the models write in the standard language. A reference unrelated to what all three models heard was rare.
- **Five districts have nothing scorable**: the three Garo Hills districts (Garo) and Dhalai and Unakoti in Tripura (Chakma). The site shows them as not supported. Longding's Wancho and West Tripura's Chakma are unsupported too, but their Hindi and Bengali are scored.
- **Contamination isn't checked outside Hindi.** The benchmark check (24 Nov) covers only its Hindi set.

## M1 Hindi, 3 Dec 2026: three baselines in 93 districts

**Setup.** The draft Hindi test set, `data/manifests/m1_hindi.jsonl` (SHA-256 `fa2e2bf0cd3e1efc0be9adab3cdd65d2e548fea2258bfa18605fe35d4b635b55`; not frozen yet):
- 13,877 clips from 3,936 speakers in 93 districts, 257,298 reference words.
- 103–153 clips per district (median 152), from at least 26 speakers (median 42).

It ran in two saved Kaggle runs (`runners/kaggle_m1.sh` with `OMNI_DTYPE=float16`), on 30 Nov and 2 Dec. The second run did only Whisper's last 2,029 clips and left the first run's 11,848 lines unchanged. `atlas-eval` rebuilds Kaggle's `atlas.json` exactly on Windows; only the line endings differ. The figures below come from `data/m1_report.py`, and the test-retest from `data/benchmark.py score runs/bench/manifest.jsonl runs/bench/whisper.jsonl runs/bench/indicconformer.jsonl --retest ../frontend/data/m1.json`. The transcripts are in `results/m1/`. Words a model writes where a reference marks speech `[unintelligible]` or `[inaudible]` aren't counted (see below); the figures first published on 3 Dec counted them.

Intervals are 95%, from 1,000 speaker resamples.

| Model | WER | Lenient |
|---|---|---|
| IndicConformer | 17.4% (17.1–17.8) | 12.5% |
| Omnilingual 3B (float16) | 23.1% (22.7–23.5) | 18.0% |
| Whisper-large-v3 | 30.8% (30.3–31.3) | 26.0% |

**Findings:**

- **IndicConformer is the best model in all 93 districts.** The benchmark check suggests Vaani in its training data flatters it by about a point, which doesn't change the order.
- **Districts differ a great deal, and the models agree on which are hard.**
  - IndicConformer ranges from 9.6% (7.9–11.4) in Saharanpur to 29.6% (24.0–35.4) in Tehri Garhwal, 3.1 times as much. The intervals of 70 of the 93 districts lie wholly above Saharanpur's. The middle half of districts falls between 13.7% and 19.4%.
  - Omnilingual ranges 2.9-fold and Whisper 2.6-fold, with the same worst district.
  - M0's gate criterion (worst at least 1.5 times best, intervals apart) passes easily for every model. The listening audit is still to come.
  - The models' district WERs have rank correlations of 0.92–0.95 with each other. Split-half reliability is 0.88–0.89, against 0.44–0.49 on the benchmark.
- **The hardest districts form recognisable groups:**
  - the Uttarakhand hills (Tehri Garhwal, Uttarkashi, about 30%)
  - Bhojpuri-speaking eastern Uttar Pradesh (Ghazipur, Gorakhpur, Varanasi, Deoria)
  - Chhattisgarh (Jashpur, Bilaspur, Sarguja, Sukma, Kabirdham)
  - Marwari-speaking Rajasthan (Churu, Nagaur)
  - Hindi recorded in Maharashtra and Andhra Pradesh (Sindhudurg, Solapur, Pune, Dhule; Chittoor, Anantpur)

  The easiest are Saharanpur, Bhopal, Ranchi, Kamrup Metropolitan and Deoghar, at 10–11%.
- **Outside the Hindi belt is no harder.** For IndicConformer, the median district WER is 15.0% across the 22 districts outside the belt and 16.4% across the 71 inside it. The other two models point the same way.
- **The ranking reproduces on other recordings of the same districts, where there are enough of them.**
  - Vaani-Benchmark-V1.0 has other speakers in 73 of M1's districts, with 10–160 segments each (median 40). Over all 73, the rank correlation with M1's district WER is only 0.40 for IndicConformer and 0.43 for Whisper. An earlier version of this note read that as the ranking only partly holding.
  - That low figure comes mostly from the benchmark's small districts. Keeping only districts with more segments, it rises (intervals resample districts):

    | Benchmark segments | Districts | IndicConformer | Whisper |
    |---|---|---|---|
    | any | 73 | 0.40 (0.14–0.63) | 0.43 (0.20–0.64) |
    | 30+ | 58 | 0.62 (0.38–0.78) | 0.60 (0.37–0.76) |
    | 40+ | 40 | 0.81 (0.65–0.89) | 0.75 (0.53–0.85) |
    | 50+ | 26 | 0.84 (0.66–0.93) | 0.79 (0.54–0.92) |

  - So where the benchmark measures a district well, the two sets largely agree on how hard it is. Districts picked by benchmark size aren't a random subset, and their intervals are wide, so this is strong support, not proof.
  - Scoring the benchmark against all three of its transcriptions gives 0.68 and 0.75 on the 40+ districts, so the agreement doesn't depend on which transcription is the reference. District WER doesn't track how much the benchmark's three transcribers disagree with each other (0.17 and −0.01).
  - Omnilingual isn't compared: the benchmark's run is in bfloat16 and covers 3,264 segments only. M0 against M1 in their ten shared districts gives 0.26, 0.62 and 0.78 for IndicConformer, Whisper and Omnilingual, too few districts to read much into.
  - What this doesn't settle: both sets come from Vaani, and may share each district's transcription vendor. The listening audit, and which vendor transcribed each district (asked of the Vaani team), still decide whether a hard district's errors are in its speech or its transcripts.
- **`[unintelligible]` and `[inaudible]` stretches aren't scored** (decided 3 Dec).
  - 674 of the 13,877 references mark a stretch of speech as `[unintelligible]`, and 56 more as `[inaudible]`. `normalise()` drops the tag, so whatever a model heard there counted as inserted words. In the 674 clips, IndicConformer inserted 11.5% as many words as the references hold, against 1.8% in clips without a tag (scored as first published).
  - `strip_unheard()` in `atlas_eval/score.py` now drops the words a model inserts in the run of errors around a tag, up to the nearest word it got right on each side. In the 674 clips, insertions fall to 3.3%. Their other errors still count, and they stay harder clips: 26.2% WER against 16.9%.
  - Against the round first published (frontend commit `aa676ec`), overall WER falls by 0.2–0.5 points and the ranking barely moves (rank correlation 0.995 or more). Charkhi Dadri falls most, 18.2% to 16.0% for IndicConformer, then Sindhudurg (25.2% to 23.5%) and Gorakhpur (22.6% to 21.2%).
  - Leaving tagged clips out instead would also drop their other words, and so flatter the districts with many of them: Chittoor would fall a further 2.8 points and Gorakhpur 2.2.
- **Clip length doesn't explain the ranking.** Districts with longer clips have higher WER: the rank correlation with mean words per clip is 0.79–0.81. But giving every district the same mix of clip lengths leaves the ranking almost unchanged (0.93–0.97 with raw WER). So the hard districts are hard at every clip length.
- **Draft worst-20 set.** The plan defines it as the 20 districts where the best open model does worst. IndicConformer is best everywhere, so these are its 20 worst:
  - Tehri Garhwal, Uttarkashi, Churu, Chittoor, Nagaur, Jashpur, Sindhudurg, Ghazipur, Bilaspur, Gorakhpur, Sarguja, Varanasi, Solapur, Sahebganj, Sukma, Dhule, Pune, Kabirdham, Jamtara, Bhagalpur.
  - They range from 29.6% down to 19.5%, and most intervals are about ±4 points wide, so the districts near the cut could swap with the next few. Places 19 to 23 (Jamtara 19.6%; Bhagalpur 19.5%; Anantpur, Deoria and Balrampur 19.4%) are within 0.2 points of each other. The `[unintelligible]` rule moved Anantpur and Deoria from 18 and 19 to 21 and 22. Not frozen.

## Omnilingual in float16, 30 Nov 2026

**Setup.** `runners/kaggle_fp16.sh` on a Kaggle T4: Omnilingual LLM 3B v2 in float16 on 100 M0 clips, the first ten of each district (2,177 reference words). `runners/compare.py` scored the clips against M0's bfloat16 transcripts (`results/m0/omnilingual.jsonl`). The float16 transcripts are in `runs/fp16/omnilingual.jsonl`, outside git.

| | WER | Seconds per clip |
|---|---|---|
| bfloat16 (M0) | 17.2% | 7–12 |
| float16 | 17.5% | 1.5 |

**Findings:**

- 87 of the 100 transcripts are identical. On the 13 that differ, float16 makes 64 word errors and bfloat16 59. float16 does better on 4 of them, worse on 7, and the same on 2.
- Every difference is a word or two: है against हैं, और against ओर, a leading और, a doubled को, one name spelt another way. One poorly recognised Rohtak clip differs in four words, and both versions are wrong there. Nothing looks like float16 breaking down, which would show as garbage or empty output.
- Some of the 13 differences may not come from the dtype at all. M0 batched these clips with different neighbours, and padding changes the arithmetic. A bfloat16 rerun of the same 100 clips would measure that; it wasn't run.
- float16 is 5–8 times faster. M1 Hindi (13,877 clips) needs about 6 T4-hours of Omnilingual rather than 27–46, so Whisper (about 17 hours) becomes the slowest model.
- **Caveat.** Comparing M1's Omnilingual numbers with M0's or the benchmark's (both bfloat16) mixes in this difference of about 0.3 points. Within M1, every district is in float16, so the map isn't affected.

## Vaani-Benchmark-V1.0, 24 Nov 2026: the held-out contamination check (Hindi)

**Setup.** The Hindi set of `ARTPARK-IISc/Vaani-Benchmark-V1.0`: 5,050 segments from 1,062 speakers in 102 districts, 10.9 hours, none 40 s or longer. Each segment has three independent transcriptions. The set was published after IndicConformer and is in neither Vaani repository. The three M0 models ran with M0's settings on Kaggle (`runners/kaggle_bench.sh`), and `data/benchmark.py score` scored them in two ways:

- **The benchmark's own WER** is approach 3 of Vaani's evaluation toolkit. A word counts as an error only if no transcription has it right, and a deletion only if all three transcriptions delete it.
- **Our WER** is against transcription 1 with `normalise()`, as on M0.

Intervals are 95%, from 1,000 speaker resamples. Omnilingual finished 3,264 segments before the week's Kaggle GPU hours ran out. Those are the first in file order, not a random sample, so its numbers cover those segments only. Its last 1,786 segments are still to run.

All 5,050 segments:

| Model | Benchmark's own WER | Our WER | Lenient |
|---|---|---|---|
| IndicConformer | 13.2% | 16.2% (15.6–17.0) | 12.0% |
| Whisper-large-v3 | 26.0% | 29.6% (28.5–30.7) | 26.0% |
| Transcription 2 | | 8.7% (8.2–9.4) | 7.0% |
| Transcription 3 | | 11.1% (10.5–11.7) | 8.7% |

The 3,264 segments Omnilingual finished (694 speakers):

| Model | Benchmark's own WER | Our WER | Lenient |
|---|---|---|---|
| IndicConformer | 13.8% | 17.2% (16.4–18.0) | 12.8% |
| Omnilingual 3B | 17.8% | 21.3% (20.4–22.3) | 17.5% |
| Whisper-large-v3 | 27.2% | 31.3% (29.9–32.6) | 27.6% |
| Transcription 2 | | 10.1% (9.4–10.8) | 7.9% |
| Transcription 3 | | 11.8% (11.1–12.5) | 9.3% |

**The contamination check.** A model trained on Vaani's main release has heard M0's speakers but not the benchmark's, so it should lose more than the others going from M0 to the benchmark. The benchmark is harder for every model, so compare each model's ratio of benchmark WER to M0 WER (our WER both times), and then the ratios against each other. That cancels what the two sets do to every model alike, though not what they do to one model alone.

| Model | Segments | M0 WER | Benchmark WER | Benchmark ÷ M0 | Lenient, benchmark ÷ M0 |
|---|---|---|---|---|---|
| IndicConformer | 5,050 | 13.3% | 16.2% | 1.22 (1.15–1.30) | 1.28 (1.18–1.40) |
| Whisper-large-v3 | 5,050 | 25.9% | 29.6% | 1.14 (1.08–1.21) | 1.18 (1.11–1.26) |
| IndicConformer | 3,264 | 13.3% | 17.2% | 1.29 (1.21–1.39) | 1.37 (1.25–1.50) |
| Omnilingual 3B | 3,264 | 18.6% | 21.3% | 1.15 (1.07–1.23) | 1.19 (1.10–1.29) |
| Whisper-large-v3 | 3,264 | 25.9% | 31.3% | 1.21 (1.14–1.28) | 1.25 (1.17–1.35) |

**Findings:**

- **The pipeline reproduces the published number.** IndicConformer scores 13.2% on the benchmark's own measure, exactly its published Hindi WER. So the fetch, the runner and the scoring match the benchmark's.
- **IndicConformer loses more than the others on held-out speakers. The gap is small, and it is real.**
  - Its ratio against Whisper's is 1.07 (1.02–1.12), or 1.08 (1.03–1.15) lenient. Against Omnilingual's, on the segments both have, it is 1.13 (1.08–1.18).
  - That fits some Vaani in IndicConformer's training data. It agrees with the train against held-out check on M0, where IndicConformer's ratio against Whisper's was 0.93 (0.86–1.01).
  - It is worth about a point of WER. Had IndicConformer lost what Whisper loses, it would score about 15.2% here, not 16.2%, so M0 flatters it by roughly one point.
  - Region explains a little of it. M0's districts are all in Hindi-belt states, and about half the benchmark's aren't. On the benchmark's Hindi-belt states alone (2,589 segments), the ratio against Whisper's is 1.06 (1.01–1.11), or 1.06 (1.00–1.13) lenient. Against Omnilingual's, on the shared segments there, it is 1.10 (1.05–1.15). The gap shrinks but stays.
  - The two sets also differ in how the speech was segmented and in which batches transcribed it, which a ratio of ratios can't rule out. Only AI4Bharat can say what IndicConformer was trained on, so ask them (vaani_email_draft.md).
- **IndicConformer's lead survives.** It scores 16.2% against Whisper's 29.6% on the whole set, and 17.2% against Omnilingual's 21.3% on the shared segments.
- **Omnilingual shows no sign of it.** It loses slightly less than Whisper: 0.95 (0.91–0.99), or 0.95 (0.90–1.00) lenient. Those are the first 3,264 segments only, which are harder than the rest: Whisper scores 31.3% on them and 29.6% on all 5,050.
- **Human transcribers disagree by 9–11%.**
  - Transcriptions 2 and 3 score 8.7% and 11.1% against transcription 1, or 7.0% and 8.7% lenient.
  - No model can meaningfully score below that against a single transcription. IndicConformer's 16.2% is 5.1 to 7.5 points above it.
- **Districts where transcribers disagree are only a little harder for the models.** (Corrected 26 Nov; the first version of this section said 0.42.)
  - Disagreement is measured as transcription 2 scored against transcription 3. Across the 102 districts, its rank correlation with WER is 0.23 for IndicConformer and 0.24 for Whisper. On the shared segments it is 0.26, 0.38 for Omnilingual and 0.29 for Whisper.
  - Scoring transcriptions 2 and 3 against transcription 1 instead gives 0.42 and 0.40. That is inflated: the models' WER is scored against transcription 1 too, so a district whose transcription 1 is poor raises both. About half of the apparent link is errors in transcription 1, not speech that people find ambiguous.
  - `data/benchmark.py score` also prints each district's three-reference WER, which a poor transcription 1 can't raise.
  - Among districts with at least 50 segments, IndicConformer does worst in Sarguja, Chhattisgarh, at 22.8%, then Bihar's Jamui, Gopalganj and Bhagalpur, at about 17%. It does best in Madhya Pradesh: Dhar 5.6%, Katni 7.0% and Bhopal 7.9%.
- **District rankings are only moderately reliable at the benchmark's sample sizes.**
  - Split-half reliability is the rank correlation between the district WERs from two random halves of each district's speakers, averaged over 200 splits and corrected to full size (Spearman–Brown). It is 0.49 for IndicConformer and 0.45 for Whisper across the 102 districts; 38 of them have fewer than 30 segments.
  - On M0's ten districts, with about 150 clips each, it is 0.67 for IndicConformer, 0.82 for Omnilingual and 0.82 for Whisper (`atlas-eval` prints it for every round).
  - Four M0 districts are also in the benchmark, with other speakers and transcribers (`benchmark.py score --retest runs/m0/atlas.json`):

    | District | Benchmark segments | IndicConformer, M0 | IndicConformer, benchmark | Whisper, M0 | Whisper, benchmark |
    |---|---|---|---|---|---|
    | Kabirdham | 26 | 16.1% | 22.6% | 31.9% | 51.7% |
    | Rohtak | 110 | 16.1% | 9.8% | 29.7% | 17.2% |
    | Katni | 105 | 11.5% | 7.0% | 20.1% | 16.8% |
    | Dhar | 105 | 12.9% | 5.6% | 22.6% | 14.3% |

  - Kabirdham stays the hardest, on only 26 segments. Rohtak, second-hardest on M0 and the district behind the lenient gate for all three models, is one of the easier districts on the benchmark. Four districts can't settle whether district ranks replicate. M1's Hindi districts against the benchmark's will (`--retest` on M1's round), and the M0 gate stays provisional until the listening audit.
- **IndicConformer returned nothing for 12 segments.** All 12 are noisy: every reference opens with a noise tag (`<noise>`, `<static noise>`, `<bird sound>`), and on the same segments Whisper invents text, including its familiar "सब्सक्राइब करें". They count as all deletions, which is fair: the speech is there.
- **Kaggle speeds, for planning M1:**
  - Whisper took 6.2 hours for all 5,050 segments on a T4.
  - Omnilingual took 7–12 s a segment on the other T4, probably because its default bfloat16 isn't native on a T4. At that pace, M1's 28,370 clips would take it 55 to 95 hours.
  - IndicConformer took 2.4 hours on the CPU alone, which uses no GPU hours.

## M1, 23 Nov 2026: test sets from Vaani's official split (drafts)

**Setup.** `data/m1.py` reads every row of the test split in `ARTPARK-IISc/Vaani-transcription-part`, small columns only. 64 of its 90 languages have a test split; the other 26 have train only. The rules are M0's, with one change: a real speaker ID, under 40 s, a non-empty normalised transcript, no speaker in two districts, and at most 4 clips per speaker instead of 8 (see decisions.md). A district qualifies with 100 usable clips, and its draft takes 150 where it can. Counts for every language and district are in `data/m1_test_survey.tsv`. The drafts are `data/manifests/m1_{language}.jsonl`, not frozen yet.

| Language | Districts in test split | Qualifying | Clips | Speakers | Hours |
|---|---|---|---|---|---|
| Hindi | 130 | 93 | 13,877 | 3,936 | 24.7 |
| Kannada | 14 | 13 | 1,973 | 546 | 3.9 |
| Telugu | 23 | 13 | 1,963 | 537 | 3.5 |
| Bengali | 34 | 12 | 1,816 | 514 | 2.9 |
| Marathi | 24 | 8 | 1,212 | 344 | 2.1 |
| Chhattisgarhi | 9 | 5 | 731 | 206 | 1.3 |
| Bhojpuri | 14 | 5 | 706 | 216 | 1.4 |
| Odia | 5 | 4 | 606 | 152 | 1.0 |
| Maithili | 20 | 4 | 555 | 160 | 1.1 |
| 21 more languages, 1–3 districts each | 101 | 35 | 4,931 | 1,292 | 7.4 |
| **All 30** | **374** | **192** | **28,370** | **7,903** | **49.4** |

**Findings:**

- **The atlas can cover 149 of the test split's 162 districts** in at least one language. Hindi alone covers 93. Hindi was also recorded outside the Hindi belt, so its map includes districts such as Bangalore and Krishna.
- **A Vaani speaker is the name's speaker part, not the speaker and session together.** The split repository has no speakerID column. The main repository's ID is the state's and district's first two letters plus the speaker part of the audio file name (Patna: `BIPA_…`). This reproduces all 793 M0 speaker hashes, so one person has the same hash in M0 and M1. Taking the following session part as well would count 102,825 speakers in Hindi's test split instead of 11,481.
- **The official split keeps speakers apart, not images.** In Hindi, every generic test image and 73% of district-specific ones also appear in train. 80% of the Hindi draft's clips describe an image that train clips also describe. In the other large languages, 95–100% of generic-image clips and 20–79% of specific-image clips share their image with train. Dropping those clips would leave 67 Hindi districts with 100 clips, against 93.
- **Holding the draft's images out of training would cost 44.5% of Hindi's training clips** (`m1.py images Hindi`, 26 Nov). Of 424,964 train clips, 178,664 (42.0%) describe a generic image the Hindi draft uses and 10,625 (2.5%) a district-specific one. So the test sets stay as drafted. Kaan leaves out only the 2.5%, and its results are reported on generic-image and specific-image clips separately (decisions.md, 26 Nov).
- **Every qualifying district is on the map.** `data/vaani_districts.tsv` gained 16 districts that only the split repository has, mostly in Kerala, Tamil Nadu and Telangana.
- **40 M0 speakers are in the Hindi draft** (corrected 26 Nov from 22). M0 drew from all three splits, so that is expected; M0 isn't training data.
- **No speaker ID collides.** Rebuilding speaker IDs from the first two letters of state and district could give two people in one state the same ID, and `usable()` would drop both. Across all 64 test languages, none of the 23,191 speaker IDs comes from two different speakers.
- **Every clip now says whether its image is also in train** (`image_in_train`, 26 Nov): 21,866 of the 28,370 clips. The drafts are otherwise unchanged; the Hindi draft's SHA-256 is now `fa2e2bf0cd3e1efc0be9adab3cdd65d2e548fea2258bfa18605fe35d4b635b55`.

## M0, 22 Nov 2026: three baselines

**Setup.** Ten Hindi districts (`data/m0_districts.tsv`), 1,511 clips from 793 speakers (`data/manifests/m0.jsonl`), run on a Kaggle T4. Models: Whisper-large-v3 (faster-whisper), Omnilingual ASR `omniASR_LLM_3B_v2` with a Hindi hint, and IndicConformer 600M. WER uses `normalise()`, and lenient WER uses `lenient()`. Intervals are 95%, from 1,000 speaker resamples. Rows are ordered by the best model's WER, worst first. The raw transcripts are in `results/m0/`. On 26 Nov each district got its own bootstrap seed, so adding districts never moves another's interval; that moved these intervals by at most 0.5 points, and the gate below still holds.

**M0 can never evaluate Kaan.** 967 of its clips are in Vaani's official train split (below), which Kaan trains on. Compare Kaan with the baselines on M1 only.

| District | Whisper-large-v3 | Omnilingual 3B | IndicConformer |
|---|---|---|---|
| Kabirdham | 31.9% (29.5–34.2) | 23.4% (21.5–25.2) | 16.1% (14.7–17.9) |
| Rohtak | 29.7% (25.9–33.5) | 21.6% (18.1–25.2) | 16.1% (13.4–18.7) |
| West Champaran | 28.2% (23.7–33.4) | 20.5% (17.4–23.8) | 14.5% (12.2–17.1) |
| Dhar | 22.6% (18.9–26.2) | 15.0% (11.6–18.4) | 12.9% (10.4–15.4) |
| Patna | 23.7% (20.7–27.0) | 19.4% (15.7–23.3) | 12.6% (10.5–15.2) |
| Lucknow | 24.0% (21.5–26.3) | 16.0% (13.7–18.4) | 12.3% (10.3–14.4) |
| Garhwa | 22.2% (20.2–24.1) | 15.6% (13.5–17.7) | 11.8% (10.3–13.4) |
| Bikaner | 26.1% (23.8–28.5) | 18.4% (16.2–20.5) | 11.5% (10.1–13.3) |
| Katni | 20.1% (15.7–24.0) | 14.0% (10.7–17.3) | 11.5% (8.7–14.1) |
| Lalitpur | 21.7% (18.9–24.6) | 14.8% (12.4–17.3) | 10.2% (8.4–12.2) |
| **All ten** | **25.9%** | **18.6%** | **13.3%** |

Lenient WER on the same clips:

| District | Whisper-large-v3 | Omnilingual 3B | IndicConformer |
|---|---|---|---|
| Kabirdham | 25.9% | 16.9% | 11.4% |
| Rohtak | 26.2% | 18.7% | 12.3% |
| West Champaran | 24.7% | 16.9% | 10.9% |
| Dhar | 19.4% | 11.6% | 8.9% |
| Patna | 20.3% | 16.0% | 8.6% |
| Lucknow | 20.4% | 13.5% | 8.8% |
| Garhwa | 18.6% | 11.8% | 7.5% |
| Bikaner | 22.2% | 14.9% | 7.9% |
| Katni | 16.7% | 10.5% | 7.4% |
| Lalitpur | 18.3% | 11.4% | 7.0% |
| **All ten** | **22.0%** | **14.7%** | **9.3%** |

**Gate.** Passes for all three models, under both measures:

| Model | Measure | Worst ÷ best | Intervals |
|---|---|---|---|
| Whisper | WER | 1.58× (Kabirdham vs Katni) | Don't overlap |
| Whisper | Lenient | 1.57× (Rohtak vs Katni) | Don't overlap |
| Omnilingual | WER | 1.67× (Kabirdham vs Katni) | Don't overlap |
| Omnilingual | Lenient | 1.78× (Rohtak vs Katni) | Don't overlap |
| IndicConformer | WER | 1.58× (Kabirdham vs Lalitpur) | Don't overlap |
| IndicConformer | Lenient | 1.77× (Rohtak vs Lalitpur) | Don't overlap |

The label audit still has to confirm it.

**Findings:**

- **All three models find the same districts hard.** Kabirdham, Rohtak and West Champaran are the worst three for every model. Rank correlations between models are 0.95 (Whisper and Omnilingual), 0.83 (Omnilingual and IndicConformer) and 0.82 (Whisper and IndicConformer). So the effect belongs to the districts, not to one model. It could still be the districts' *transcribers* rather than their speech, though; the audit separates the two.
- **IndicConformer wins every district, and every lead is real.** A paired speaker bootstrap puts Omnilingual behind it by 2.1 points in Dhar (0.2 to 4.3) up to 7.2 points in Kabirdham (5.3 to 9.0). E2 ("no model wins more than 80% of districts") fails on M0. The catch: IndicConformer's model card doesn't say what it was trained on. If that includes Vaani, its lead is inflated, so settle contamination before M1 freezes the baselines.
- **Kabirdham's transcripts need checking first.** In 93 of its 151 clips, all three models agree on a word the reference doesn't have; elsewhere it's 20 to 41 clips per district. Many are words all three models drop (है, एक, अ), and spellings such as बहौत and गयी. So part of Kabirdham's top rank may come from its transcripts, not its speech. The listening audit samples 15 of these clips per district (`audit/`).
- **Omnilingual writes formal Hindi.** Its top substitutions turn Vaani's spoken forms into written ones: बहोत→बहुत (148), पे→पर (108), ये→यह (94), plus है/हैं both ways (355). Lenient scoring forgives these and takes it from 18.6% to 14.7%. It wrote no Latin script and produced no runaway output.
- **About a third of IndicConformer's errors are spelling, not hearing.** The main ones are है/हैं (401), Vaani writing the spoken बहोत (148), and dropped nasal marks such as मे/में. Lenient scoring removes them, and the district spread holds.
- **Whisper's errors are mostly near-miss spellings.** 78% are substitutions: aspiration and vowel-length slips such as छोटे→चोटे, सामान→समान, ऊपर→उपर and दिखाई→देखाई, on top of the same variants. 99% of its output is Devanagari, and there were no runaway hallucinations.
- **The best open model is already at 10–16% WER.** Absolute-point targets for Kaan won't work, so convert them to relative ones at the M0 revision (see EXPECTED_RESULTS.md).
- **Dialect replacement (E3) has too little data here.** Vaani glossed only 91 dialect words with their standard Hindi in this slice. E3 needs the planned hand-labelled errors.

**Error taxonomy.** A random 50 of each model's word errors (strict WER), read as text without the audio, so what was said is a judgement from context. Every one is in `notes/m0_errors.tsv`, with its clip.

| Kind | Whisper | Omnilingual | IndicConformer |
|---|---|---|---|
| Misheard: a different word, or garbled | 16 | 13 | 13 |
| Spelling variant that lenient WER forgives (है/हैं, बहोत/बहुत, ये/यह) | 6 | 14 | 8 |
| Other spelling of the same word (दीवार/दिवार, वगैरा/वगैरह) | 14 | 9 | 5 |
| Word boundary: joined or split words, acronyms letter by letter | 4 | 4 | 9 |
| Short word dropped or added (है, में, और) | 2 | 4 | 4 |
| Grammatical ending (रहे/रही, बच्चे/बच्ची) | 2 | 1 | 4 |
| Disfluency: a repeat, filler or cut-off word | 2 | 2 | 2 |
| Dialect form written as standard Hindi | 0 | 3 | 2 |
| Number in digits | 2 | 0 | 0 |
| English in Latin script | 1 | 0 | 0 |
| Reference probably wrong | 1 | 0 | 3 |

- **Only a quarter to a third of errors are plain mishearing.** The rest are mostly about writing: spelling accounts for 20, 23 and 13 of 50, word boundaries for 4, 4 and 9.
- **IndicConformer's boundary errors are mostly acronyms.** It writes ई सी ई where Vaani writes ईसीई, and डी ए एम सी for डीएमसी; the rest are compounds such as जो कि and जोकि. A lenient rule that joins runs of single letters would take most of these. It would change published numbers, so decide it together with the audit's spelling findings.
- **Whisper's spelling errors are near misses that lenient WER doesn't cover**: दीवार→दिवार three times in 50, plus vowel length, aspiration and doubled consonants.
- **Dialect forms are 5 of 150 errors**: री→रही, जे→जहां, पत्थल→पत्थर, ए→ये, and पीना for a spoken पिन्हा. That is far below E3's "more than a quarter". But text can't show dialect that Vaani's transcribers already wrote as standard Hindi. In one West Champaran clip the reference has पहना where the speaker seems to say पिन्हा, so E3 needs the audio.
- **The reference looks wrong in 4 of 150**: रावट for टावर, गोल for गोल्ड, कल for काले, and a phrase the reference seems to drop. The audit measures this properly.
- **Digits and Latin script are rare.** They make up 0.4% and 2.9% of all Whisper's errors, and none of the other two models'. The normaliser leaves both as errors.

**Contamination and Vaani's official split** (sources checked 22 Nov 2026):

- **No source lists Vaani in IndicConformer's training data, and none rules it out.**
  - The 600M model card says only that it covers 22 languages, and its metadata names no datasets. AI4Bharat's GitHub and AIKosh name none either.
  - Shaip, one of Vaani's three transcription vendors, also worked on IndicVoices.
  - On Vaani-Benchmark-V1.0, IndicConformer's published Hindi WER is 13.2, against 13.3% here. The two can't be compared directly: the benchmark scores against the closest of three references, which lowers WER, and its clips and normalisation differ. (Running it ourselves on 24 Nov gave 13.2% on the benchmark's measure and 16.2% on ours: see the Vaani-Benchmark section.)
- **Vaani has an official split, in a different repository from the one M0 used.** `ARTPARK-IISc/Vaani-transcription-part` has train, validation and test for Hindi (177, 52 and 52 files, 115 GB). Vaani's paper (arXiv 2603.28714) describes 80/10/10 within each district, with no speaker in two splits. M0 sampled from `ARTPARK-IISc/Vaani`, which has only `train`. M1 draws its frozen test sets from the official test split.
- **How Vaani was transcribed.** The vendors were Shaip, Megdap and Karya, using guidelines adapted from Bhashini, with transcribers from the same district. A language expert reviews each batch against a 10% issue threshold. No accuracy figure is published.

**Train against held-out clips.** Every M0 clip is also in `Vaani-transcription-part`, matched by audio file name with an identical transcript. 967 are in the official train split, 261 in validation and 283 in test (`data/manifests/m0_splits.jsonl`, from `data/splits.py`). That is close to the 64/18/18 of the whole Hindi split, not the paper's 80/10/10. A model trained on the train split should do better on those clips than on held-out ones (validation and test), and models that weren't should do the same on both. The same clips go to every model, so comparing the models' ratios cancels how hard the clips are. Intervals resample speakers.

| Model | WER, train | WER, held out | Train ÷ held out | Lenient, train ÷ held out |
|---|---|---|---|---|
| IndicConformer | 12.8% | 14.2% | 0.90 (0.81–1.01) | 0.89 (0.78–1.04) |
| Omnilingual 3B | 18.2% | 19.2% | 0.95 (0.85–1.05) | 0.95 (0.84–1.07) |
| Whisper-large-v3 | 25.6% | 26.4% | 0.97 (0.89–1.07) | 0.98 (0.89–1.09) |

- **IndicConformer gains a little more on train clips than the others, and the gap is too small to be sure of.** Against Whisper its ratio is 0.93 (0.86–1.01), or 0.91 (0.83–1.00) lenient. Against Omnilingual it's 0.95 (0.88–1.04). If the gap is real, it's worth about a point of WER on train clips.
- **IndicConformer's lead doesn't depend on it.** On held-out clips alone it scores 14.2%, against 19.2% for Omnilingual and 26.4% for Whisper.
- **This check is blind to training on the main Vaani release**, which holds train, validation and test clips alike. Vaani-Benchmark-V1.0 isn't: it was published in June 2026, after IndicConformer's release in March 2025, and isn't in either repository. Its Hindi set has 5,050 segments from 1,062 speakers in 102 districts (10.9 hours). Running all three models on it and comparing each model's benchmark WER with its M0 WER would settle contamination. Its three independent transcriptions per segment would also show how much transcribers disagree in each district, without a listener. (Done on 24 Nov: see the Vaani-Benchmark section.)

**Still open for M0:** the listening audit, which has 300 clips picked and its scoring ready (`audit/audit.py score`) but needs a Hindi-speaking listener. Until then, the benchmark's three transcriptions are interim, listener-free evidence for Rohtak, Dhar and Katni (see the Vaani-Benchmark section). The three models on Vaani-Benchmark-V1.0's Hindi set are done, except Omnilingual's last 1,786 segments.
