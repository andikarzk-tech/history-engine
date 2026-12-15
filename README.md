# History Engine — video harian otomatis (Rp0)

Alur: Gemini (naskah + cek fakta) → Cloudflare Workers AI (latar + gambar kartu) → Kokoro (suara)
→ Rhubarb (lip sync) → animator karakter 2D → Telegram (video + caption siap tempel).

## Setup (sekali saja)
1. Buat repo baru di GitHub (Public = menit Actions gratis), upload semua isi folder ini.
2. Settings → Secrets and variables → Actions → New repository secret:
   - GEMINI_API_KEY      (sama dengan Parallel Earth)
   - CF_ACCOUNT_ID, CF_API_TOKEN (sama dengan Parallel Earth)
   - TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
3. Tab Actions → daily-episode → Run workflow (tes pertama, ±3–5 menit).
4. Setelah itu jalan sendiri tiap hari 06:17 WIB.

Opsional: Variables → GEMINI_MODEL kalau nama model Gemini berubah (default gemini-2.5-flash).

## Catatan
- Upload ke TikTok tetap manual (API posting TikTok butuh audit aplikasi). Video + caption + hashtag
  dikirim ke Telegram, tinggal simpan & posting.
- Tanpa kredensial Cloudflare, latar otomatis pakai jalan Victoria bawaan.
- Topik yang sudah dipakai disimpan di data/topics_used.json (tidak akan diulang).
- Setiap video menyertakan ringkasan fakta + sumber di pesan Telegram untuk dicek sebelum posting.
