"""naskah.json -> vo.wav, segs.json (with a time for every word, from its phonemes) and mouth.json. Kokoro + Rhubarb, free, on the CPU."""
import json, os, subprocess, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
src, out = sys.argv[1], sys.argv[2]; MODELS = os.environ.get("MODELS_DIR", "models"); os.makedirs(out, exist_ok=True)
ep = json.load(open(src)); k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin"); voice = "am_michael"
parts, t, segs, sr = [np.zeros(int(.10 * 24000))], .10, [], 24000
for b in ep["beats"]:
    a, sr = k.create(b["line"], voice=voice, speed=1.05, lang="en-us"); i = np.where(np.abs(a) > .01)[0]; a = a[max(i[0] - 200, 0):i[-1] + 400]
    try: L = [len(k.tokenizer.phonemize(w, "en-us").strip()) + .6 + 2.2 * (w[-1] in ",.?") for w in b["line"].split()]
    except Exception as e: print("phonemes:", e); L = [len(w) + 1 for w in b["line"].split()]
    L[-1] = max(1, L[-1] - 2.2); d = len(a) / sr; c = np.append(0, np.cumsum(L)) / sum(L) * d
    segs.append(dict(text=b["line"], start=t, end=t + d, words=[[w, round(t + c[j], 3), round(t + c[j + 1], 3)] for j, w in enumerate(b["line"].split())])); parts += [a, np.zeros(int(b["pause"] * sr))]; t += d + b["pause"]
sf.write(f"{out}/vo.wav", np.concatenate(parts), sr); json.dump(segs, open(f"{out}/segs.json", "w"), indent=1); open(f"{out}/dialog.txt", "w").write(" ".join(b["line"] for b in ep["beats"]))
subprocess.run([f"{MODELS}/rhubarb/rhubarb", "-q", "-f", "json", "-d", f"{out}/dialog.txt", "-o", f"{out}/mouth.json", f"{out}/vo.wav"], check=True); print(f"voice {t:.2f} s")
