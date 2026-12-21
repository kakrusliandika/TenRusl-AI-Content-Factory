# 🚀 Smart Installer — TenRusl AI Content Factory v1.3.0

> Source untuk staging. Panduan ini tidak menganggap semua VPS identik. Instalasi core, ketersediaan agen host, model siap, dan inferensi berhasil adalah status berbeda.

## 🧭 1. Pilih server dan profil

Gunakan [Profil & integrasi v1.3.0](22-profiles-integrations.md). Tersedia mini, lite, core (kompatibilitas), standard, full-ai dan full-components. Jalankan preflight --check-only dengan nama profil yang benar sebelum instalasi; flag ini tidak membuat .env.

Budget mencakup cold build 6 GiB root atau 3 GiB jika image core sudah tersedia, data 2 GiB, dan biaya tambahan setiap target. Lite memerlukan minimal 3 GiB Docker RAM/1 CPU; AI opsional memerlukan 4 GiB Docker RAM dan 2,5 GiB RAM host tersedia. Docker dan containerd bisa memakai filesystem terpisah. Pada 2 CPU gunakan satu worker/1 thread FFmpeg, hindari render berat bersamaan inferensi.

✅ Linux x86_64 atau ARM64, systemd, Python 3.10+, Docker Engine/Compose v2+, operator non-root yang berwenang menggunakan sudo/Docker.
⚠️ Linux tanpa systemd, rootless Docker, Podman, LXC terbatas, Windows/macOS dan Docker Desktop: setup manual atau core-only dengan `--skip-host-agent --skip-ai`. Dukungan arsitektur image optional harus dicek per image. Jangan anggap layanan arm64 tersedia hanya karena core kompatibel.

## 🔍 2. Audit VPS

```bash
cat /etc/os-release
uname -m
nproc
free -h
df -hT / /tmp
findmnt /data || true
docker info --format 'CPUs={{.NCPU}} Memory={{.MemTotal}} Root={{.DockerRootDir}}'
docker compose version
docker system df
```

📌 Docker dapat melaporkan CPU lebih sedikit daripada nproc. Gunakan kapasitas Docker untuk budgeting. Disk root dan disk data terpisah bukan satu pool. Docker modern dapat menyimpan image/container snapshot di /var/lib/containerd selain /var/lib/docker. Jangan pindahkan storage daemon dengan symlink atau menghapus volume tanpa backup, verifikasi mount, dan downtime terencana.

## 🛠️ 3. Prasyarat per distribusi

Pasang paket dasar sebelum clone. Jangan jalankan skrip pipe-to-shell yang tidak direview, jangan expose Docker socket.

### 🐧 Debian 12/13, Ubuntu LTS, Linux Mint, Kali
```bash
sudo apt update
sudo apt install -y git ca-certificates curl python3 sudo
```
Ikuti instruksi resmi Docker Engine untuk distribusi yang sesuai:
- Debian: https://docs.docker.com/engine/install/debian/
- Ubuntu: https://docs.docker.com/engine/install/ubuntu/
- Kali/Mint: ikuti kompatibilitas basis distro; review codename repository sebelum memasang. Jangan memaksa repo Ubuntu pada Debian.
- Docker Compose plugin: https://docs.docker.com/compose/install/linux/

### 🎩 Fedora, Rocky, Alma, RHEL
```bash
sudo dnf install -y git ca-certificates curl python3 sudo
```
Docker resmi: https://docs.docker.com/engine/install/fedora/ dan https://docs.docker.com/engine/install/rhel/. Untuk distro turunan periksa versi yang didukung. SELinux tetap aktif; tangani label bind mount secara spesifik jika perlu.

