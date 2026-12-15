"""episode.json -> vo.wav + segs.json + mouth.json (Kokoro + Rhubarb, free, CPU)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

out = sys.argv[1] if len(sys.argv) > 1 else "out"
MODELS = os.environ.get("MODELS_DIR", "models")
ep = json.load(open(os.path.join(out, "episode.json")))
k = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
voice = os.environ.get("VOICE", "am_michael")
sr = 24000; parts = [np.zeros(int(0.08 * sr))]; t = 0.08; segs = []
for b in ep["beats"]:
    a, sr = k.create(b["line"], voice=voice, speed=1.08, lang="en-us")
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(idx[0] - 200, 0):idx[-1] + 400]
    gap = float(b.get("pause", 0.15))
    segs.append({"text": b["line"], "start": t, "end": t + len(a) / sr})
    parts += [a, np.zeros(int(gap * sr))]; t += len(a) / sr + gap
sf.write(os.path.join(out, "vo.wav"), np.concatenate(parts), sr)
json.dump(segs, open(os.path.join(out, "segs.json"), "w"), indent=1)
open(os.path.join(out, "dialog.txt"), "w").write(" ".join(b["line"] for b in ep["beats"]))
subprocess.run([os.path.join(MODELS, "rhubarb", "rhubarb"), "-q", "-f", "json", "-d", os.path.join(out, "dialog.txt"),
                "-o", os.path.join(out, "mouth.json"), os.path.join(out, "vo.wav")], check=True)
print(f"voice-over {t:.1f}s")
