"""Cloudflare Workers AI (free daily allowance) -> bg_i.jpg / card_i.jpg. Same scene text => image reused."""
import base64, json, os, sys, time, urllib.request

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ACC = os.environ.get("CF_ACCOUNT_ID"); TOK = os.environ.get("CF_API_TOKEN")
MODEL = os.environ.get("CF_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell")
ep = json.load(open(os.path.join(out, "episode.json")))

def gen(prompt, path):
    url = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/{MODEL}"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, json.dumps({"prompt": prompt, "steps": 6}).encode(),
                                         {"Authorization": f"Bearer {TOK}", "Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=120))
            open(path, "wb").write(base64.b64decode(r["result"]["image"])); return True
        except Exception as e:
            print("cf retry", attempt, e); time.sleep(5)
    return False

if not (ACC and TOK):
    print("no Cloudflare credentials: fallback street background"); sys.exit(0)
cache = {}
for i, b in enumerate(ep["beats"]):
    p = b["scene_prompt"]; dst = os.path.join(out, f"bg_{i}.jpg")
    if p in cache: open(dst, "wb").write(open(cache[p], "rb").read())
    elif gen(p, dst): cache[p] = dst
    if b.get("card_prompt"): gen(b["card_prompt"], os.path.join(out, f"card_{i}.jpg"))
print("images done")
