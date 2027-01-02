"""Offline checks of the daily engine: no keys, no network, nothing is published.  python tests/test_mesin.py"""
import io, json, os, subprocess, sys, tempfile, types, urllib.error, urllib.request
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import render_episode as R


def episode(d, lines, last_pause=0.15):
    """A tiny made-up episode: beeps for the voice, no pictures."""
    sr = 24000; t = 0.08; segs = []; parts = [np.zeros(int(t * sr))]
    acts = ["walk_in", "talk", "point_bg", "surprised", "shrug", "think", "walk"]
    for i, sec in enumerate(lines):
        gap = last_pause if i == len(lines) - 1 else 0.15
        segs.append({"text": "this is only a short test line", "start": t, "end": t + sec})
        parts += [0.2 * np.sin(np.arange(int(sec * sr)) * 0.06), np.zeros(int(gap * sr))]; t += sec + gap
    beats = [{"line": s["text"], "action": acts[i % 7], "title_card": "TEST" if i == 1 else None,
              "card": "x" if i == 2 else None} for i, s in enumerate(segs)]
    sf.write(os.path.join(d, "vo.wav"), np.concatenate(parts), sr)
    json.dump({"beats": beats}, open(os.path.join(d, "episode.json"), "w"))
    json.dump(segs, open(os.path.join(d, "segs.json"), "w"))
    json.dump({"mouthCues": [{"start": 0, "end": t, "value": "C"}]}, open(os.path.join(d, "mouth.json"), "w"))


def test_music_every_length():
    """31 Dec 2026: a chord that started just past the end of the track crashed the run."""
    sr = 24000; rng = np.random.default_rng(1)
    for ms in range(20000, 42000, 11):
        n = int(ms / 1000 * sr)
        if (n / sr) % 0.625 < 0.565: continue        # only the last 60 ms of a beat can go wrong
        assert len(R.music(n, sr, rng)) == n


def test_render():
    for lines, pause in (([1.0, 0.8, 0.9, 0.7], 0.15), ([0.9, 0.8, 0.8], 2.5)):
        with tempfile.TemporaryDirectory() as d:
            episode(d, lines, pause)
            open(os.path.join(d, "bg_1.jpg"), "wb").write(b"cut off")      # broken picture
            open(os.path.join(d, "card_2.jpg"), "wb").write(b"")
            R.render(d)
            out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration", "-of", "csv=p=0",
                                  os.path.join(d, "final.mp4")], capture_output=True, text=True).stdout
            assert "video" in out and "audio" in out, out


def run_writer(answers):
    """Run scripts/write_script.py against a fake Gemini. answers(model, n) -> dict/str body or HTTP error (code, text)."""
    calls = []
    def fake(req, timeout=0):
        url = req if isinstance(req, str) else req.full_url
        if "models?key" in url:
            names = ["gemini-9.2-flash", "gemini-9.1-flash"]
            return io.BytesIO(json.dumps({"models": [{"name": "models/" + n, "supportedGenerationMethods": ["generateContent"]} for n in names]}).encode())
        if "stats.json" in url: raise OSError("offline")
        model = url.split("/models/")[1].split(":")[0]; calls.append(model)
        a = answers(model, len(calls))
        if isinstance(a, tuple): raise urllib.error.HTTPError(url, a[0], "x", {}, io.BytesIO(a[1].encode()))
        return io.BytesIO(json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(a)}]}}]}).encode())
    import time
    real, nap, cwd = urllib.request.urlopen, time.sleep, os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d); os.makedirs("data"); os.environ["GEMINI_API_KEY"] = "test"
        urllib.request.urlopen = fake; time.sleep = lambda s: None
        argv, sys.argv = sys.argv, ["write_script.py", "out"]
        try:
            exec(compile(open(os.path.join(ROOT, "scripts/write_script.py")).read(), "write_script.py", "exec"), {"__name__": "w"})
            return calls, json.load(open("out/episode.json"))
        finally:
            urllib.request.urlopen = real; time.sleep = nap; sys.argv = argv; os.chdir(cwd)


GOOD = {"topic": "T", "fact_summary": "F", "title": "Ti", "caption": "C?", "hashtags": ["a"],
        "beats": [{"line": f"line {i}", "action": "dance", "scene": "s", "card": "null", "title_card": None, "pause": None} for i in range(5)]}
TRUE = {"accurate": True}


def test_writer():
    calls, ep = run_writer(lambda m, n: GOOD if n == 1 else TRUE)
    assert ep["beats"][0]["action"] == "talk" and ep["beats"][0]["card"] is None and ep["beats"][0]["pause"] == 0.15
    day = (429, '{"quotaId":"GenerateRequestsPerDayPerProjectPerModel-FreeTier"}')
    calls, ep = run_writer(lambda m, n: day if m.endswith("9.2-flash") else (GOOD if n == 2 else TRUE))
    assert calls == ["gemini-9.2-flash", "gemini-9.1-flash", "gemini-9.1-flash"], calls      # spent model asked only once
    calls, ep = run_writer(lambda m, n: (503, "busy") if n <= 4 else (GOOD if n == 5 else TRUE))
    assert len(calls) == 6                                                                 # second round after everything was busy
    calls, ep = run_writer(lambda m, n: [{"topic": "broken"}, GOOD, {"accurate": False, "fixed_lines": []}, GOOD, TRUE][n - 1])
    assert len(calls) == 5                                                                 # unusable, then untrue, then good


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_") and isinstance(f, types.FunctionType): f(); print("ok", name)