### 🍎 macOS / 🪟 Windows
Gunakan Docker Desktop dan Compose Linux containers. WSL2 dengan Docker Desktop integration tetap core-only; agen hanya pada Linux systemd dengan native local Docker default, sudo dan operator yang memenuhi preflight. Instal Python 3.10+ dan Git. Desktop native: jalankan core-only; jangan gunakan agen Linux/systemd secara native. Kebijakan lisensi Docker Desktop berbeda berdasarkan jenis organisasi; cek https://docs.docker.com/subscription/desktop-license/ sebelum penggunaan komersial.

### 🔑 Operator Docker
Jika provider memberi root, buat operator administratif sesuai kebijakan organisasi, lalu login ulang sebagai operator tersebut. Contoh Debian/Ubuntu (ganti nama bila sudah ada):
```bash
# Jalankan langkah ini sebagai administrator VPS, bukan dari panel web.
sudo adduser tenrusl
sudo usermod -aG sudo,docker tenrusl
sudo systemctl enable --now docker
sudo -iu tenrusl
id
docker info
docker compose version
```
Keanggotaan grup docker setara akses root. Hanya berikan ke admin tepercaya. Jangan chmod 666 /var/run/docker.sock atau membagikan akun ini kepada pengguna panel biasa. Logout/login setelah perubahan grup apabila diperlukan.

## 📥 4. Clone dan init

Gunakan release/commit yang sudah direview. Paket ZIP v1.3.0 ini belum otomatis masuk GitHub; setelah Anda publikasi, checkout tag/commit release yang sesuai. Untuk sementara ekstrak ZIP ke direktori bersih dan gunakan perintah install yang sama.

```bash
git clone https://github.com/kakrusliandika/TenRusl-AI-Content-Factory.git
cd TenRusl-AI-Content-Factory
git status --short
git log -1 --oneline
bash install.sh --profile lite --check-only
bash install.sh --profile lite
```

🔧 Default command memulai:
1. Deteksi platform, Docker context lokal, Compose, disk, CPU, RAM; hitung cumulative budget. Jika root, remote daemon, kapasitas tidak cukup atau systemd tidak ada, stop dengan penjelasan.
2. Setelah gate lulus, generate .env acak dan monitor.env (0600); konfigurasi existing tidak ditimpa.
3. Siapkan spool dengan UID/GID container yang dibutuhkan; pasang core API, worker, Rust panel.
4. Daftarkan systemd host agent dengan persetujuan sudo lokal (satu kali). Tidak ada Docker socket di API.
5. Masukkan instalasi AI lokal ke antrean agen. Unduh model pinned dan cocokkan SHA256; tarik image digest-pinned. Model hanya dipasang bila budget terpenuhi.
6. Start llama.cpp pada jaringan Docker internal, cek /health dari API; jika gagal, rollback flag dan pertahankan core. Tidak ada cloud fallback atau publikasi otomatis.
7. Tampilkan URL dan cara mengambil password secara privat.

💡 Pilihan:
```bash
bash install.sh --profile lite --check-only     # cek VPS tanpa mengubah file
bash install.sh --profile lite --prepare-only   # hanya konfigurasi
bash install.sh --profile lite --skip-ai       # core + agen
bash install.sh --profile lite --skip-host-agent --skip-ai # desktop / core-only
bash install.sh --profile lite --n8n           # n8n opt-in, cek budget lebih dulu
bash install.sh --profile mini
bash install.sh --profile standard --check-only
bash install.sh --profile full-ai --check-only
bash install.sh --profile full-components --check-only
```
Default mode local, port 8000. Ganti port pertama kali dengan --port 8001. Untuk mode HTTPS publik, review Caddy/firewall/DNS lalu gunakan --mode vps --domain example.com. Jangan expose n8n/gateway/AI ke internet. VPS mode mengubah COOKIE_SECURE; bila existing .env, perubahan tidak otomatis diterapkan.

## 🧠 5. Asisten lokal tanpa biaya token

