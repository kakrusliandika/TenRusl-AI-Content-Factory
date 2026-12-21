# Control Center v1.1.0 — panduan berurutan

## 1. Bootstrap dasar
- Linux: pasang Docker Engine + Compose v2 berdasarkan docs/02-local-installation. Periksa `docker info`, `docker compose version`, `df -h .`, dan `free -h`.
- Windows/macOS: jalankan Docker Desktop (Linux containers).
- Jalankan `bash install.sh --profile lite` atau PowerShell `.\install.ps1 --profile lite`. Core untuk PostgreSQL, standard untuk worker lebih besar. Di laptop 8GB: lite tanpa AI berat.
- `python3 scripts/manage.py credentials` lalu buka http://localhost:8000. Password rahasia; bila pernah dibagikan, ubah ADMIN_PASSWORD pada .env (minimal 16 karakter acak) dan jalankan manager start. Session lama invalid setelah reload konfigurasi.
- Panel Rust: Installation guide menampilkan progress empat core checks; Integrations & monitoring menampilkan status 64 kebutuhan, endpoint terkonfigurasi, dan link. Activity log memuat event kerja dan log status perintah manager. Log tidak memuat stdout/stderr mentah Docker; untuk diagnosis rinci gunakan `python3 scripts/manage.py logs`.

## 2. n8n
Untuk instalasi pertama gunakan `bash install.sh --profile core --n8n`; jika sudah terinstal, edit FACTORY_N8N=true pada .env lalu start. Buka http://localhost:5678, buat owner account, impor tiga workflow yang tersedia. Ikuti docs/07-ai-workflows.md. Health menunjukkan reachability, bukan izin akses API execution atau keberhasilan workflow. Katalog 20 workflow disertakan, bukan 20 implementasi palsu. Jalankan manual draft dan verifikasi job muncul di panel. Jangan aktifkan workflow terjadwal sampai diuji.

## 3. 9Router dan FreeLLMAPI (opsional)
Dokumentasi upstream:
- https://github.com/decolua/9router/blob/master/i18n/README.id-ID.md
- https://github.com/tashfeenahmed/freellmapi/blob/main/docs/en/deployment/01-docker.md
Jalankan `python3 scripts/manage.py gateway-secrets`. Pilih image release/digest yang telah diperiksa (registry upstream ghcr.io/decolua/9router dan ghcr.io/tashfeenahmed/freellmapi). Jangan gunakan placeholder atau latest untuk production. Isi ROUTER_IMAGE/FREELLMAPI_IMAGE di .env dan ubah FACTORY_9ROUTER / FACTORY_FREELLMAPI menjadi true sesuai kapasitas. Jalankan manager start. Akses dashboard localhost:20128/dashboard dan localhost:3001, setup autentikasi mereka terlebih dahulu.
Probe GET /v1/models dapat membutuhkan token. Tambahkan MONITOR_9ROUTER_TOKEN atau MONITOR_FREELLMAPI_TOKEN pada monitor.env secara lokal (chmod 600 di Unix bila memungkinkan). Jangan commit. Restart manager agar env baru dibaca. HTTP 200 = REACHABLE, bukan bukti free inference atau quota. HTTP 401/403 = AUTH_REQUIRED. Tidak ada pengiriman prompt ke gateway eksternal oleh Factory v1.1.0. Ini keputusan konservatif agar tidak memicu biaya atau fallback berbayar. Model lokal/template tetap bisa digunakan.
Gateway image dan env belum diuji pada container aktual; periksa upstream dan log layanan saat konfigurasi.

