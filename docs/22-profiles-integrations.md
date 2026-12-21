# 🚀 TenRusl v1.3.0 — Profil, kapasitas & koneksi

## 🖥️ Enam profil instalasi

| Profil | Database | Target setelah core + agen | Root cold (MiB) | Data (MiB) | RAM Docker (MiB) / CPU |
|---|---|---|---:|---:|---|
| mini | SQLite | Tidak ada AI otomatis | 6144 | 2048 | 2048 / 1 |
| lite | SQLite | AI diagnosis bila kapasitas cukup | 6144 | 2048 | 3072 / 1 |
| core | PostgreSQL | AI diagnosis bila kapasitas cukup | 7168 | 2048 | 4096 / 2 |
| standard | PostgreSQL | n8n, llama.cpp diagnosis | 10568 | 2560 | 8192 / 4 |
| full-ai | PostgreSQL | Standard, 9Router, FreeLLMAPI, Ollama, Qwen 1.5B, extended tools image | 22068 | 5808 | 12288 / 4 |
| full-components | PostgreSQL | Full AI, SearXNG, Piper voice ID, Whisper Base | 22668 | 6122 | 16384 / 4 |

Angka adalah anggaran konservatif, bukan ukuran image terkompresi atau benchmark. Mencakup cadangan root 3 GiB, cold-build tambahan 3 GiB, cadangan data 2 GiB; budget Ollama lokal contoh 2048 MiB. Lite/core dapat menambah 1500 MiB root dan 512 MiB data jika mencoba AI diagnosis. RAM fisik yang tersedia diperiksa lagi per operasi. Cadangan tidak menjamin build bebas lonjakan. Jika berbagi filesystem, root gate mencakup jumlah root + data; model/persistent disk juga diperiksa. Tidak ada pemindahan Docker storage atau prune otomatis.

~~~bash
bash install.sh --profile mini --check-only
bash install.sh --profile lite --check-only
bash install.sh --profile standard --check-only
bash install.sh --profile full-ai --check-only
bash install.sh --profile full-components --check-only
~~~

Setelah PASS, jalankan profil yang dipilih tanpa --check-only. --prepare-only membuat .env privat dan monitor.env tanpa start. Alias bentuk spasi juga diterima, tetapi untuk automation gunakan hyphen. Existing .env tidak dimigrasikan antar profil.

**Instabox dari audit sebelumnya:** Docker 2 CPU, RAM 7.8 GiB, root awal 11 GiB dan data 16 GiB. Mini/lite cocok sebagai target awal; standard/full HOLD pada CPU, RAM dan/atau root. Jika root tinggal 3.7 GiB, cold build versi baru juga HOLD. Periksa angka terbaru, jangan mengandalkan log lama. Jangan menghapus volume atau image global.

## 🧩 Batas target full

- Full memasang target terkelola setelah prasyarat dan kapasitas lulus. Tidak mengklaim semua fitur 64-item catalog telah terimplementasi.
- Ollama membutuhkan OLLAMA_IMAGE digest resmi yang telah direview, OLLAMA_MODEL lokal (bukan endpoint/cloud) dan OLLAMA_MODEL_BUDGET_MIB. Setelah service siap, operator memuat dan menguji model lokal; worker harus membaca konfigurasi tersebut. Unduhan model cloud/berbayar tidak otomatis.
- Extended runtime memerlukan requirements.extended.lock yang benar-benar lengkap dan hash-locked. Template bukan lock. Build menghasilkan image tenrusl-content-factory:1.3.0-tools, bukan aktivasi langsung API/worker. Aktivasi memerlukan maintenance terencana dan smoke test. Piper/Faster Whisper/Silero/OpenCV/pysubs2/Trafilatura/feedparser/Pydantic AI adalah kemampuan potensial runtime, bukan pipeline otomatis.
- Voicebox/ComfyUI/Postiz/Redis/noVNC memerlukan desain dan review deployment tersendiri. Instalasi media besar tidak dipaksakan pada VPS CPU kecil.
- Google Drive/R2/Workers/YouTube/Meta/TikTok/analytics memerlukan akun, OAuth/API scope, kebijakan kuota dan izin; tidak ada credential dummy maupun auto-publish. Rclone, Git/GitHub CLI dan Docker CLI tetap tool operator host, bukan privilege dalam container web.
- --allow-partial melewati target dengan prasyarat yang belum terpenuhi, **bukan** melonggarkan storage/RAM/CPU gate profil penuh. Hasil parsial tercatat. Untuk VPS kecil pilih profil lebih kecil dan tambahkan komponen yang muat.

## 🎛️ Panel dan troubleshooting

Buka /api/control/ui#profiles untuk perkiraan berdasarkan heartbeat agent. App Manager mengizinkan batch hingga delapan target; modal konfirmasi menghitung budget sebelum submit. Setiap operasi tetap diperiksa agent agar perubahan kapasitas tidak diabaikan. Hanya ID/action allowlist; tidak ada remote shell arbitrary. Modal log menunjukkan progres fase, hasil, kategori error, dan status terakhir. Bila request sudah diterima, pantau ID yang sama atau buka Riwayat. AI troubleshooting opsional bersifat saran, tidak mengubah host otomatis.

## 🔗 n8n, 9Router & FreeLLMAPI

