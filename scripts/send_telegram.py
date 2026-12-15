"""Send the finished video + ready-to-paste caption to Telegram."""
import json, os, sys, subprocess
out = sys.argv[1] if len(sys.argv) > 1 else "out"
ep = json.load(open(os.path.join(out, "episode.json")))
cap = f"{ep['caption']}\n\n" + " ".join("#" + h.lstrip('#') for h in ep["hashtags"])
note = f"\n\n[check] {ep['fact_summary']}\nSource: {ep.get('source_hint','-')}"
if ep.get("fact_check_note"): note += f"\nAuto-corrected: {ep['fact_check_note']}"
tok, chat = os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
subprocess.run(["curl", "-s", "-F", f"chat_id={chat}", "-F", f"video=@{os.path.join(out, 'final.mp4')}",
                "--form-string", f"caption={(cap + note)[:1000]}", "-F", "supports_streaming=true",
                f"https://api.telegram.org/bot{tok}/sendVideo"], check=True)
