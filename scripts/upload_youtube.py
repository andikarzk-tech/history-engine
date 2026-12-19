"""Upload out/final.mp4 as a YouTube Short to the channel the refresh token belongs to (How They Lived)."""
import json, os, sys, urllib.error, urllib.parse, urllib.request

out = sys.argv[1] if len(sys.argv) > 1 else "out"
ep = json.load(open(os.path.join(out, "episode.json")))
cid, csec, rtok = (os.environ[k].strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
print(f"client_id ends with ...{cid[-28:]} | secret length {len(csec)} | refresh token length {len(rtok)}")
try:
    tok = json.load(urllib.request.urlopen(urllib.request.Request(
        "https://oauth2.googleapis.com/token",
        urllib.parse.urlencode({"client_id": cid, "client_secret": csec, "refresh_token": rtok,
                                "grant_type": "refresh_token"}).encode())))["access_token"]
except urllib.error.HTTPError as e:
    raise SystemExit(f"Google token error {e.code}: {e.read().decode()}")
tags = [h.lstrip("#") for h in ep.get("hashtags", [])]
title = (ep["title"].strip() + " #shorts")[:100]
desc = (f"{ep['caption']}\n\nThe fact: {ep['fact_summary']}\nLearn more: {ep.get('source_hint', '')}\n\n"
        + " ".join("#" + t for t in tags + ["shorts", "history"]))[:4900]
meta = {"snippet": {"title": title, "description": desc, "tags": tags + ["history", "how they lived"], "categoryId": "27"},
        "status": {"privacyStatus": os.environ.get("YT_PRIVACY", "public"), "selfDeclaredMadeForKids": False}}
video = open(os.path.join(out, "final.mp4"), "rb").read()
init = urllib.request.Request(
    "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
    json.dumps(meta).encode(), {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                                "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(video))})
loc = urllib.request.urlopen(init).headers["Location"]
put = urllib.request.Request(loc, video, {"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"}, method="PUT")
res = json.load(urllib.request.urlopen(put, timeout=600))
print("uploaded: https://youtube.com/shorts/" + res["id"], "| privacy:", res["status"]["privacyStatus"])