- **llama.cpp** CPU-only image resmi server-b10362, OCI digest index dipin (x86_64/arm64).
- **Qwen2.5-0.5B-Instruct GGUF Q4_K_M** Apache-2.0, sekitar 491 MB model; revision 6dd44a1fb35d11b5d1b28902876ce3cc9e882d0e, SHA256 74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db.
- Tanpa API key, tidak menggunakan provider cloud atau fallback berbayar. Biaya infrastruktur VPS, bandwidth dan listrik tetap mungkin ada.
- Model kecil hanya menjelaskan kategori error yang diketahui. Pengetahuan tidak selalu tepat untuk semua VPS. Rekomendasi deterministic disertakan dan selalu menjadi fallback.
- Service AI hanya terhubung ke network internal; tidak ada port host. Tidak menerima prompt bebas, log mentah, password, URL arbitrary, API credentials, shell, sudo, atau akses Docker.
- Health HTTP 200 menandakan siap menerima request, bukan janji kualitas. Status LOCAL_AI muncul hanya bila request inferensi diagnosis berhasil.

Sumber resmi:
- https://github.com/ggml-org/llama.cpp/pkgs/container/llama.cpp/1119915386?tag=server-b10362
- https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/main/qwen2.5-0.5b-instruct-q4_k_m.gguf

Bila AI HOLD atau gagal: buka Control Center, pilih AI Troubleshooter · llama.cpp → Instal setelah resource mencukupi. AI tidak perlu aktif untuk menunjukkan rekomendasi standar.

## 🔐 6. Akses web panel privat

Di VPS:
```bash
python3 scripts/manage.py credentials
curl -fsS http://127.0.0.1:8000/healthz
```
Jangan screenshot atau kirim password ke chat. Di laptop lokal (bukan VPS):
```bash
ssh -fN -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L 127.0.0.1:18001:127.0.0.1:8000 USER@VPS
curl -fsS http://127.0.0.1:18001/healthz
```
Instabox: gunakan username/hostname/port SSH dari portal, tambahkan -p 2222 jika sesuai instruksi provider. Buka http://127.0.0.1:18001/ dan login, lalu Control Center: http://127.0.0.1:18001/api/control/ui.

## 🧩 7. Klik instal dan integrasi

| Komponen | Cara |
|---|---|
| n8n | Instal → login/setup akun → impor workflow inactive → set header Bearer di credential → uji manual |
| 9Router / FreeLLMAPI | Instal → setup account → konfigurasi token monitor lewat panel → uji /v1/models; bukan bukti inferensi gratis |
| SearXNG | Instal → uji endpoint dan search; upstream bisa membatasi |
| Ollama | Review image digest/model dan storage besar; bukan auto batch |
| llama.cpp | Smart Installer atau klik Instal; AI troubleshooting |
| Piper / Whisper / Qwen 1.5B | Unduh model terverifikasi; file presence bukan pipeline |
| Pydantic AI / OpenCV / pysubs2 / Trafilatura / RSS | Build extended pack hanya dengan lock lengkap ber-hash, lalu aktivasi maintenance |
| Voicebox / ComfyUI / Postiz / Redis / noVNC | Belum memiliki adapter instal otomatis; review dependency/CPU/GPU |
| Rclone / Drive / R2 / Workers / social / analytics | Setup akun, OAuth, kuota, lisensi, adapter masing-masing; jangan sambungkan tanpa credentials terverifikasi |

Modal menampilkan progres tahapan, kategori error dan riwayat log. Jika gagal, AI mencoba diagnosis otomatis; bila offline, standar tetap tampil. Tidak ada eksekusi saran AI. Setelah Anda validasi langkah perbaikan, klik ulang tindakan yang diizinkan. Jangan mengulang install selama operasi sebelumnya berjalan.

## 💾 8. Backup, restore, dan akun

