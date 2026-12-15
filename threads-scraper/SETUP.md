# Setup: Threads Reply Scraper

Panduan menjalankan scraper reply Threads di fork `famous-all-stars/scrapfly-scrapers`.
Scraper mengambil satu post Threads beserta reply langsungnya, lalu menyimpannya ke JSON dan CSV.

## 1. Prasyarat

- Python 3.12 atau lebih baru
- [Poetry](https://python-poetry.org/docs/#installation)
- API key Scrapfly dari https://scrapfly.io/dashboard
- Opsional: akun Threads untuk mode login (lihat [bagian 4](#4-mode-login-disarankan))

## 2. Install

```shell
git clone git@github.com:famous-all-stars/scrapfly-scrapers.git
cd scrapfly-scrapers/threads-scraper
poetry install --no-root
```

## 3. Konfigurasi

Semua pengaturan dibaca dari environment variable. Simpan di file `.env` di folder `threads-scraper/`.
File `.env` sudah ada di `.gitignore`, jadi tidak akan ikut ter-commit.

```shell
# .env
SCRAPFLY_KEY=scp-live-xxxxxxxx
THREADS_COOKIES='sessionid=...; csrftoken=...; ds_user_id=...; ig_did=...'
THREADS_COUNTRY=ID
# THREADS_PROXY_POOL=residential
# MAX_REPLY_PAGES=500
```

| Variable | Wajib | Default | Fungsi |
|---|---|---|---|
| `SCRAPFLY_KEY` | Ya | - | API key Scrapfly |
| `THREADS_COOKIES` | Tidak | kosong (tanpa login) | Cookie akun Threads yang sedang login. Tanpa login, Threads hanya memberi sekitar 20–30 reply per post |
| `THREADS_COUNTRY` | Tidak | `US` | Negara IP proxy. Pakai negara akun login (mis. `ID`) supaya login tidak dianggap mencurigakan |
| `THREADS_PROXY_POOL` | Tidak | datacenter | Isi `residential` untuk IP residential. Biayanya 25 credit per request, bukan 1 |
| `MAX_REPLY_PAGES` | Tidak | `500` | Batas jumlah halaman reply (10 reply per halaman). Dipakai untuk membatasi biaya |

Muat `.env` ke shell sebelum menjalankan scraper:

```shell
set -a; source .env; set +a
```

## 4. Mode login (disarankan)

1. Login ke https://www.threads.com di browser. Sebaiknya pakai **akun sekunder**, bukan akun pribadi atau akun utama.
2. Buka DevTools → tab **Network** → refresh halaman → pilih salah satu request ke `threads.com`.
3. Di **Request Headers**, salin seluruh nilai header `Cookie`. Pastikan berisi `sessionid`, `csrftoken`, dan `ds_user_id`.
4. Tempel nilainya ke `THREADS_COOKIES` di `.env`.

Saat scraper berjalan, log menampilkan `logged in as viewer <id>` kalau login berhasil.
Kalau muncul `THREADS_COOKIES is set but the page was served logged out`, cookie sudah kedaluwarsa. Ulangi langkah di atas.

> **Keamanan:** `sessionid` memberi akses penuh ke akun Threads tersebut. Jangan commit, jangan kirim lewat chat, dan jangan tempel di issue atau PR.
> Scraping dengan akun yang login melanggar ketentuan Meta, dan akunnya bisa terkena checkpoint atau ban.

## 5. Menjalankan

```shell
poetry run python scrape_replies.py https://www.threads.com/@username/post/KODEPOST
```

Hasilnya disimpan di `results/`:

- `replies_<KODEPOST>.json`: post utama (`thread`) dan daftar reply (`replies`)
- `replies_<KODEPOST>.csv`: satu reply per baris, bisa dibuka di Excel atau Google Sheets

`results/` berisi data pengguna Threads (username, isi reply). **Jangan di-commit.**

Contoh scraper bawaan (satu post dan satu profil) dan test:

```shell
poetry run python run.py
poetry run pytest test.py
```

## 6. Batasan dan biaya

- **Hanya reply langsung.** Balasan di dalam reply tidak diambil. Karena itu, jumlah hasil selalu lebih kecil dari `reply_count` post.
  Contoh: post dengan 1.772 reply menghasilkan 983 reply langsung.
- **Biaya Scrapfly per post dengan ~1.000 reply** (sekitar 98 request):

  | Proxy | Credit per run | Plan Free (1.000/bulan) | Plan Discovery (200.000/bulan) |
  |---|---|---|---|
  | Datacenter (default) | ~120 | ~8 run | ~1.600 run |
  | Residential | ~2.450 | tidak cukup untuk 1 run | ~80 run |

  Jumlah credit sebenarnya bisa dicek di dashboard Scrapfly → Monitoring.
- Request diproses satu per satu, jadi 1.000 reply butuh beberapa menit.

## 7. Troubleshooting

Scraper menulis ke log kenapa pagination berhenti:

| Log | Arti | Solusi |
|---|---|---|
| `first reply screen: N replies, has_next_page=False` | Threads tidak memberi halaman berikutnya | Biasanya karena tidak login. Isi `THREADS_COOKIES` |
| `... query=False` atau `lsd=False` | Struktur halaman Threads berubah | Cek apakah ada update di upstream (bagian 8) |
| `reply pagination error: ...` | API Threads menolak request | Cookie kedaluwarsa atau akun dibatasi. Ganti cookie, atau coba `THREADS_PROXY_POOL=residential` |
| `reply pagination ended ... has_next_page=False` | Semua reply yang bisa diakses sudah diambil | Normal |
| `encountered endless login requirement redirect loop` | Threads terus mengarahkan ke halaman login | Pastikan URL post benar. Coba lagi dengan mode login |

## 8. Update dari upstream Scrapfly

Fork ini mengikuti `scrapfly/scrapfly-scrapers`. Untuk menarik perubahan terbaru:

```shell
git remote add upstream https://github.com/scrapfly/scrapfly-scrapers.git   # sekali saja
git pull upstream main
git push origin main
```
