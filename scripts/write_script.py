"""Gemini (free tier) writes + fact-checks today's episode -> out/episode.json"""
import json, os, sys, time, urllib.request, urllib.error

out = sys.argv[1] if len(sys.argv) > 1 else "out"
KEY = os.environ["GEMINI_API_KEY"]

def pick_models():
    """GEMINI_MODEL first if set, then every stable Flash model this key can use, newest first.
    On 429 (daily quota of one model used up) the next model is tried."""
    want = os.environ.get("GEMINI_MODEL", "").strip()
    r = json.load(urllib.request.urlopen(f"https://generativelanguage.googleapis.com/v1beta/models?key={KEY}&pageSize=1000", timeout=60))
    names = [m["name"].split("/", 1)[1] for m in r.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
    bad = ("preview", "exp", "image", "tts", "live", "audio", "embedding", "thinking", "learnlm", "gemma")
    def ver(n):
        import re
        m = re.search(r"gemini-(\d+(?:\.\d+)?)", n); return float(m.group(1)) if m else 0
    flash = [n for n in names if "flash" in n and not any(b in n for b in bad)]
    flash.sort(key=lambda n: (ver(n), "lite" not in n, n.endswith("latest")), reverse=True)
    pool = flash or [n for n in names if n.startswith("gemini")]
    if want and want in names: pool = [want] + [n for n in pool if n != want]
    if not pool: raise SystemExit("no usable Gemini model for this key")
    return pool[:6]

MODELS = pick_models(); print("Gemini models:", ", ".join(MODELS))
used_path = "data/topics_used.json"
used = json.load(open(used_path)) if os.path.exists(used_path) else []

SPENT = set()                                     # models whose daily quota is gone (kept between calls)

def gemini(prompt):
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.9}}
    for rnd in range(2):
        for model in MODELS:
            if model in SPENT: continue
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={KEY}"
            for attempt in range(2):
                try:
                    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
                    r = json.load(urllib.request.urlopen(req, timeout=90))
                    res = json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
                    print("Gemini model used:", model)
                    return res
                except urllib.error.HTTPError as e:
                    msg = e.read().decode("utf-8", "replace")
                    daily = e.code == 429 and "PerDay" in msg
                    print("gemini", model, "try", attempt, e, "(daily quota used up)" if daily else "")
                    if daily: SPENT.add(model); break      # waiting does not help: next model now
                    if attempt == 0: time.sleep(20)
                except Exception as e:
                    print("gemini", model, "try", attempt, e)
                    if attempt == 0: time.sleep(10)
        if rnd == 0:
            print("every model failed, trying all of them again in 3 minutes"); SPENT.clear(); time.sleep(180)
    raise SystemExit("Gemini failed")

ACTIONS = ("walk_in", "talk", "point_self", "point_bg", "surprised", "shrug", "think", "walk")

def tidy(ep):
    """Check the script has everything the later steps read, and repair small slips. Raises ValueError."""
    if not isinstance(ep, dict): raise ValueError("not an object")
    for k in ("topic", "fact_summary", "title", "caption"):
        if not isinstance(ep.get(k), str) or not ep[k].strip(): raise ValueError(f"missing {k}")
    beats = [b for b in ep.get("beats") or [] if isinstance(b, dict) and str(b.get("line") or "").strip()]
    if not 4 <= len(beats) <= 9: raise ValueError(f"{len(beats)} beats")
    for b in beats:
        if b.get("action") not in ACTIONS: b["action"] = "talk"
        try: b["pause"] = min(0.6, max(0.0, float(b.get("pause", 0.15))))
        except (TypeError, ValueError): b["pause"] = 0.15
        for k in ("card", "title_card"):
            if not isinstance(b.get(k), str) or b[k].strip().lower() in ("", "null", "none"): b[k] = None
        if not isinstance(b.get("scene"), str) or not b["scene"].strip(): b["scene"] = "a quiet old street"
    tags = ep.get("hashtags")
    ep["hashtags"] = [str(h) for h in tags] if isinstance(tags, list) else ["history", "historyfacts"]
    ep["beats"] = beats
    return ep

