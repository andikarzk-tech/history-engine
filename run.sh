#!/usr/bin/env bash
# Full pipeline: script -> images -> voice -> render -> Telegram
set -euo pipefail
OUT=${OUT:-out}
python scripts/write_script.py "$OUT"
python scripts/make_images.py "$OUT"
python scripts/tts.py "$OUT"
python -m engine.render_episode "$OUT"
if [ -n "${TELEGRAM_BOT_TOKEN:-}" ]; then python scripts/send_telegram.py "$OUT"; fi
if [ -n "${YT_REFRESH_TOKEN:-}" ]; then python scripts/upload_youtube.py "$OUT"; fi
