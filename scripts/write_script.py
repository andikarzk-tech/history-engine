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

def gemini(prompt, schema_hint=True):
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.9}}
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={KEY}"
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
                r = json.load(urllib.request.urlopen(req, timeout=120))
                out = json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
                print("Gemini model used:", model)
                return out
            except urllib.error.HTTPError as e:
                print("gemini", model, "retry", attempt, e)
                if e.code == 429 and attempt >= 1:
                    break                     # quota of this model is used up: next model
                time.sleep(15 * (attempt + 1))
            except Exception as e:
                print("gemini", model, "retry", attempt, e); time.sleep(10 * (attempt + 1))
    raise SystemExit("Gemini failed")

def own_results():
    """Our own biggest hits and flops (public numbers, refreshed daily by the viral lab)."""
    import urllib.request, datetime
    try:
        d = json.loads(urllib.request.urlopen(
            "https://raw.githubusercontent.com/andikarzk-tech/parallel-earth-studio/main/lab/stats.json", timeout=20).read())["htl"]
    except Exception as e:
        print("own results unavailable:", e); return ""
    now = datetime.datetime.utcnow()
    v = [x for x in d["videos"] if x.get("privacy") == "public" and (now - datetime.datetime.fromisoformat(x["date"])).days >= 2]
    if len(v) < 5:
        return ""
    v.sort(key=lambda x: -x["views"])
    hits = "; ".join(f'"{x["title"].replace(" #shorts", "")}" ({x["views"]} views)' for x in v[:4])
    flops = "; ".join(f'"{x["title"].replace(" #shorts", "")}" ({x["views"]})' for x in v[-3:])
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

ep = gemini(PROMPT)
check = gemini(f"""You are a strict history fact-checker. Claim: "{ep['fact_summary']}".
Script lines: {json.dumps([b['line'] for b in ep['beats']])}
Return JSON {{"accurate": true/false, "problems": "what is wrong or exaggerated, or empty",
"fixed_lines": [same number of lines, minimally corrected so every statement is accurate]}}""")
if not check.get("accurate", False):
    fixed = check.get("fixed_lines") or []
    if len(fixed) != len(ep["beats"]): raise SystemExit("fact-check failed: " + check.get("problems", ""))
    for b, l in zip(ep["beats"], fixed): b["line"] = l
    ep["fact_check_note"] = check.get("problems", "")
for b in ep["beats"]:
    b["scene_prompt"] = f"{b['scene']}, {STYLE}"
    if b.get("card"): b["card_prompt"] = f"{b['card']}, single object centered, plain warm background, {STYLE}"
os.makedirs(out, exist_ok=True)
json.dump(ep, open(os.path.join(out, "episode.json"), "w"), indent=1)
used.append(ep["topic"]); json.dump(used, open(used_path, "w"), indent=1)
print("topic:", ep["topic"])