def own_results():
    """Our own biggest hits and flops (public numbers, refreshed daily by the viral lab). Never stops the run."""
    import datetime
    try:
        d = json.loads(urllib.request.urlopen(
            "https://raw.githubusercontent.com/andikarzk-tech/parallel-earth-studio/main/lab/stats.json", timeout=20).read())["htl"]
        now = datetime.datetime.utcnow()
        v = [x for x in d["videos"] if x.get("privacy") == "public" and (now - datetime.datetime.fromisoformat(x["date"])).days >= 2]
        if len(v) < 5: return ""
        v.sort(key=lambda x: -x["views"])
        name = lambda x: x["title"].replace(" #shorts", "")
        hits = "; ".join(f'"{name(x)}" ({x["views"]} views)' for x in v[:4])
        flops = "; ".join(f'"{name(x)}" ({x["views"]})' for x in v[-3:])
    except Exception as e:
        print("own results unavailable:", e); return ""
    return (f"\nOUR OWN RESULTS (real viewers): hits: {hits}. Flops: {flops}. Pick a topic from the same family as the hits "
            "(surprising everyday object/job/habit people can picture instantly), never a repeat; avoid what the flops share.\n")

STYLE = ("flat 2D cartoon illustration, clean bold outlines, warm muted storybook colors, "
         "eye-level view, empty floor in the lower third, no people, no text, no letters")
PROMPT = f"""You write 25-35 second TikTok scripts for a faceless channel about how ordinary people lived in the past.
A cartoon host (a friendly man in a flat cap and brown coat) is on screen and speaks every line to the viewer.

Pick ONE surprising, well-documented fact about everyday life in history (jobs, homes, hygiene, food, school,
transport, sleep, inventions before modern ones). It must be TRUE and verifiable in mainstream history sources;
no myths, no exaggeration, no gore, no politics. Avoid these topics already used: {json.dumps(used[-60:])}
{own_results()}

Return JSON:
{{
 "topic": "short topic name",
 "fact_summary": "one sentence stating the exact claim",
 "source_hint": "where a reader can verify it (e.g. museum or encyclopedia article name)",
 "title": "on-screen hook title, max 6 words",
 "caption": "TikTok caption, max 120 chars, ends with a question to drive comments",
 "hashtags": ["5 to 7 hashtags without #"],
 "beats": [
   {{"line": "spoken sentence, max 16 words",
     "action": "one of: walk_in, talk, point_self, point_bg, surprised, shrug, think, walk",
     "scene": "background image prompt for this beat: a place from that era (setting only)",
     "card": "image prompt of the object/thing being explained, or null",
     "title_card": "max 3 words or null",
     "pause": 0.15}}
 ]
}}
Rules: 5-7 beats, 55-85 words total. Beat 1 = the hook: state the strangest part of the fact immediately
(first 3 seconds), action walk_in. Use point_bg when the line refers to something in the scene, surprised for a
twist, shrug/think for the ending. Last beat compares with today and makes people want to comment.
Use at most 3 different scenes (reuse the exact same scene text for beats in the same place). Use 2-3 cards.
English, simple words, conversational, punchy."""

def write():
    ep = tidy(gemini(PROMPT))
    check = gemini(f"""You are a strict history fact-checker. Claim: "{ep['fact_summary']}".
Script lines: {json.dumps([b['line'] for b in ep['beats']])}
Return JSON {{"accurate": true/false, "problems": "what is wrong or exaggerated, or empty",
"fixed_lines": [same number of lines, minimally corrected so every statement is accurate]}}""")
    if not isinstance(check, dict): raise ValueError("fact-check answer is not an object")
    if not check.get("accurate", False):
        fixed = check.get("fixed_lines") or []
        if len(fixed) != len(ep["beats"]) or not all(isinstance(l, str) and l.strip() for l in fixed):
            raise ValueError(f"fact-check failed: {check.get('problems', '')}")
        for b, l in zip(ep["beats"], fixed): b["line"] = l
        ep["fact_check_note"] = check.get("problems", "")
    return ep

for n in range(3):                                # an unusable or untrue script is thrown away and written again
    try: ep = write(); break
    except ValueError as e: print("script", n, "rejected:", e)
else: raise SystemExit("no usable script after 3 tries")
for b in ep["beats"]:
    b["scene_prompt"] = f"{b['scene']}, {STYLE}"
    if b.get("card"): b["card_prompt"] = f"{b['card']}, single object centered, plain warm background, {STYLE}"
os.makedirs(out, exist_ok=True)
json.dump(ep, open(os.path.join(out, "episode.json"), "w"), indent=1)
used.append(ep["topic"]); json.dump(used, open(used_path, "w"), indent=1)
print("topic:", ep["topic"])
