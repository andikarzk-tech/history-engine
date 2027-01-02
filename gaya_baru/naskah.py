"""Gemini (free) writes an episode out of the pictures the engine can really draw, checks the history, and mends its own choices -> folder/naskah.json
GEMINI_API_KEY=... python3 naskah.py folder [topics_used.json]"""
import json, os, re, sys, time, urllib.request, urllib.error
import pilih; from katalog import *
out = sys.argv[1]; used_path = sys.argv[2] if len(sys.argv) > 2 else None; used = json.load(open(used_path)) if used_path and os.path.exists(used_path) else []
KEY = os.environ['GEMINI_API_KEY']; API = 'https://generativelanguage.googleapis.com/v1beta/models'; HEAD = {'Content-Type': 'application/json', 'x-goog-api-key': KEY}; CALLS = []
def models():
    want = os.environ.get('GEMINI_MODEL', '').strip(); r = json.load(urllib.request.urlopen(urllib.request.Request(API + '?pageSize=1000', headers=HEAD), timeout=60)); names = [m['name'].split('/', 1)[1] for m in r.get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]; bad = ('preview', 'exp', 'image', 'tts', 'live', 'audio', 'embedding', 'thinking', 'learnlm', 'gemma')
    ver = lambda n: float((re.search(r'gemini-(\d+(?:\.\d+)?)', n) or [0, 0])[1]); fl = sorted((n for n in names if 'flash' in n and not any(b in n for b in bad)), key=lambda n: (ver(n), 'lite' not in n, n.endswith('latest')), reverse=True); pool = fl or [n for n in names if n.startswith('gemini')]
    return ([want] + [n for n in pool if n != want] if want in names else pool)[:6]
MODELS = models()
def ask(prompt, heat=.9):
    body = json.dumps(dict(contents=[dict(parts=[dict(text=prompt)])], generationConfig=dict(responseMimeType='application/json', temperature=heat))).encode()
    for m in MODELS:
        for n in range(3):
            try: r = json.load(urllib.request.urlopen(urllib.request.Request(f'{API}/{m}:generateContent', body, HEAD), timeout=120)); d = json.loads(r['candidates'][0]['content']['parts'][0]['text']); CALLS.append(m); return d[0] if isinstance(d, list) else d
            except urllib.error.HTTPError as e:
                print('gemini', m, 'try', n, 'HTTP', e.code)
                if e.code in (404, 400) or e.code == 429 and n >= 1: break
                time.sleep(12 * (n + 1))
            except Exception as e: print('gemini', m, 'try', n, type(e).__name__); time.sleep(6 * (n + 1))
    raise SystemExit('Gemini failed')
