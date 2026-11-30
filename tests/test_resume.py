import json
import subprocess
import sys
from pathlib import Path

import pytest

RUNNERS = Path(__file__).parents[1] / "runners"
sys.path.insert(0, str(RUNNERS))
from compare import compare  # noqa: E402
from resume import finished  # noqa: E402


def test_finished_refuses_another_models_file(tmp_path):
    out = tmp_path / "omnilingual.jsonl"
    out.write_text(json.dumps({"id": "a", "model": "omni", "hyp": "x"}) + "\n" + '{"id": "b", "mo', encoding="utf-8")
    assert finished(out, "omni") == {"a"}  # and the half-written line is gone
    with pytest.raises(SystemExit, match="omni transcripts, not omni-float16"):
        finished(out, "omni-float16")


def test_compare(tmp_path):
    write = lambda name, rows: (tmp_path / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    write("clips.jsonl", [{"id": "1", "text": "एक दो तीन चार"}, {"id": "2", "text": "पाँच छह"}, {"id": "3", "text": "सात"}])
    write("a.jsonl", [{"id": "1", "hyp": "एक दो तीन चार"}, {"id": "2", "hyp": "पाँच छह"}])
    write("b.jsonl", [{"id": "1", "hyp": "एक दो तीन"}, {"id": "2", "hyp": "पाँच छह"}, {"id": "3", "hyp": "सात"}])
    # clip 3 is only in b, so it doesn't count; b drops one of six words
    assert compare(*(tmp_path / n for n in ("clips.jsonl", "a.jsonl", "b.jsonl"))) == (0.0, 1 / 6, 1, 2)


def todo(tmp_path, *flags):
    out = subprocess.run([sys.executable, str(RUNNERS / "resume.py"), str(tmp_path / "clips.jsonl"), str(tmp_path), *flags],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return [json.loads(line)["id"] for line in out.splitlines()]


def test_only_clips_some_model_still_needs(tmp_path):
    clips = [("h1", "Hindi"), ("h2", "Hindi"), ("k1", "Kashmiri"), ("c1", "Chakma")]
    (tmp_path / "clips.jsonl").write_text("".join(json.dumps({"id": i, "language": lang}) + "\n" for i, lang in clips), encoding="utf-8")
    line = lambda i: json.dumps({"id": i, "model": "m", "hyp": None}) + "\n"
    for name in ("whisper", "omnilingual"):
        (tmp_path / f"{name}.jsonl").write_text(line("h1") + line("k1"), encoding="utf-8")
    (tmp_path / "indicconformer.jsonl").write_text(line("h1"), encoding="utf-8")

    # h2: nobody has it. k1: only IndicConformer supports Kashmiri, and it hasn't done it.
    assert todo(tmp_path) == ["h2", "k1"]
    # c1: no model supports Chakma, but every model still owes it a null line, so it runs without audio.
    assert todo(tmp_path, "--no-audio") == ["c1"]