1. Instal n8n dari App Manager, buat owner di dashboard.
2. Untuk akses lokal melalui SSH, gunakan port yang Anda forward, misalnya 15678 → 5678. Pada modal Konfigurasi simpan port dashboard laptop; nilai ini hanya preferensi browser, bukan port container.
3. Buat key melalui n8n Settings → n8n API dengan scope sesuai kebutuhan daftar/impor workflow. Di Panel → Koneksi & otomasi klik **Konfigurasi API n8n**, masukkan key dan Simpan token. Key disimpan 0600 di data privat, tidak dikembalikan ke browser dan tidak dipakai untuk monitoring endpoint lain.
4. Pilih Uji koneksi. Status CONNECTED membuktikan daftar API dapat dibaca; REACHABLE hanya health, bukan keberhasilan workflow.
5. Pilih **Impor ke n8n** untuk Health Check, Manual Draft atau Daily Draft. Import tidak mengaktivasi jadwal, tidak menimpa workflow bernama sama, dan menolak bila daftar tidak lengkap (maksimal lima halaman). Jalankan pemeriksaan health dari editor n8n.
6. Untuk Manual Draft/Daily Draft, buat credential Header Auth di n8n: Name Authorization; Value Bearer diikuti token AUTOMATION_TOKEN Factory (baca privat). Assign credential pada node Factory API. Uji manual; aktifkan jadwal hanya dengan persetujuan operator. Key n8n tidak menggantikan token Factory.
7. 9Router/FreeLLMAPI: gunakan modal masing-masing untuk Bearer token monitoring /v1/models. Tidak digunakan otomatis untuk inferensi; tidak ada fallback berbayar.
8. Periksa lagi Koneksi & otomasi. Jangan menganggap workflow “active” adalah eksekusi sukses. Pantau n8n executions dan job Factory sampai review.

Dokumentasi API: https://docs.n8n.io/api/authentication/ dan https://docs.n8n.io/api/api-reference/

## 🛠️ MCP/CLI/Skill

~~~bash
python3 scripts/factory_cli.py health
python3 scripts/factory_cli.py --port 18001 health
python3 scripts/factory_mcp.py
~~~

CLI dan MCP stdio menggunakan port loopback FACTORY_CLI_PORT (default 8000) dan token scope FACTORY_AUTOMATION_TOKEN yang disetel privat jika ingin status/draft. Draft memerlukan konfirmasi eksplisit dan idempotency key. MCP server stdio memakai handshake kompatibilitas 2025-11-25, mendukung health, status, draft; tidak menjalankan shell, instalasi, restore, atau publish. Konfigurasi client MCP sesuai dokumentasinya, bukan expose listener. Skill: skills/custom/factory-automation/SKILL.md (petunjuk, bukan agent yang mengeksekusi tindakan tanpa izin).

## 💾 Backup dan release gate

Panel snapshot otomatis/manual SQL/JSON dan restore snapshot lokal hanya SQLite seperti RC.3; PostgreSQL gunakan backup CLI pg_dump pada maintenance window. File video dan volume layanan eksternal tidak masuk snapshot logis. Ganti password panel dan jangan bagikan bootstrap credential. Untuk production, uji build Rust/Docker, service/account/model aktual n8n/LLM, PostgreSQL, visual browser, storage pressure, security scan, dan recovery. Dependency serta digest dipertahankan dari basis yang dipin; tidak ada klaim semua merupakan versi terbaru upstream.

### 🔬 Menyiapkan extended lock tanpa merusak core

Lakukan pada lingkungan Python 3.12/amd64 yang sama dengan image core (container sementara atau VM staging). Jangan pip install ke API/worker yang sedang berjalan. Gunakan direktori scratch berkapasitas cukup; pip dry-run dapat mengunduh wheel. Perintah di bawah menggunakan PyPI resmi dan report untuk review, bukan instalasi.

~~~bash
# requirements.lock dari source release; hapus extras dari constraints saja
sed 's/\[binary\]//' requirements.lock > /tmp/factory-constraints.txt
python -m pip install --dry-run --ignore-installed --only-binary=:all: \
  --index-url https://pypi.org/simple \
  --constraint /tmp/factory-constraints.txt \
  --requirement requirements.lock \
  --report /tmp/extended-report.json \
  pydantic-ai-slim piper-tts faster-whisper opencv-python-headless \
  pysubs2 trafilatura feedparser
python scripts/extended_lock_draft.py /tmp/extended-report.json requirements.extended.lock.review
~~~

Jika resolver gagal, jangan menghapus pin atau downgrade core secara paksa. Tinjau konflikt, wheel size, license, audit CVE dan hash/provenance sebelum menyalin draft yang telah direview ke requirements.extended.lock. Setelah itu gunakan App Manager → Extended Python runtime pack → Instal. Build belum mengganti image produksi dan harus diuji sebelum aktivasi.

## 📦 Deployment yang konsisten
Gunakan `python3 scripts/manage.py config-check` setelah prepare/konfigurasi untuk mengecek merge overlay aktif tanpa build/pull/start. Untuk Codespaces, Windows/macOS/WSL dengan Docker Desktop gunakan core-only. Anggaran pada tabel berlaku cold build dengan FS terpisah, bukan ukuran riil; preflight merupakan sumber angka aktual. Lihat [referensi](23-deployment-reference.md).