## 4. Komponen eksternal
Pasang komponen berikut secara terpisah dan pilih versi stabil yang mendukung CPU. Registry dapat membaca endpoint berbasis env MONITOR_<ID>_URL dan MONITOR_<ID>_DASHBOARD. Endpoint hanya HTTP(S), tanpa query, kredensial URL atau redirect. Probe tidak mengubah data.
- Ollama: docs/07-ai-workflows.md; pilih image dan model kecil, FACTORY_OLLAMA=true. ID ollama.
- llama.cpp: https://github.com/ggml-org/llama.cpp ; build llama-server sesuai petunjuk upstream; model GGUF legal diperlukan. ID llama.
- Voicebox: https://github.com/jamiepine/voicebox ; jalankan CPU profile sesuai release. ID voicebox. Voice cloning bukan bagian pipeline saat ini.
- ComfyUI: https://github.com/Comfy-Org/ComfyUI ; Python venv, torch CPU, model kompatibel. ID comfyui.
- SearXNG: https://docs.searxng.org/ ; ID searxng.
- noVNC: port 1996 sesuai environment, ID novnc. Jangan jalankan desktop baru jika sudah ada.
- OpenCode, Hallmark, YouTube agent skills, Pydantic AI, Trafilatura, Whisper, Piper, OpenCV, pysubs2: install pada venv/container khusus mengikuti upstream; catalog menunjukkan status runtime yang dapat diperiksa dari API, bukan koneksi produksi.
- Rclone: https://rclone.org/drive/ ; `rclone config`, `rclone lsd gdrive:` setelah OAuth, lakukan copy manual hasil ekspor. R2: buat bucket private dan kredensial terbatas. Registry tidak mengirim kredensial OAuth ke URL sembarang dan tidak melakukan upload.
- Social publishing: docs/08-publishing.md; hanya YouTube CLI private dengan approval, platform lain manual export. Developer portal: https://console.cloud.google.com/ ; https://developers.facebook.com/ ; https://developers.tiktok.com/ .
- PostgreSQL/SQLite, FFmpeg/FFprobe, FastAPI dan worker dicek dari runtime; Docker dan host commands dicek oleh manager, bukan socket yang dipasang ke web. Komponen eksternal yang bukan executable/container API tidak otomatis terdeteksi.
- Untuk layanan terpisah, sambungkan ke network Compose yang benar melalui admin dan pastikan hostname dapat di-resolve dari API. Jangan set localhost sebagai endpoint container lain. Dashboard browser URL berbeda dari probe URL. Tidak ada jaringan yang otomatis dibuka ke internet.

## 5. Akses lokal / VPS / Codespaces
Default bind loopback. VPS gunakan SSH forwarding masing-masing port (contoh `ssh -L 8000:127.0.0.1:8000 -L 5678:127.0.0.1:5678 -L 20128:127.0.0.1:20128 -L 3001:127.0.0.1:3001 user@server`). Untuk Codespaces, forward port privately dan set MONITOR_<ID>_DASHBOARD ke URL private hasil forward, bukan URL tebakan. Gunakan HTTPS Caddy untuk panel jika memang dibutuhkan. Jangan publikasikan gateway tanpa autentikasi. Link dibuka lewat klik pengguna.

## 6. Validasi dan maintenance
1. Jalankan doctor, lihat Installation guide.
2. Buat proyek, render, periksa QC, approve dan ekspor.
3. Untuk file lama dari v1.0 yang belum memiliki manifest, revisi dan render ulang sebelum approval. Jangan memperbaiki checksum dengan memalsukan manifest.
4. `python3 scripts/manage.py gc` menampilkan kandidat orphan berumur minimum 24 jam. `python3 scripts/manage.py gc --apply` menghentikan layanan inti dan membersihkan kandidat, lalu menyalakannya kembali. Backup dahulu, jangan jalankan upload CLI bersamaan.
5. `python3 scripts/manage.py backup` mencetak SHA256 arsip; simpan hash dan backup terenkripsi di lokasi terpisah. Restore wajib instalasi fresh sesuai docs/10-maintenance.md; session hasil restore dicabut sebelum startup. Backup gateway/n8n terpisah.
6. Log panel menyimpan transisi status dan aktivitas; log manager mencatat kategori sukses/gagal tanpa detail secret. Full stderr tetap pada terminal/Compose logs. Tidak ada klaim full telemetry token atau automated remote control.