Control Center → Backup & restore → Backup sekarang / jadwal 6–168 jam. SQL dan JSON snapshot logis SQLite; unduh keduanya. Restore snapshot lokal terpercaya hanya ketika job/publikasi tidak aktif. Snapshot pre-restore otomatis. Media, rahasia, settings, n8n/gateway dan file model tidak termasuk. Backup full-data melalui CLI dan backup volume service eksternal tersendiri; simpan terenkripsi di lokasi berbeda. PostgreSQL memerlukan pg_dump/restore, bukan fungsi snapshot SQLite.
Keamanan akun → ubah password admin minimal 16 karakter, seluruh sesi dicabut. Password bootstrap .env tidak berlaku setelah rotasi; jangan mengirimnya ke chat.

## 🧯 9. Troubleshooting

| Gejala | Verifikasi aman |
|---|---|
| Docker absent | Instal dari dokumentasi resmi OS, cek docker info/compose version |
| Permission denied | Cek id, UID/GID dan direktori mount; jangan chmod 777 |
| Storage gate | df -h / /data, docker system df; backup dan rencanakan storage |
| Port collision | ss -ltnp di laptop/VPS yang tepat, pilih port loopback lain |
| AI unavailable | Cek batas RAM, model, log llama; jangan mengaktifkan API berbayar |
| HTTP 401/403 gateway | Setup token secara privat; 401 tidak berarti container rusak |
| AI / agent offline | systemctl status tenrusl-control-agent.service; journalctl -u tenrusl-control-agent.service -n 60 (jangan bagikan secrets) |
| SSH -N tampak diam | Normal, tunnel foreground; cek port laptop melalui ss/curl |
| Health HTTP 200 tetapi pipeline gagal | Lakukan pengujian draft → review → render → review → ekspor |

```bash
python3 scripts/manage.py status
python3 scripts/manage.py doctor
python3 scripts/manage.py logs
sudo systemctl status tenrusl-control-agent.service --no-pager
```
Tidak ada global prune otomatis. Jangan gunakan `docker system prune -a --volumes` sebagai perbaikan umum.

## 🔄 10. Upgrade instalasi existing (termasuk Instabox)

**Jangan clone/overwrite direktori live langsung.** Simpan .env, monitor.env, compose override, seluruh databasenya dan volume bind, serta backup file video. Pastikan antrean job dan operasi kosong. Periksa image/disk root. Review override yang masih menunjuk tag lama; jangan boot v1.3.0 memakai image extended v1.1.0. Build/validasi v1.3.0 pada staging terlebih dahulu. Stop host agent secara eksplisit saat maintenance, lalu backup dan upgrade sesuai docs/19-control-center-upgrade.md dan docs/10-maintenance.md. Pastikan lisensi dan digest upstream masih aman sebelum pull. Installer tidak memindahkan /var/lib/containerd atau mengganti volume otomatis.

Instabox dengan root 3.7 GiB terakhir dilaporkan **tidak memenuhi gate cold build**. Gunakan ruang /data untuk proyek/model; siapkan ruang root/runtime Docker melalui prosedur provider atau staging build. Jangan menurunkan reserve hanya untuk memaksa install.

## ✅ 11. Acceptance test setelah provisioning

- Core health, login/rotasi password; agent online; semua port terbatas loopback.
- Instal komponen ringan melalui panel, uji operasi gagal yang aman (misalnya konfigurasi model Ollama belum lengkap), amati modal diagnosis. AI success hanya jika respons model diterima.
- Uji backup/restore database dan verifikasi artikel/media terpisah.
- Jalankan render template end-to-end, ffprobe, ekspor, verifikasi SHA256.
- Audit dependency/image/secret, uji restart VPS, recovery, quota, browser desktop/tablet/mobile. Jangan nyatakan production-ready sebelum uji live selesai.

## Pembaruan deployment v1.3.0
Native Desktop/WSL/Codespaces gunakan `--skip-host-agent --skip-ai` pada preflight dan instalasi. Semua enam profil memiliki gate kumulatif; full tidak identik 64 katalog. Setelah konfigurasi gunakan manager config-check. Referensi: [profil](22-profiles-integrations.md), [deployment](23-deployment-reference.md).
