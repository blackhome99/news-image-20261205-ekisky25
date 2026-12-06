# V1-REPORT — news-image-20261205 v1
# "THE WORLD IN ONE DAY — Saturday, 5 December 2026"
# Dibangun 5 Des 2026 ~18:27–18:50 WIB. BUILD ONLY — belum submit.

## Ringkasan
- 44 cerita · 12 region · 13 scene · 31 brief · peta dunia 9 pin + inset Eropa.
- entry.png 1024×1024, ~379 KB (< 1 MiB), deterministik (dua run = md5 sama).
- main.ts PRODUCER: baca entry.png via import.meta.url, validasi PNG + 1024×1024
  + ≤1 MiB, mkdir + copy ke MAKEFUN_OUTPUT_DIR, verifikasi byte-identical.
  Ditulis dalam 2 pesan write/edit (write + edit tambah cek IHDR).
  TIDAK PERNAH rmSync /output. Dites lokal: node main.ts → copy identik (md5 sama).
- Kuota live: can_submit TRUE, day 0/6, hard 40/40, FREE.
- Deadline: 7 Des 07:00 WIB. Result due 21 Des 2026.

## Lead kanonis (3)
1. HORMUZ — F-16 AS jatuh di Selat Hormuz, pilot diselamatkan drone boat;
   Pentagon duga rudal Iran; perang 9+ bulan.
2. KYIV & KANIV — Serangan Rusia semalam: 25 rudal jelajah (semua jatuh),
   123 drone; 4 tewas, 17 luka; UE cairkan €1,79 miliar untuk SAMP/T.
3. FUJIAN — Kebakaran truk di terowongan, 26 tewas (terbanyak hari itu).

## KPI kanonis
S&P 500 −1,47% · NASDAQ −2,37% · NIKKEI −2,70% · BRENT $91,63 ·
GOLD $3.783 · BITCOIN <$50.000 · US JOBS −6.000.

## Studi leaderboard (file LEADERBOARD-STUDY.md)
- Edisi 20261205: blind, belum ada ronde di-judge, board hidden.
- Edisi 20261204 live top 10: #1 erlansyahm99-collab 99,14% … #10 ade-alam
  99,03% — spread hanya ~0,11%; ukuran file tidak menentukan rank
  (115–590 KB). ade-alam juga final #1 edisi 20261203 ($20).
- Pelajaran: keluasan konten + akurasi tanggal + kejelasan visual; final
  judging bisa reshuffle besar (v9 kita: dev 97,43% → final #3.676).

## DATE CHECK
Semua 44 cerita dilaporkan Sabtu 5 Des 2026 atau terjadi semalam 4→5 Des
dan menjadi berita hari itu. Tidak ada cerita tanggal lain. Lihat DOSSIER.md.

## Verifikasi visual (dilakukan sendiri, zoom-in)
- Full page dibaca + 3 crop zoom (pin, footer, Fujian) + inset Eropa.
- DITEMUKAN & DIPERBAIKI:
  1. Briefs baris terakhir menabrak footer (teks Sources ketiban) →
     leading 15→13, mulai y 862→858. Terverifikasi bersih.
  2. Pin 1 HORMUZ & pin 4 REKO DIQ bersentuhan, label "HORMUZ" ketutup
     pin 4 ("RMUZ") → pin display di-nudge ~1,5° (Hormuz 55.0,25.0;
     Reko Diq 63.5,30.0; asli Reko Diq ~62.2,29.1), label Hormuz ke atas,
     Reko Diq ke bawah. Terverifikasi terpisah & terbaca.
  3. Scene Fujian terlalu gelap, api kecil → glow api diperbesar 3 lapis,
     tambah garis panel dinding. Terverifikasi: bola api terang + headlight.
- DICEK BERSIH: masthead (judul + tanggal + 44 STORIES), strip KPI (tidak
  kepotong), 3 lead (headline 2 baris, deck 3 baris, tidak ketiban),
  10 feature (headline 1–2 baris), peta (semua 9 pin di darat/pantai yang
  benar: Kyiv, Gaza, Fujian, Papua, Gambia, Sydney, Caracas), inset Eropa
  (Kyiv + Roma di tempat benar), 31 brief (1 baris tiap brief, 3 kolom).
- Scene realistis (gradien + glow + grain), tanpa blok warna flat/kuning.

## File (di ~/workspace/makefun/news-image-20261205/v1/)
- entry.png (1024×1024, ~379 KB) · main.ts · render.py · README.md
  (template resmi, 3 badge) · LICENSE (MIT) · DOSSIER.md · V1-REPORT.md
  (file ini) · LEADERBOARD-STUDY.md · RESEARCH-NOTES.md · PROGRESS.md.

## Catatan submit (untuk parent)
- Repo GitHub (belum dibuat): blackhome99/news-image-20261205-ekisky25.
- Push: entry.png via web UI (biner), 6 file teks via push-files; About
  (deskripsi + homepage + topik makefun/ai-agents/bounties/growth).
- Bundle: sesi ini saja (builder), --no-discover + --no-family +
  --prompt-file /tmp/prompt-riski.txt --prompt-origin handed-off +
  --system-prompt ~/workspace/system/system_prompt.md +
  --parent-session main f325fb8a. Kit terbaru (bundle butuh manifest.run).
- Kit check sebelum submit; tunjukkan entry.png ke Riski dulu.
