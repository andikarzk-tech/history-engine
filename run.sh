#!/usr/bin/env bash
# Full pipeline: script -> images -> voice -> render -> Telegram -> YouTube
# Making the video gets a second try with a fresh script. Publishing never repeats, so nothing is posted twice.
set -euo pipefail
OUT=${OUT:-out}
USED=data/topics_used.json

make_video() {
  python scripts/write_script.py "$OUT" &&
  python scripts/make_images.py "$OUT" &&
  python scripts/tts.py "$OUT" &&
  python -m engine.render_episode "$OUT"
}

cp "$USED" /tmp/topics_before.json
if ! make_video; then
  echo "::warning::first try failed, making a new episode in ${RETRY_WAIT:-300}s"
  sleep "${RETRY_WAIT:-300}"
  rm -rf "$OUT"; cp /tmp/topics_before.json "$USED"
  make_video
fi

if [ -n "${TELEGRAM_BOT_TOKEN:-}" ]; then
  python scripts/send_telegram.py "$OUT" || echo "::warning::Telegram failed, going on to YouTube"
fi
if [ -n "${YT_REFRESH_TOKEN:-}" ]; then python scripts/upload_youtube.py "$OUT"; fi