LIST = '\n\n'.join(f'PLACE "{s}": {PLACES[s]}\n' + '\n'.join(f'- {k}: {d["sees"]}.' + (f' ("on" = {d["hit"]})' if d['hit'] else '') + (f' Say one of: {", ".join(d["names"])}.' if d['names'] else '') for k, d in AKSI.items() if d['set'] == s) for s in PLACES)
RULES = f"""RULES FOR THE PICTURES
- Every line has 1 or 2 pictures. The first starts with the line; a second one needs "from", the word of the line at which it takes over.
- What the words name is what must be seen moving, at that very moment. "on" is the one word of that part of the line on which the event of the picture lands.
- A part of a line that a picture covers must contain a word that names what the picture shows. Never say a thing that none of the pictures can show, unless the host says it himself.
- Each picture covers at least 3 words and at most about 12 words.
- Use the host speaking ({', '.join(SPEAKS)}) for at most 2 or 3 lines: a comment, a number, the last question. He needs "gesture", one of: {'; '.join(f'{k} ({v})' for k, v in GEST.items())}.
- Never the same picture twice in a row, no picture more than twice, at most 2 places in the episode.
- Line 1 opens on the strange thing itself, never on the host speaking. The last line is the host speaking."""
SHAPE = '{"line": "spoken sentence, 7 to 16 words", "pictures": [{"show": "id from the list", "on": "word"}, {"show": "id", "from": "word", "on": "word", "gesture": "only for the host"}], "pause": 0.2}'
WRITE = f"""You write 25 to 35 second TikTok scripts about how ordinary people lived in the past, in simple, lively, spoken English for viewers all over the world.
The film is animated by an engine that can draw ONLY the pictures below. So choose a true, surprising, well-documented fact that these pictures can really show from start to end, and write the words around them.

{LIST}

{RULES}

THE FACT
- It must be true and easy to check in museums or standard history books. No myths, no exaggeration, no gore, no politics. Say "many" or "some" where not everyone did it. Numbers only if they are well documented.
- Topics already used, choose something clearly different: {json.dumps(used[-60:])}

Return JSON: {{"topic": "short name", "claim": "one sentence with the exact claim", "sources": ["2 or 3 museums, books or encyclopedia articles where it can be checked"], "caption": "TikTok caption, at most 120 characters, ends with a question", "hashtags": ["5 to 7 without #"], "beats": [{SHAPE}]}}
6 to 8 beats, 60 to 85 words in all. Beat 1 states the strangest part at once. The last beat asks the viewer something that compares with today."""
ep = ask(WRITE); print('topic:', ep['topic']); print('claim:', ep['claim'])
def show(): [print(f'  {i + 1}. {b["line"]}  ->', '; '.join(f'{p.get("show")} (from {p.get("from")}, on {p.get("on")})' for p in b.get('pictures', []))) for i, b in enumerate(ep['beats'])]
show(); os.makedirs(out, exist_ok=True); json.dump(ep, open(out + '/naskah_mentah.json', 'w'), indent=1)
fact = ask(f"""You are a strict history fact-checker. Claim: {json.dumps(ep['claim'])}
Lines: {json.dumps([b['line'] for b in ep['beats']])}
Check each line by itself: is it true as it is said, for the time and place it is about? Flag exaggeration, wrong dates, wrong numbers and myths.
Return JSON {{"lines": [{{"true": true/false, "problem": "empty or what is wrong", "better": "the line, corrected as little as possible, same length, same key words"}}], "topic_is_sound": true/false}} with one entry for every line.""", .2)
if not fact.get('topic_is_sound', True): raise SystemExit('the topic did not survive the fact-check')
if len(fact.get('lines', [])) == len(ep['beats']):
    for b, f in zip(ep['beats'], fact['lines']):
        if not f.get('true', True) and f.get('better'): print('  corrected:', b['line'], '->', f['better'], '|', f.get('problem')); b['line'] = f['better']
for turn in range(2):
    bad = pilih.check(ep['beats'])
    if not bad: print('choices: nothing wrong'); break
    print(f'choices, round {turn + 1}:\n  - ' + '\n  - '.join(bad))
    new = ask(f"""This is a script with the picture for every line. The engine can draw ONLY these pictures:

{LIST}

{RULES}

SCRIPT: {json.dumps(ep['beats'])}

PROBLEMS FOUND:
- """ + '\n- '.join(bad) + f"""
Put right exactly these problems. Prefer another picture; change a line only where no picture fits it, and never change the facts.
Return JSON {{"beats": [{SHAPE}]}} with the same number of beats.""", .4)
    if isinstance(new.get('beats'), list) and len(new['beats']) == len(ep['beats']) and all(b.get('line') for b in new['beats']):
        if len(pilih.check(new['beats'])) < len(bad): ep['beats'] = new['beats']
left = pilih.check(ep['beats']); print('left for the engine to mend:', len(left)); print('\n'.join('  - ' + q for q in left)) if left else None
pilih.mend(ep['beats'])
for b in ep['beats']: b['pause'] = min(.5, max(.1, float(b.get('pause') or .2)))
ep['beats'][-1]['pause'] = .55; ep['gemini'] = CALLS; json.dump(ep, open(out + '/naskah.json', 'w'), indent=1); print('calls:', len(CALLS), CALLS)
if used_path: used.append(ep['topic']); json.dump(used, open(used_path, 'w'), indent=1)
