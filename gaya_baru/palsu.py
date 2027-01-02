"""A stand-in voice (silence, words at a steady pace) so that choices can be tried without Kokoro. python3 palsu.py folder"""
import json, sys, wave, numpy as np, pilih
d = sys.argv[1]; ep = json.load(open(d + '/naskah_mentah.json')); print('\n'.join('- ' + q for q in pilih.check(ep['beats'])) or 'nothing wrong'); pilih.mend(ep['beats']); json.dump(ep, open(d + '/naskah.json', 'w'), indent=1); t = .1; S = []; cue = []
for b in ep['beats']:
    s = t; W = []
    for w in b['line'].split(): l = .12 + .045 * len(w) + (.18 if w[-1] in ',.?!' else 0); W.append([w, t, t + l]); cue += [dict(start=t, end=t + l * .6, value='D'), dict(start=t + l * .6, end=t + l, value='A')]; t += l
    S.append(dict(text=b['line'], start=s, end=t, words=W)); t += .25
json.dump(S, open(d + '/segs.json', 'w')); json.dump(dict(mouthCues=cue), open(d + '/mouth.json', 'w')); sr = 24000; w = wave.open(d + '/vo.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); x = np.zeros(int((t + .4) * sr)); 
for s in S:
    for q in s['words']: i, j = int(q[1] * sr), int((q[2] - (.12 if q[0][-1] in ',.?!' else .0)) * sr); x[i:j] = .1 * np.sin(np.arange(j - i) * .05)
w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
