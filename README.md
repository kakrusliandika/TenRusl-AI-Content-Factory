<div align="center">

# 🎬 TenRusl AI Content Factory

**Self-hosted AI content production • Smart Installer • Flat Vector Control Center**

Produksi konten dari brief hingga video siap direview, dengan otomasi lokal, manajemen komponen melalui web panel, dan infrastruktur yang dapat Anda kendalikan sendiri.

![Version](https://img.shields.io/badge/version-1.3.0-2563eb?style=flat-square)
![Status](https://img.shields.io/badge/status-release%20candidate-f59e0b?style=flat-square)
![Rust](https://img.shields.io/badge/Rust-WASM-000000?style=flat-square&logo=rust)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?style=flat-square&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Lite-003B57?style=flat-square&logo=sqlite)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Core-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-rendering-007808?style=flat-square&logo=ffmpeg&logoColor=white)
![Local first](https://img.shields.io/badge/AI-local%20first-0d9488?style=flat-square)

<img src="apps/backend/factory/control_ui/studio.svg" alt="Ilustrasi flat vector original TenRusl Control Center" width="420">

[🚀 Instalasi](#instalasi) · [🧩 App Manager](#integrasi) · [🤖 AI Lokal](#ai) · [📖 Dokumentasi](#dokumentasi) · [🐛 Laporkan Bug](https://github.com/kakrusliandika/TenRusl-AI-Content-Factory/issues)

</div>

> [!IMPORTANT]
> **v1.3.0 adalah paket source untuk validasi staging, bukan sertifikasi production.** Paket ini menyediakan source code, bukan image siap jalan yang telah diuji pada seluruh VPS. Build Rust/WASM, Docker staging, browser, systemd, PostgreSQL, dan inferensi AI lokal nyata masih memerlukan validasi. Lihat [VALIDATION.txt](VALIDATION.txt) dan [laporan audit](AUDIT-AND-VALIDATION.md).

### ⚡ Quick Start

Setelah Docker, Compose, Python dan source **v1.3.0** tersedia:

```bash
bash install.sh --profile lite --check-only
bash install.sh --profile lite
```

Buka panel lokal pada port 8000, atau gunakan SSH tunnel jika berada di VPS. Panduan langkah demi langkah tersedia di bagian [instalasi](#instalasi).

---

<a id="daftar-isi"></a>
## 📚 Daftar Isi

- [🎯 Tentang Proyek](#tentang)
- [✨ Fitur Utama dan Perubahan v1.3.0](#fitur)
- [🏗️ Arsitektur dan Alur Produksi](#arsitektur)
- [💻 Persyaratan Sistem dan Profil](#persyaratan)
- [🚀 Instalasi Lengkap](#instalasi)
  - [Linux dan VPS](#linux)
  - [Windows dan macOS](#desktop)
  - [Instabox Debian 13](#instabox)
  - [Akses Dashboard melalui SSH](#akses)
  - [Deployment HTTPS](#https)
- [🎨 Panduan Web Panel](#panel)
- [🧩 App Manager dan Matriks Integrasi](#integrasi)
- [🤖 AI Lokal dan Free-only Policy](#ai)
- [⚙️ Konfigurasi Lingkungan](#konfigurasi)
- [🔄 Otomasi n8n dan API](#otomasi)
- [🎥 Rendering, Review dan Publikasi](#publikasi)
- [💾 Backup, Restore dan Password](#backup)
- [🛡️ Keamanan dan Operasional](#keamanan)
- [🖥️ Service Management](#manajemen)
- [🔧 Troubleshooting](#troubleshooting)
- [📦 Upgrade dan Uninstall](#upgrade)
- [🧪 Development dan Pengujian](#pengujian)
- [📁 Struktur Repository](#struktur)
- [📖 Dokumentasi Lengkap](#dokumentasi)
- [🗺️ Roadmap, Kontribusi dan Lisensi](#roadmap)

---

<a id="tentang"></a>
## 🎯 Tentang Proyek

TenRusl AI Content Factory adalah workbench produksi video yang menggabungkan pengelolaan proyek, pembuatan naskah, antrean worker, rendering FFmpeg, review, ekspor media, serta pengelolaan layanan dan integrasi dalam satu deployment self-hosted.

Dirancang untuk kreator konten, developer, homelab dan VPS CPU yang mengutamakan efisiensi. Profil **Lite** menggunakan SQLite, dapat membuat video template tanpa layanan LLM, dan tidak membutuhkan GPU atau akun AI berbayar untuk pipeline dasar.

**Prinsip desain**

- 🏠 **Local-first:** data produksi dan artefak tetap berada pada infrastruktur operator.
- ⚡ **CPU-first:** mulai dengan satu worker, satu thread FFmpeg, dan model kecil.
- 📦 **Docker-first:** deployment reproducible melalui Docker Compose dan source code yang direview.
- 🧠 **AI-assisted:** diagnosis instalasi melalui model lokal jika resource mencukupi; rekomendasi standar tetap tersedia saat AI offline.
- 👤 **Human approval:** review naskah dan video sebelum ekspor/publikasi.
- 🔒 **Secure by design:** autentikasi admin, port loopback, agen host dengan allowlist, tanpa Docker socket di API.
- 💸 **Free-only generation:** tidak ada fallback otomatis ke provider LLM berbayar; biaya VPS, listrik, bandwidth, layanan eksternal dan lisensi tetap menjadi tanggung jawab operator.

<a id="fitur"></a>
## ✨ Fitur Utama

| Modul | Kemampuan |
| --- | --- |
| 🎬 Content Studio | Proyek, brief, prompt, bahasa, sumber, naskah dan antrean |
| 📝 Script Review | Draft template atau naskah AI Ollama opsional; edit sebelum render |
| 🎞️ Media Worker | Video tipografi 16:9 dan 9:16, audio opsional eSpeak NG, subtitle SRT, QC FFprobe |
| 📤 Publishing | Ekspor manual enam platform, catatan publikasi; YouTube private upload via CLI opsional |
| 🎨 Web Panel | Rust/WASM, Axum, tema terang/gelap/sistem, desain flat vector original |
| 🔌 Koneksi & otomasi | n8n API key, daftar workflow, starter import, MCP/CLI dan skill lokal |
| 💻 Profil & kapasitas | Estimasi cold/warm, disk root dan data, CPU dan RAM sebelum provisioning |
| 🧩 App Manager | Install/check/start/stop/restart komponen yang didukung; antrean batch |
| 📋 Operation History | ID operasi, progres tahap, log aman, status gagal/interrupted dan diagnosis |
| 🤖 Smart Installer | Preflight, core, agen systemd dan percobaan setup AI lokal sesuai resource |
| 📊 Monitoring | Heartbeat worker, probe layanan, ketersediaan runtime dan katalog komponen |
| 💾 Backup Center | Snapshot logis SQLite SQL/JSON, otomatis/manual dan restore terjaga |
| 🔐 Account Security | Ubah password admin, pembatalan seluruh sesi, autentikasi dan CSRF |

### 🎨 Yang baru pada v1.3.0

- Visual flat vector original dengan navigasi lebih terstruktur, kartu kategori, pencarian dan status resource.
- Pemisahan panel produksi, App Manager, riwayat operasi, backup dan keamanan.
- Modal operasi dengan progres bertahap, log, diagnosis, **Lanjut pantau** dan akses riwayat.
- Perbaikan race status dan keterbacaan file request antarpengguna host/container.
- Status RUNNING atau FAILED ditulis sebelum request dihapus; riwayat mencakup antrean.
- Polling terbatas tanpa mengulang POST instalasi ketika status sementara tidak ditemukan.
- Maksimal delapan request pending; tidak ada instalasi massal Ollama.
- Preflight kumulatif enam profil, termasuk pilihan multi-komponen dari panel.
- Integrasi n8n API key, daftar workflow dan impor starter inactive; CLI, MCP stdio, dan skill otomasi lokal.
- Modal konfigurasi token dan port SSH dashboard; halaman Profil & kapasitas serta Koneksi & otomasi.
- Artefak WASM lama tidak disertakan: bangun ulang panel dari source v1.3.0.

Detail: [Changelog](CHANGELOG.md) · [Profil dan integrasi v1.3.0](docs/22-profiles-integrations.md).

<a id="arsitektur"></a>
## 🏗️ Arsitektur Sistem

```mermaid
flowchart TD
    U["👤 Browser operator"] -->|"SSH tunnel / HTTPS"| P["🦀 Axum + Rust/WASM panel"]
    P -->|"Same-origin API"| A["🐍 FastAPI + Control Center"]
    A --> DB[("🗄️ SQLite / PostgreSQL")]
    DB <--> W["🎞️ Worker Python + FFmpeg"]
    W --> D[("📁 Data dan artefak")]
    A --> D
    A --> Q["📋 Spool operasi privat"]
    Q <--> H["🛠️ Agen host systemd"]
    H --> C["🐳 Docker Compose"]
    C --> O["🧩 Layanan opsional"]
    A -->|"Diagnosis terbatas"| L["🤖 llama.cpp lokal"]
    N["🔄 n8n opsional"] -->|"Automation token"| A
```

| Lapisan | Teknologi / lokasi |
| --- | --- |
| Frontend produksi | Rust + WebAssembly (web-sys); `apps/panel/ui/` |
| Web server / proxy | Rust Axum; `apps/panel/server/` |
| Control Center | HTML, CSS, JavaScript ringan; `apps/backend/factory/control_ui/` |
| API dan validasi | Python 3.12, FastAPI, Pydantic |
| Database | SQLite untuk Lite; PostgreSQL 16 opsional |
| Media | FFmpeg, FFprobe, Pillow, eSpeak NG |
| Host orchestration | Python manager, agen terbatas, systemd, Docker Compose |
| AI | llama.cpp untuk diagnosis; Ollama opsional untuk naskah |
| Otomasi | n8n Community opsional, API dengan token terbatas |

React, TypeScript dan npm tidak dibutuhkan untuk runtime panel produksi. JavaScript tetap digunakan sebagai bootstrap WASM dan untuk Control Center.

### 🔁 Alur produksi

```mermaid
flowchart LR
    B["Brief / naskah"] --> Q["Draft antre"]
    Q --> S["Review naskah"]
    S --> R["Render video"]
    R --> V["Review video + QC"]
    V --> A["Approval"]
    A --> E["Ekspor / publikasi manual"]
    V -->|"Revisi"| S
```

Pipeline template tidak mengubah brief menjadi riset/naskah AI mendalam. Gunakan naskah yang sudah disusun dan diperiksa faktanya atau mode Ollama lokal opsional. Review tetap diperlukan.

<a id="persyaratan"></a>
## 💻 Persyaratan Sistem

### 🖥️ Profil deployment

| Profil | Database | Worker CPU / RAM | Min. Docker CPU | Min. Docker RAM | Cold root | Data |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 🟢 Mini | SQLite | 1 / 1 GiB | 1 | 2 GiB | 6.0 GiB | 2.0 GiB |
| 🔵 Lite | SQLite | 1 / 2 GiB | 1 | 3 GiB | 6.0 GiB | 2.0 GiB |
| 🔷 Core (kompatibilitas) | PostgreSQL | 2 / 2 GiB | 2 | 4 GiB | 7.0 GiB | 2.0 GiB |
| 🟣 Standard | PostgreSQL | 2 / 2 GiB | 4 | 8 GiB | 10.4 GiB | 2.5 GiB |
| 🤖 Full AI | PostgreSQL | 2 / 2 GiB | 4 | 12 GiB | 21.6 GiB | 5.7 GiB |
| 🧩 Full Components | PostgreSQL | 4 / 4 GiB | 4 | 16 GiB | 22.2 GiB | 6.0 GiB |

Angka dibulatkan ke atas; nilai presisi dihitung saat preflight. Cadangan sudah termasuk, perkiraan model Ollama 2 GiB (dapat berubah). Satu filesystem wajib mencukupi **jumlah root + data**; bila terpisah, kedua gate harus lulus. Lite dan core dapat mencoba AI diagnosis opsional (+1500 MiB image, +512 MiB model, minimal 4 GiB Docker RAM dan 2,5 GiB RAM host tersedia). Untuk semua profil jalankan --check-only dahulu. Lihat [22 — Profiles & Integrations](docs/22-profiles-integrations.md).

> [!WARNING]
> Peak penggunaan disk bisa lebih besar daripada ukuran download OCI, terutama ketika ekstraksi image dan build Rust. Swap tidak menambah kapasitas CPU/RAM fisik. Jangan mengaktifkan seluruh model/layanan berat bersamaan.

### 🌍 Sistem yang ditargetkan

| Platform | Metode |
| --- | --- |
| 🐧 Debian 12/13, Ubuntu, Mint, Kali | Docker Engine + Compose, host agent jika systemd tersedia |
| 🎩 Fedora, Rocky, AlmaLinux, RHEL | Docker yang kompatibel, systemd; perhatikan SELinux |
| 🪟 Windows 10/11 | Docker Desktop Linux containers; WSL2 untuk agen Linux yang didukung |
| 🍎 macOS Intel/Apple Silicon | Docker Desktop, core-only native |
| ☁️ VPS/cloud AMD64/ARM64 | Linux dengan resource, image dan akses administratif sesuai prasyarat |
| 🧪 GitHub Codespaces | Pengembangan, bukan server produksi permanen |

Tidak semua kombinasi OS/provider/arsitektur telah diuji. Container optional dapat memiliki dukungan platform berbeda. Linux rootless Docker, LXC terbatas atau tanpa systemd memerlukan review khusus; jangan paksa installer melewati preflight.

<a id="instalasi"></a>
## 🚀 Instalasi Lengkap

<a id="linux"></a>
### 1️⃣ Linux dan VPS

Masuk ke VPS menggunakan SSH sesuai instruksi provider. Pasang Git, Python 3.10+, sertifikat dan curl.

**Debian, Ubuntu, Kali dan Mint:**

```bash
sudo apt update
sudo apt install -y git ca-certificates curl python3 sudo
```

**Fedora, Rocky, AlmaLinux dan RHEL:**

```bash
sudo dnf install -y git ca-certificates curl python3 sudo
```

Pasang Docker Engine + plugin Compose dari dokumentasi resmi distribusi yang kompatibel:

- [Docker Engine — Debian](https://docs.docker.com/engine/install/debian/)
- [Docker Engine — Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Docker Engine — Fedora](https://docs.docker.com/engine/install/fedora/)
- [Docker Engine — RHEL](https://docs.docker.com/engine/install/rhel/)
- [Docker Compose plugin](https://docs.docker.com/compose/install/linux/)

Gunakan operator Linux **non-root** dengan otorisasi sudo dan Docker. Jika administrator sudah menambahkan operator ke grup Docker, logout/login kembali. Grup Docker setara hak root: jangan memberikannya kepada pengguna web biasa.

```bash
id
cat /etc/os-release
uname -m
nproc
free -h
df -hT / /tmp
findmnt /data || true
docker info --format 'CPU={{.NCPU}} RAM={{.MemTotal}} Root={{.DockerRootDir}}'
docker compose version
docker system df
```

### 2️⃣ Ambil source

```bash
git clone https://github.com/kakrusliandika/TenRusl-AI-Content-Factory.git
cd TenRusl-AI-Content-Factory
git status --short
git log -1 --oneline
```

> [!NOTE]
> Git clone mengambil branch default yang benar-benar dipublikasikan. ZIP v1.3.0 ini tidak otomatis mengubah repository GitHub. Gunakan commit/tag v1.3.0 yang sudah direview setelah tersedia, atau ekstrak ZIP v1.3.0 ke direktori baru. Jangan menganggap tag ada tanpa verifikasi. Jalankan instruksi berikut terhadap source v1.3.0.

Bagi pengguna ZIP, dari direktori hasil ekstraksi:

```bash
sha256sum -c MANIFEST.sha256
```

Manifest mendeteksi kerusakan/perubahan file, bukan tanda tangan autentikasi penerbit. Simpan hash paket dari sumber distribusi tepercaya.

### 3️⃣ Jalankan Smart Installer

**Periksa dulu (read-only):**

```bash
bash install.sh --profile lite --check-only
```

**Instalasi utama:**

```bash
bash install.sh --profile lite
```

Installer mempersiapkan konfigurasi privat, memeriksa kelayakan host, membangun dan menjalankan API/panel/worker, menyiapkan spool dan agen systemd melalui otorisasi sudo lokal, kemudian mencoba setup llama.cpp dan model ringan jika resource mencukupi. Jika AI gagal, pertahankan core dan periksa diagnosis. Proses memerlukan jaringan untuk image, dependensi dan model.

```bash
python3 scripts/manage.py status
curl -fsS http://127.0.0.1:8000/healthz
python3 scripts/manage.py credentials
```

Perintah terakhir mencetak password **bootstrap** — lihat hanya pada terminal privat, jangan bagikan screenshot/log. Setelah rotasi di panel, password bootstrap tidak lagi berlaku.

### 4️⃣ Opsi installer

| Perintah | Keterangan |
| --- | --- |
| `bash install.sh --profile mini` | SQLite, core ringan + agen; tanpa AI otomatis |
| `bash install.sh --profile lite` | Core + percobaan setup agen dan AI lokal |
| `bash install.sh --profile lite --check-only` | Preflight tanpa membuat config |
| `bash install.sh --profile lite --prepare-only` | Buat config/rahasia, tanpa start |
| `bash install.sh --profile lite --skip-ai` | Core + agen, tanpa AI |
| `bash install.sh --profile lite --skip-host-agent --skip-ai` | Core-only |
| `bash install.sh --profile lite --n8n` | Opt-in n8n pada instalasi baru |
| `bash install.sh --profile lite --port 8001` | Port panel berbeda pada instalasi baru |
| `bash install.sh --profile core` | Profil PostgreSQL |
| `bash install.sh --profile standard` | PostgreSQL + n8n + AI diagnosis lokal |
| `bash install.sh --profile full-ai --check-only` | Audit kumulatif AI dan resource, tanpa perubahan |
| `bash install.sh --profile full-ai` | Semua target AI terkelola, setelah prasyarat terpenuhi |
| `bash install.sh --profile full-components --check-only` | Audit seluruh target terkelola |
| `bash install.sh --profile full-components` | Maksimal komponen terkelola + model/media/riset yang didukung |
| `bash install.sh --profile full-components --allow-partial` | Skip prasyarat yang belum disiapkan, tetap wajib lulus gate kapasitas profil penuh |

Alias `--profile "full ai"`, `--profile "full komponen"`, `--profile full ai` dan `--profile full komponen` didukung. Gunakan bentuk hyphen untuk skrip/CI. Full tidak berarti akun OAuth, ComfyUI, Postiz, atau semua adapter pipeline otomatis berfungsi. Lihat daftar manual pada preflight.

Konfigurasi `.env` yang sudah ada dipertahankan; flag mode/profil/port tidak menimpa konfigurasi lama secara diam-diam. Jangan migrasikan SQLite ke PostgreSQL dengan hanya mengganti satu variabel.

<a id="desktop"></a>
### 🪟 Windows dan 🍎 macOS

Pasang [Docker Desktop](https://docs.docker.com/desktop/), Git dan Python. Docker harus berjalan dengan dukungan Linux containers. Tinjau lisensi Docker Desktop untuk organisasi Anda.

**Windows PowerShell (core-only):**

```powershell
git clone https://github.com/kakrusliandika/TenRusl-AI-Content-Factory.git
cd TenRusl-AI-Content-Factory
.\install.ps1 --profile lite --skip-host-agent --skip-ai --check-only
.\install.ps1 --profile lite --skip-host-agent --skip-ai
py -3 scripts/manage.py credentials
```

**macOS (core-only):**

```bash
bash install.sh --profile lite --skip-host-agent --skip-ai --check-only
bash install.sh --profile lite --skip-host-agent --skip-ai
python3 scripts/manage.py credentials
```

Mode core-only tidak menjalankan instalasi komponen via agen systemd. Untuk Windows, WSL2 Linux dengan systemd dan Docker lokal kompatibel adalah target yang lebih sesuai untuk Control Center penuh; verifikasi konteks Docker terlebih dahulu.

<a id="instabox"></a>
### ☁️ Deployment Instabox Debian 13

Contoh host yang pernah digunakan pada versi sebelumnya: AMD EPYC, 4 CPU terdeteksi oleh host, Docker melaporkan 2 CPU, RAM 7.8 GiB, swap 4 GiB, root 16G dan mount `/data` 20G. Angka ruang kosong berubah setelah image/model diunduh. Periksa ulang, jangan menganggap hasil audit lama masih berlaku.

Untuk **instalasi baru dengan mount /data**, siapkan direktori proyek menggunakan operator:

```bash
findmnt /data
sudo mkdir -p /data/projects
sudo chown "$(id -u):$(id -g)" /data/projects
cd /data/projects
# Clone commit v1.3.0 yang telah dipublikasikan, atau ekstrak ZIP source v1.3.0 di sini.
```

Masuk ke direktori source yang baru, lalu:

```bash
bash install.sh --profile lite --prepare-only
bash scripts/prepare-instabox.sh
```

Buka `.env` secara privat dan atur:

```dotenv
FACTORY_INSTABOX_BIND=true
FACTORY_MODELS_DIR=/data/tenrusl-factory/models
WORKER_CPUS=1
WORKER_MEMORY=2048m
FFMPEG_THREADS=1
MAX_QUEUED_JOBS=5
```

Lanjutkan hanya jika bind mount fresh, permission benar, dan root tersedia memadai:

```bash
bash install.sh --profile lite --check-only
bash install.sh --profile lite
```

Data runtime dan model dapat disimpan di `/data`; image Docker/containerd tetap menggunakan storage daemon yang berlaku. `/data` kosong tidak otomatis mengatasi root penuh. Bila root hanya memiliki 3.7 GiB, tahan cold build sampai ruang mencukupi. Jangan menghapus `/var/lib/containerd` atau memindahkannya dengan symlink sembarangan.

Skrip prepare tidak mengubah ownership direktori lama, tidak memigrasikan volume yang sudah ada, dan tidak menghapus proyek/data. Deployment yang sudah berjalan memerlukan prosedur upgrade terpisah.

<a id="akses"></a>
### 🔑 Akses web panel

| Layanan | Port loopback VPS | Port contoh laptop via SSH |
| --- | --- | --- |
| TenRusl panel | 8000 | 18001 |
| n8n (opsional) | 5678 | 15678 |
| 9Router (opsional) | 20128 | 20128 |
| FreeLLMAPI (opsional) | 3001 | 13001 |
| llama.cpp asisten | Internal network saja | Tidak dipublikasikan |
| FastAPI / database | Internal network saja | Tidak dipublikasikan |

Di **laptop lokal**, bukan di terminal VPS, jalankan tunnel panel (ganti username/host):

```bash
ssh -fN -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 \
  -L 127.0.0.1:18001:127.0.0.1:8000 USER@VPS
```

Jika sudah memiliki alias SSH `tenrusl-instabox`, gunakan alias tersebut sebagai pengganti USER@VPS, dengan port provider yang dikonfigurasi.

Untuk layanan tambahan, apabila telah aktif dan port laptop belum digunakan:

```bash
ssh -fN -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 \
  -L 127.0.0.1:15678:127.0.0.1:5678 \
  -L 127.0.0.1:20128:127.0.0.1:20128 \
  -L 127.0.0.1:13001:127.0.0.1:3001 USER@VPS
```

```bash
curl -fsS http://127.0.0.1:18001/healthz
ss -ltnp 'sport = :18001'
```

Buka **http://127.0.0.1:18001/** pada browser laptop. Setelah login, kunjungi **http://127.0.0.1:18001/api/control/ui**.

`ssh -N` yang tidak mengeluarkan prompt adalah normal ketika tunnel foreground aktif; `-fN` berjalan di background. Jangan membuat tunnel kedua jika port sudah digunakan. Verifikasi host key SSH melalui sumber provider.

<a id="https"></a>
### 🌐 Deployment HTTPS dengan domain

Untuk instalasi baru setelah DNS, firewall dan Caddy direview:

```bash
bash install.sh --profile lite --mode vps --domain example.com
```

Ganti domain contoh dengan milik Anda. Mode ini mengaktifkan overlay Caddy dan cookie secure. Jangan membuka n8n, gateway, database, API atau AI ke internet. Admin panel juga harus dibatasi aksesnya, misalnya melalui VPN atau SSH. Review [deployment VPS](docs/03-vps-deployment.md) sebelum public ingress.

<a id="panel"></a>
## 🎨 Panduan Web Panel

| Menu | Fungsi |
| --- | --- |
| 🏠 Ringkasan | Proyek, status sistem dan navigasi |
| ➕ Proyek baru | Judul, brief, sumber, bahasa, prompt dan mode |
| 📋 Antrean proyek | Pantau job dan progress worker |
| ✅ Pusat review | Edit naskah, render, revisi dan approval |
| 📤 Publikasi | Ekspor serta catat publikasi |
| 🖥️ Sistem & worker | Resource, status dan heartbeat |
| 🧾 Log aktivitas | Catatan perubahan dan error |
| 📖 Panduan | Instruksi penggunaan/instalasi |
| 🔌 Integrasi & monitoring | Probe dan ketersediaan runtime |
| 🧩 App Manager | Instalasi/lifecycle komponen yang tersedia |
| 🕓 Riwayat operasi | Status, log dan diagnosis agen |
| 💾 Backup | Snapshot, jadwal, download dan restore |
| 🔐 Keamanan akun | Ganti password dan sesi |

Control Center: `/api/control/ui`; bagian `#apps`, `#profiles`, `#connections`, `#operations`, `#backup`, `#security`. Halaman produksi dibangun dari Rust/WASM. Tampilan responsif perlu diverifikasi pada browser perangkat target; tidak ada klaim lulus visual E2E v1.3.0.

### 🖱️ Instalasi melalui klik

1. Login sebagai admin dan buka **App Manager**.
2. Pastikan agen host online dan Docker ready.
3. Pilih komponen yang didukung, lihat resource, klik **Instal**.
4. Modal menampilkan estimasi kumulatif sebelum tombol Jalankan diaktifkan. Jika HOLD, perbaiki resource atau prasyarat. Setelah submit terlihat status, tahap, log dan ID.
5. Tunggu terminal state. Modal dapat ditutup tanpa membatalkan operasi.
6. Jika error, lihat diagnosis standar atau AI lokal bila tersedia.
7. Gunakan **Lanjut pantau** atau **Riwayat** jika status terputus; jangan langsung mengulang POST.
8. Setelah installed, lanjutkan konfigurasi akun/key/model dan uji fungsi aktual.

Progres adalah tahapan operasi yang diketahui, bukan persentase byte download real-time. Raw Docker log yang bisa memuat rahasia tidak disalin ke modal.

<a id="integrasi"></a>
## 🧩 App Manager dan Integrasi

**Keterangan:** ✅ tersedia di core · 🟢 lifecycle melalui agen · 🟡 instalasi parsial/manual atau monitor-only · ⚪ belum ada adapter fungsional.

### 🤖 AI dan otomasi

| Komponen | Status v1.3.0 | Lingkup |
| --- | --- | --- |
| llama.cpp | 🟢 | AI diagnosis lokal, model kecil pinned |
| Ollama | 🟢 | Lifecycle setelah image/model direview; download model manual; mode naskah lokal |
| n8n | 🟢 | Lifecycle + API key, baca workflow, impor starter inactive; credential Factory dipasang di n8n |
| MCP stdio / Factory CLI | ✅ | Bridge lokal dengan token scope automation; health, status, draft dengan konfirmasi |
| Skill Automation | ✅ | Instruksi lokal dan workflow review, tanpa eksekusi shell |
| 9Router | 🟢 / 🟡 | Lifecycle, token monitor; tidak digunakan untuk inferensi Factory |
| FreeLLMAPI | 🟢 / 🟡 | Lifecycle, token monitor; tidak digunakan untuk inferensi Factory |
| Pydantic AI | 🟡 | Extended pack, belum agent pipeline penuh |
| Free Token Policy | ✅ | Local-only generation; bukan pelacak billing/kuota cloud |

### 📦 Budget instalasi opsional

Angka berikut berasal dari katalog agen, bukan ukuran download atau hasil benchmark. Budget disk dipakai bersama cadangan filesystem, dan RAM adalah perkiraan per komponen.

| Komponen | Budget disk (MiB) | Budget RAM (MiB) |
| --- | ---: | ---: |
| FreeLLMAPI | 500 | 512 |
| 9Router | 700 | 768 |
| SearXNG | 600 | 512 |
| n8n | 1900 | 1024 |
| llama.cpp | 1500 | 1536 |
| Ollama | 7500 | 3072 |

Model llama.cpp memiliki budget disk tersendiri. Untuk server kecil prioritaskan core, kemudian layanan yang benar-benar digunakan. **Jangan menjumlahkan angka ini lalu menganggap semua layanan pasti berjalan bersamaan.**

### 🎙️ Multimedia dan riset

| Komponen | Status | Lingkup |
| --- | --- | --- |
| FFmpeg / FFprobe | ✅ | Render dan pemeriksaan media |
| Pillow / eSpeak NG | ✅ | Visual template dan TTS dasar |
| libass | 🟡 | Probe filter subtitle; uji runtime |
| Piper | 🟡 | Download model terverifikasi; runtime dan pipeline perlu integrasi |
| Faster Whisper | 🟡 | Download model, paket runtime terpisah; uji ASR diperlukan |
| Silero VAD | 🟡 | Probe runtime terkait; belum inferensi VAD mandiri terverifikasi |
| OpenCV / pysubs2 | 🟡 | Extended pack; belum pipeline penuh |
| Trafilatura / RSS | 🟡 | Extended pack; belum crawler/riset otomatis |
| SearXNG | 🟢 | Lifecycle dan probe; uji pencarian dan upstream terpisah |
| Stock media | ⚪ | Pemilihan media dan hak pakai manual |
| Voicebox / ComfyUI | ⚪ | Belum ada adapter instalasi otomatis; kaji CPU/GPU dan lisensi |

### ☁️ Penyimpanan, publikasi dan layanan tambahan

| Komponen | Status | Lingkup |
| --- | --- | --- |
| Rclone | 🟡 | Deteksi executable; setup host manual |
| Google Drive / Cloudflare R2 | ⚪ | Belum ada sinkronisasi fungsional |
| Cloudflare Workers | ⚪ | Memerlukan adapter dan deployment terpisah |
| YouTube | 🟡 | Ekspor manual dan private upload CLI opsional |
| Facebook / Instagram / Threads / TikTok / SnackVideo | 🟡 | Ekspor manual; tidak ada auto-upload |
| Postiz / Redis / noVNC | ⚪ | Belum ada adapter instalasi otomatis |
| Analytics | ⚪ | Belum menarik statistik platform secara otomatis |

Katalog monitoring juga mencatat komponen eksternal/host yang belum terpasang. `REACHABLE` hanya menyatakan endpoint merespons HTTP 2xx; `AUTH_REQUIRED` menunjukkan endpoint membutuhkan autentikasi; `AVAILABLE` dapat sekadar berarti executable/modul terdeteksi. Tidak membuktikan integrasi pipeline, lisensi, free quota atau keberhasilan inferensi.

**Extended pack:** [requirements.extended.lock.example](requirements.extended.lock.example) adalah template. Operator harus menyusun lock lengkap, kompatibel dan ber-hash sebagai `requirements.extended.lock` sebelum build lewat agen. Image hasil build terpisah dan tidak otomatis mengganti worker/API produksi. Jangan menjalankan pip install sembarangan pada container aktif.

<a id="ai"></a>
## 🤖 AI Lokal dan Free-only Policy

| Mode | Kegunaan | Syarat |
| --- | --- | --- |
| Template offline | Draft sederhana dan render tipografi | Core, tanpa LLM |
| Naskah sendiri | Gunakan teks kreator | Core |
| Ollama lokal | Draft/naskah AI opsional | Model lokal kompatibel, operator setup |
| llama.cpp troubleshooting | Diagnosis operasi instalasi | Agent + image dan model ringan, resource gate |
| 9Router / FreeLLMAPI | Monitoring endpoint | Akses/gateway account; tidak ada prompt dari Factory |

Smart Installer menargetkan model **Qwen2.5-0.5B-Instruct GGUF Q4_K_M** sekitar 491 MB melalui llama.cpp CPU. Model revision dan SHA256 dipin dalam installer/guide. Tidak memerlukan API key dan tidak memiliki port publik. Model besar Qwen 1.5B yang tersedia sebagai pilihan download bukan default asisten dan tidak otomatis menggantikannya.

Asisten menerima kategori error, ID komponen yang diizinkan, aksi dan angka resource terbatas. Tidak menerima log mentah, credentials atau shell. Hasil model bersifat saran: tidak dapat menjalankan perintah, mengubah konfigurasi sendiri atau menggunakan sudo.

- `RULE_BASED`: diagnosis standar tersedia, tanpa model.
- `LOCAL_READY`: endpoint model melaporkan health.
- `LOCAL_AI`: inferensi diagnosis berhasil dikembalikan; bukan jaminan kebenaran jawaban.

Jika resource rendah, instalasi model ditahan. Gunakan core dengan rekomendasi standar; tidak ada fallback AI cloud. Lihat [Smart Installer](docs/20-smart-installer.md) dan [AI workflow](docs/07-ai-workflows.md).

<a id="konfigurasi"></a>
## ⚙️ Environment dan Storage

Konfigurasi dibuat otomatis dari [`.env.example`](.env.example). Jangan commit `.env`, `monitor.env`, model, snapshot, spool, token, atau log sensitif.

| Variabel | Fungsi / contoh Lite |
| --- | --- |
| `ADMIN_USER`, `ADMIN_PASSWORD` | Admin dan password bootstrap (dibuat installer) |
| `AUTOMATION_TOKEN` | Token terbatas untuk n8n/API |
| `FACTORY_PROFILE` | `lite` |
| `FACTORY_DB` | `sqlite` |
| `FACTORY_DEPLOYMENT` | `local` atau `vps` |
| `LOCAL_PORT` | `8000` |
| `FACTORY_DOMAIN`, `COOKIE_SECURE` | Domain dan secure cookie sesuai mode |
| `WORKER_CPUS`, `WORKER_MEMORY` | `1` dan `2048m` untuk Lite |
| `FFMPEG_THREADS` | `1` untuk Lite |
| `MAX_QUEUED_JOBS` | `30` default; `5` untuk VPS terbatas |
| `TTS_MODE` | `auto` |
| `FACTORY_N8N`, `N8N_PORT` | Opt-in n8n dan port |
| `FACTORY_9ROUTER`, `FACTORY_FREELLMAPI` | Flag gateway opsional |
| `FACTORY_OLLAMA`, `OLLAMA_IMAGE`, `OLLAMA_MODEL` | Model lokal opsional |
| `FACTORY_LLAMA`, `FACTORY_SEARXNG` | Layanan opsional dari agen |
| `FACTORY_INSTABOX_BIND`, `FACTORY_MODELS_DIR` | Storage bind fresh / lokasi model |
| `DB_PASSWORD`, `N8N_ENCRYPTION_KEY` | Rahasia service, digenerate installer |
| `ROUTER_IMAGE`, `FREELLMAPI_IMAGE`, `SEARXNG_IMAGE` | Referensi image hasil review/agen |

`monitor.env` menerima `MONITOR_<SERVICE>_URL`, `MONITOR_<SERVICE>_DASHBOARD` dan token jika diperlukan. Hanya operator tepercaya boleh mengubah URL. Jangan gunakan URL berisi password atau query token. Gunakan fitur konfigurasi gateway di panel untuk menyimpan token monitoring secara privat.

Storage core menggunakan volume `factory_data` di mount `/data` container. Model berada di direktori yang dipilih operator. Setiap service eksternal memiliki volume tersendiri. Cek `df -h` pada filesystem yang tepat dan `docker system df` sebelum build. Cadangan resource agen bukan quota filesystem yang keras.

<a id="otomasi"></a>
## 🔄 n8n dan API

### 🧰 Workflow starter

| File | Fungsi |
| --- | --- |
| [01-manual-draft.json](workflows/n8n/01-manual-draft.json) | Buat satu draft melalui trigger manual |
| [02-schedule-draft.json](workflows/n8n/02-schedule-draft.json) | Draft harian, inactive secara default, idempotency key |
| [03-health-check.json](workflows/n8n/03-health-check.json) | Cek health FastAPI |

1. Instal/start n8n, buat akun owner melalui dashboard privat.
2. Di Control Center → Koneksi & otomasi, klik Konfigurasi API n8n dan masukkan API key n8n (bukan AUTOMATION_TOKEN Factory). Uji koneksi, lihat daftar workflow, lalu impor starter inactive satu per satu; login n8n langsung jika ingin mengatur credential. Alternatif: impor file JSON lokal.
3. Buat Generic Credential → Header Auth: nama `Authorization`, nilai `Bearer <AUTOMATION_TOKEN>` dari config privat. Jangan commit token ke JSON atau menempelkannya ke chat.
4. Pilih credential pada node HTTP Request; arahkan ke `http://api:8000/api/jobs` dari jaringan Compose.
5. Uji workflow health dulu, kemudian satu manual draft dengan brief asli.
6. Aktifkan schedule hanya setelah verifikasi, dan pertahankan approval manusia.

### 🧠 MCP, skill dan CLI

```bash
python3 scripts/factory_cli.py health
python3 scripts/factory_cli.py --port 18001 health
python3 scripts/factory_mcp.py
```

Gunakan `FACTORY_CLI_PORT` dan `FACTORY_AUTOMATION_TOKEN` di secret manager client atau input privat di shell. MCP kompatibel dengan handshake protokol 2025-11-25; tidak mengklaim dukungan semua client/protokol terbaru. Lihat [skill](skills/custom/factory-automation/SKILL.md) dan [kontrak integrasi](docs/22-profiles-integrations.md). Tidak ada tool approval/publish atau shell host.

### 🔌 API utama

| Method | Endpoint | Keterangan |
| --- | --- | --- |
| GET | `/healthz` | Health layanan |
| POST | `/api/login` | Login admin |
| GET | `/api/openapi` | Schema API sesuai autentikasi |
| POST | `/api/jobs` | Buat job |
| GET | `/api/jobs` | Daftar proyek admin |
| GET | `/api/automation/jobs/{id}` | Status job dengan scope automation |
| PUT | `/api/jobs/{id}/script` | Edit naskah |
| POST | `/api/jobs/{id}/render` | Antre render |
| POST | `/api/jobs/{id}/approve` | Approval video |
| GET | `/api/jobs/{id}/export/{platform}` | Ekspor yang telah diapprove |
| GET | `/api/system`, `/api/monitor`, `/api/logs` | Monitoring admin |
| POST | `/api/control/operations` | Antre aksi komponen admin |
| GET | `/api/control/operations/{id}` | Status operasi |
| GET | `/api/control/profiles` | Estimasi profil berdasarkan heartbeat agen |
| POST | `/api/control/selection-plan` | Preflight pilihan komponen tanpa side effect |
| GET | `/api/control/connections` | Probe dan workflow n8n, tanpa data node/secret |
| PUT | `/api/control/gateway/{key}` | Simpan/hapus token internal |
| POST | `/api/control/n8n/starter` | Impor starter inactive dengan konfirmasi |
| POST | `/api/control/operations/{id}/diagnose` | Diagnosis |
| POST | `/api/control/backups`, `/api/control/restore` | Snapshot dan restore |
| POST | `/api/control/password` | Rotasi password |

Automation token hanya untuk endpoint yang diizinkan, bukan akses admin atau persetujuan publikasi. Mutation berbasis sesi admin memerlukan proteksi CSRF. Gunakan schema dan panel untuk payload sebenarnya.

<a id="publikasi"></a>
## 🎥 Produksi dan Publikasi

1. Buat proyek dengan judul, bahasa dan materi asli.
2. Tunggu draft, periksa sumber dan edit naskah.
3. Setujui naskah untuk rendering; worker membuat video dan subtitle.
4. Preview video vertikal/landscape, periksa suara, subtitle, fakta, QC dan hak aset.
5. Approve video; pilih platform ekspor ketika jadwal due.
6. Download paket ZIP, periksa kembali, upload melalui aplikasi resmi, lalu catat ID atau URL publikasi.

| Platform | Target |
| --- | --- |
| YouTube | Landscape / Shorts vertikal |
| TikTok | Video vertikal |
| Facebook | Video/Reels |
| Instagram | Reels |
| Threads | Video |
| SnackVideo | Video vertikal |

Format video dan paket ekspor tidak menjamin semua aturan platform terpenuhi. YouTube private upload CLI memerlukan OAuth resmi, video approved dan konfirmasi eksplisit. Tidak diuji memakai akun nyata. Provider lain tetap manual export. Lihat [panduan publikasi](docs/08-publishing.md).

<a id="backup"></a>
## 💾 Backup, Restore dan Keamanan Akun

### 🗄️ Dua jenis backup

| | Backup Control Center | Backup CLI |
| --- | --- | --- |
| Format | SQL + JSON snapshot logis | ZIP berisi data.tar dan dump PostgreSQL bila relevan |
| Database | SQLite | SQLite atau PostgreSQL yang sesuai |
| Media/artefak | Tidak | Data volume core |
| Kredensial/konfigurasi | Tidak mencakup auth/settings/sesi dan config host | Data volume dapat sensitif; .env host terpisah |
| Jadwal | Manual atau otomatis (6/12/24/48/168 jam) | Manual, dengan downtime core |
| Restore | Snapshot lokal terpercaya melalui panel | Instalasi fresh dengan volume kosong |
| Volume lain, model eksternal | Tidak | Tidak; backup terpisah |

Control Center → Backup → **Backup sekarang** → download SQL/JSON. Snapshot mencakup tabel jobs, events dan publications, dengan batas 32 MiB per format. Default jadwal 24 jam; tujuh snapshot otomatis terakhir dipertahankan. Snapshot manual/pre-restore bukan ikut rotasi tujuh otomatis. Restore dari snapshot lokal tervalidasi, memblokir job draft/render aktif serta publikasi berstatus UPLOADING, membuat snapshot pre-restore, dan menggunakan JSON kanonis yang diverifikasi — bukan menjalankan SQL upload arbitrary. Simpan backup terenkripsi di lokasi lain.

**CLI (maintenance terencana):**

```bash
python3 scripts/manage.py backup --output /path/to/private/factory-backup.zip
```

Ganti path dengan lokasi privat yang tersedia. CLI menghentikan core sementara. Untuk restore **hanya** ke deployment fresh dengan tipe DB sama dan data kosong, setelah memverifikasi backup terpercaya:

```bash
python3 scripts/manage.py restore /path/to/private/factory-backup.zip --confirm-fresh
```

Jangan menjalankan restore terhadap volume aktif. Cadangkan .env, monitor.env, volume n8n/gateway, model dan konfigurasi host secara terpisah. Uji disaster recovery pada environment terisolasi.

### 🔐 Ganti password admin

Buka Control Center → Keamanan. Masukkan password aktif dan password baru minimal 16 karakter. Setelah sukses seluruh sesi dicabut; login kembali dengan password baru. Password bootstrap file .env bukan mekanisme reset password setelah rotasi. Gunakan password manager; jangan menampilkan rahasia ke log/chat.

<a id="keamanan"></a>
## 🛡️ Keamanan dan Operasional

| Area | Mekanisme / rekomendasi |
| --- | --- |
| Ingress | Port loopback, SSH tunnel atau HTTPS yang direview |
| Auth | Session admin dan CSRF, pembatasan token otomasi |
| Password | Hash PBKDF2-HMAC-SHA256 dengan salt, 600.000 iterasi untuk rotasi |
| Container core | UID/GID 10001 pada backend, drop capabilities, no-new-privileges, read-only root |
| Host agent | Allowlist service/action, argv tanpa shell, spool privat; hak Docker tetap privileged |
| Queue | Status sebelum unlink, validasi request, batas pending, tidak replay membabi buta |
| Supply chain | Image/model pinned bila disediakan; audit digest, dependency dan lisensi |
| Artefak | SHA256 dan pemeriksaan ulang sebelum konsumsi; bukan signed attestation |
| Data | Direktori privat, backup terpisah/off-site, restore teruji |
| Resource | Gate storage/RAM, batas worker, log rotation; bukan hard storage quota |

Rekomendasi penting:

- 📌 Jangan pasang Docker socket ke API atau membuka docker TCP socket tanpa proteksi.
- 📌 Jangan chmod 777 spool, project atau direktori database.
- 📌 Jangan expose gateway atau dashboard secara publik hanya untuk mengatasi tunnel.
- 📌 Rotasi password/token yang pernah tersebar; verifikasi config runtime tanpa mencetak nilainya.
- 📌 Review vulnerability image/dependency dengan Trivy/pip-audit dan secret scanning seperti Gitleaks pada CI yang Anda kelola; status katalog bukan bukti audit lulus.
- 📌 Jangan gunakan free tier eksternal tanpa review quota/terms; tidak ada jaminan seluruh layanan pihak ketiga gratis.
- 📌 Agent AI tidak melakukan perbaikan otomatis arbitrer; operator tetap memvalidasi rekomendasi.

<a id="manajemen"></a>
## 🖥️ Service Management

Jalankan dari direktori repository versi yang sama. Manager memilih overlay Compose berdasarkan .env dan konfigurasi lokal yang dikenal.

| Perintah | Kegunaan |
| --- | --- |
| `python3 scripts/manage.py status` | Status container |
| `python3 scripts/manage.py doctor` | Validasi config dan runtime FFmpeg |
| `python3 scripts/manage.py logs` | Ikuti log (Ctrl+C keluar dari viewer) |
| `python3 scripts/manage.py start` | Build/start layanan yang diaktifkan |
| `python3 scripts/manage.py stop` | Stop container, pertahankan data |
| `python3 scripts/manage.py credentials` | Lihat password bootstrap privat |
| `python3 scripts/manage.py gateway-secrets` | Buat rahasia gateway yang belum ada |
| `python3 scripts/manage.py gc` | Tinjau artefak orphan (dry-run default) |
| `python3 scripts/manage.py gc --apply` | Bersihkan orphan dalam maintenance, setelah review |

```bash
sudo systemctl status tenrusl-control-agent.service --no-pager
sudo journalctl -u tenrusl-control-agent.service -n 60 --no-pager
docker stats --no-stream
docker system df
df -h / /tmp
```

Agen host dan manager merupakan lifecycle terpisah. `stop` container tidak otomatis menonaktifkan service systemd agen. Untuk maintenance, pastikan operasi kosong kemudian hentikan agen secara eksplisit. Sanitasi output sebelum dibagikan.

<a id="troubleshooting"></a>
## 🔧 Troubleshooting

| Masalah | Solusi / diagnosis |
| --- | --- |
| Docker daemon tidak terhubung | Pastikan berada di VPS yang benar; cek `docker info`, status Docker dan permission operator |
| Root storage hampir penuh | Cek `df -h`, `docker system df`, disk daemon; tahan build/pull jika gate gagal |
| AI HOLD / OFFLINE | Cek RAM tersedia, image/model, agent dan log; gunakan diagnosis rule-based sementara |
| Port already in use | Periksa `ss -ltnp` di mesin yang benar sebelum membuat tunnel baru |
| Connection refused | Uji port asli di VPS, lalu port tunnel pada laptop; jangan tertukar |
| HTTP 307 gateway | Redirect dashboard dapat normal; cek endpoint health/model yang benar |
| HTTP 401/403 gateway | Konfigurasikan akun/token monitor; bukan indikasi otomatis service mati |
| Operasi tidak ditemukan | Buka Riwayat/Lanjut pantau, periksa spool/agent dan kondisi container; jangan submit ganda |
| n8n Task Broker port bentrok | Jalankan workflow dari dashboard; cek instance n8n, jangan mematikan broker aktif sembarangan |
| Runtime NOT_AVAILABLE | Deteksi dari container API/worker atau host sesuai komponen; instal host tidak otomatis terlihat di container |
| Fontconfig cache tidak writable | Review direktori cache build/runtime dan UID; jangan membuka permission seluruh fs |
| Health OK, render gagal | Periksa worker heartbeat, job state, FFmpeg, disk, file artefak dan QC |
| Panel lama setelah upgrade | Pastikan backend, worker, agen dan image Rust/WASM semua versi sama |
| Password bootstrap ditolak | Bila sudah rotasi, gunakan password baru; jangan cetak ulang password ke chat |

### 🧯 Khusus operasi RC.2 yang hilang

RC.3 (dipertahankan v1.3.0) mengatasi kemungkinan mismatch UID/GID file request, penghapusan request tanpa status, serta race API ketika status dipindahkan. Request tidak berisi secret; izin baca file diperbaiki di dalam spool yang tetap privat. Request lama yang telah hilang tidak otomatis muncul kembali.

```bash
docker ps -a --filter label=com.docker.compose.project=tenrusl-factory
sudo systemctl status tenrusl-control-agent.service --no-pager
sudo stat -c '%a %u:%g %n' control-spool control-spool/requests control-spool/status
sudo journalctl -u tenrusl-control-agent.service -n 30 --no-pager
```

Verifikasi service nyata sebelum mencoba instalasi lagi. Lihat [panduan antrean v1.3.0](docs/21-flat-vector-and-queue.md).

<a id="upgrade"></a>
## 📦 Upgrade dan Uninstall

### 🔄 Upgrade aman

1. Pastikan antrean produksi dan operasi agen kosong.
2. Tinjau commit/ZIP release, periksa kapasitas dan manifest.
3. Simpan backup terverifikasi config, database/media, model dan volume service.
4. Stage source release baru di direktori terpisah; review overlay lama, schema dan image tag.
5. Stop agen saat maintenance, build image v1.3.0 dan uji isolated staging; jangan menggunakan WASM atau extended image versi lama.
6. Migrasikan dengan rencana yang direview; start core dan agen dari source yang sama.
7. Uji login, health, antrean, render, backup/restore dan fungsi opsional.
8. Siapkan rollback; jangan overwrite live project tanpa rencana.

Manager menyediakan `python3 scripts/manage.py upgrade` untuk backup core dan rebuild source yang sudah distage. Itu bukan mekanisme auto-fetch/migrasi lintas versi. Tinjau [panduan upgrade](docs/19-control-center-upgrade.md) dan [maintenance](docs/10-maintenance.md).

### 🗑️ Uninstall

Dalam maintenance setelah memeriksa antrean dan backup:

```bash
sudo systemctl stop tenrusl-control-agent.service
python3 scripts/manage.py uninstall
```

Hanya jalankan perintah systemd jika agen terpasang. Manager menghapus container/network project, tetapi **mempertahankan volume**. Uninstall tidak otomatis menghapus systemd unit, model, config, direktori host atau data eksternal. Penghapusan permanen data harus menjadi tindakan terpisah dengan scope eksplisit.

<a id="pengujian"></a>
## 🧪 Development dan Validasi

### 🐍 Backend tests (lingkungan terisolasi)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip check
PYTHONPATH=apps/backend python -m unittest discover -s tests -v
```

Sediakan FFmpeg, FFprobe, font DejaVu dan eSpeak NG bila diperlukan. Jangan gunakan production DB untuk tes. PostgreSQL membutuhkan database test kosong yang boleh dibersihkan, sesuai [docs/18-testing.md](docs/18-testing.md).

### 🦀 Rust/WASM dan browser

Toolchain pin dan wasm-bindgen ditetapkan oleh Dockerfile/build script. Bangun dari source:

```bash
bash scripts/build-panel.sh
node --check apps/backend/factory/control_ui/control.js
node --test tests/test_operation_state.mjs
```

Node hanya diperlukan untuk pengujian JS, bukan runtime panel. Setelah dependency browser dan Chromium yang kompatibel tersedia, ikuti [panduan test](docs/18-testing.md) dan jalankan `python tests/browser_smoke.py` serta `python tests/browser_control.py` di workspace test.

### 📋 Status validasi source v1.3.0

| Pemeriksaan | Hasil baseline |
| --- | --- |
| Python compileall | ✅ Lulus |
| Python unittest | ✅ 41 tes lulus; 1 tes matrix Compose aktual dilewati karena Docker CLI tidak tersedia |
| Node state-machine | ✅ 4 tes lulus |
| Syntax Bash dan JavaScript | ✅ Lulus |
| HTML IDs/asset dan SVG | ✅ Pemeriksaan statis lulus |
| Rust/WASM dan Axum build | ⏳ Belum dijalankan pada workspace audit |
| Chromium E2E | ⏳ Terblokir karena binary browser tidak tersedia |
| Docker build/pull/up, systemd, model nyata | ⏳ Belum diuji pada v1.3.0 |
| PostgreSQL, lintas OS dan load | ⏳ Belum diuji |

Data validasi berasal dari [VALIDATION.txt](VALIDATION.txt), tanggal 21 Desember 2026. Pengujian n8n API dan MCP menggunakan mock/offline contract; tidak mengklaim akun atau inference live.

### ✅ Checklist sebelum production

- [ ] Verifikasi source, image digest, dependency, license dan secrets.
- [ ] Build dan health semua service pada host target.
- [ ] Uji autentikasi, CSRF, port ingress dan policy free-only.
- [ ] Uji mode template dan AI secara terpisah.
- [ ] Uji antrean sukses/gagal, restart, interruption dan resume modal.
- [ ] Uji kualitas media dan approval hingga ekspor.
- [ ] Uji backup/restore SQL/JSON dan full data terisolasi.
- [ ] Uji desktop/tablet/mobile, tema, aksesibilitas dan fokus modal.
- [ ] Uji resource/load, disk pressure, recovery setelah reboot.
- [ ] Review izin publikasi dan kuota provider sebelum akun nyata terhubung.

<a id="struktur"></a>
## 📁 Struktur Repository

```text
TenRusl-AI-Content-Factory/
├── apps/
│   ├── backend/factory/        # FastAPI, auth, DB, pipeline, worker, monitor
│   │   ├── control_ui/         # App Manager dan antarmuka flat vector
│   │   ├── guides/             # Panduan yang disajikan panel
│   │   └── control_*.py        # API operasi, diagnosis dan AI
│   └── panel/
│       ├── ui/                 # Rust + WebAssembly
│       ├── server/             # Axum web server
│       └── Dockerfile
├── deploy/                    # Compose overlays, Caddy dan Instabox bind
├── docs/                      # Instalasi OS/VPS/cloud, security, testing
├── scripts/                   # Manager, bootstrap, agent, model downloader
├── workflows/n8n/             # Tiga starter workflow
├── prompts/                   # Contoh prompt
├── skills/                    # Katalog/panduan skill
├── tests/                     # Backend, JS, browser smoke
├── .github/workflows/         # CI
├── .env.example
├── compose.yml
├── Dockerfile
├── Dockerfile.control-tools
├── requirements.lock
├── requirements.extended.lock.example
├── install.sh
├── install.ps1
├── MANIFEST.sha256
├── VALIDATION.txt
├── AUDIT-AND-VALIDATION.md
├── CHANGELOG.md
└── README.md
```

<a id="dokumentasi"></a>
## 📖 Dokumentasi Lengkap

| Panduan | Link |
| --- | --- |
| 🏗️ Arsitektur | [01 — Architecture](docs/01-architecture.md) |
| 🐧 Instalasi OS | [02 — Linux, Windows, macOS](docs/02-local-installation/README.md) |
| ☁️ Deployment VPS | [03 — VPS deployment](docs/03-vps-deployment.md) |
| 🌍 Cloud | [04 — Cloud providers](docs/04-cloud-deployment/README.md) |
| 🧑‍💻 Development cloud | [05 — Codespaces](docs/05-codespaces.md) |
| 🎨 Dashboard | [06 — Dashboard](docs/06-dashboard.md) |
| 🤖 AI & workflow | [07 — AI workflows](docs/07-ai-workflows.md) |
| 📤 Publikasi | [08 — Publishing](docs/08-publishing.md) |
| 🔒 Keamanan | [09 — Security](docs/09-security.md) |
| 💾 Maintenance | [10 — Maintenance](docs/10-maintenance.md) |
| 🧯 Troubleshooting | [11 — Troubleshooting](docs/11-troubleshooting.md) |
| 📋 Coverage | [12 — Feature coverage](docs/12-feature-coverage.md) |
| 🧩 Integrasi | [13 — Control Center](docs/13-control-center.md) |
| 🧩 Katalog workflow | [14 — Workflow Catalog](docs/14-workflow-catalog.md) |
| 🧪 Pengujian | [18 — Testing](docs/18-testing.md) |
| 📦 Upgrade | [19 — Upgrade](docs/19-control-center-upgrade.md) |
| 🚀 Smart Installer | [20 — Smart Installer](docs/20-smart-installer.md) |
| 🎨 Flat vector dan antrean | [21 — Flat Vector & Queue](docs/21-flat-vector-and-queue.md) |
| 🧩 v1.3.0 | [22 — Profiles & Integrations](docs/22-profiles-integrations.md) |
| 🧭 Referensi deployment | [23 — Deployment Reference](docs/23-deployment-reference.md) · [Compose overlays](deploy/README.md) |

**Panduan per OS:** [Debian](docs/02-local-installation/debian.md) · [Ubuntu](docs/02-local-installation/ubuntu.md) · [Kali](docs/02-local-installation/kali.md) · [Linux Mint](docs/02-local-installation/mint.md) · [Fedora](docs/02-local-installation/fedora.md) · [Rocky](docs/02-local-installation/rocky.md) · [AlmaLinux](docs/02-local-installation/alma.md) · [RHEL](docs/02-local-installation/rhel.md) · [Windows 10](docs/02-local-installation/windows-10.md) · [Windows 11](docs/02-local-installation/windows-11.md) · [macOS Intel](docs/02-local-installation/macos-intel.md) · [macOS ARM64](docs/02-local-installation/macos-arm64.md).

**Panduan per cloud:** [AWS](docs/04-cloud-deployment/aws.md) · [Google Cloud](docs/04-cloud-deployment/google.md) · [Azure](docs/04-cloud-deployment/azure.md) · [Oracle](docs/04-cloud-deployment/oracle.md) · [Alibaba](docs/04-cloud-deployment/alibaba.md) · [DigitalOcean](docs/04-cloud-deployment/digitalocean.md) · [Hetzner](docs/04-cloud-deployment/hetzner.md) · [Contabo](docs/04-cloud-deployment/contabo.md) · [Vultr](docs/04-cloud-deployment/vultr.md) · [Linode](docs/04-cloud-deployment/linode.md) · [OVH](docs/04-cloud-deployment/ovh.md) · [Provider lainnya](docs/04-cloud-deployment/other.md). 

Dokumen awal dapat memuat istilah versi sebelumnya. Untuk v1.3.0, utamakan panduan Smart Installer, Flat Vector & Queue dan source aktual. Build WASM source v1.3.0 wajib.

<a id="roadmap"></a>
## 🗺️ Roadmap

- [x] Core local-first, template, review, render dan ekspor.
- [x] Control Center dasar, lifecycle komponen terpilih, log operasi.
- [x] Smart Installer dengan asisten AI lokal bersyarat.
- [x] Desain flat vector v1.3.0 dan perbaikan state antrean.
- [x] Snapshot logis SQLite dan rotasi password.
- [x] Preflight full, n8n workflow API, bridge MCP/CLI dan skill lokal.
- [ ] Validasi live v1.3.0 lintas VPS dan browser.
- [ ] Pipeline multimedia Piper/Whisper/VAD dan sumber riset fungsional.
- [ ] Policy kuota/storage lebih lengkap dan retensi seluruh artefak.
- [ ] Adapter storage/cloud/social resmi dan analytics.
- [ ] Backup/restore seluruh integration stack dan disaster recovery teruji.
- [ ] Multi-user/RBAC, pengetesan beban dan security hardening lanjutan.

## 🤝 Kontribusi

1. Fork repository jika izin penggunaan/pengembangan sesuai.
2. Buat branch fitur atau perbaikan.
3. Sertakan reproduksi bug, pengujian dan dokumentasi yang relevan.
4. Jangan menyertakan credentials, data produksi, model besar atau generated WASM usang.
5. Jalankan test dan buka pull request untuk direview maintainer.

Untuk masalah instalasi: sertakan versi/commit, OS/arsitektur, RAM, CPU Docker, ruang kosong, langkah reproduksi, status dan error tersanitasi. Jangan sertakan password, token, secret, IP privat yang tidak diperlukan, atau isi .env.

## 📜 Lisensi dan Kredit

Source paket v1.3.0 ini belum menyertakan file `LICENSE` tingkat repository. Jangan mengasumsikan lisensi MIT/Apache untuk keseluruhan proyek hanya karena repository dapat dibaca publik. Hubungi maintainer untuk izin penggunaan dan distribusi. Rust, Python, FastAPI, FFmpeg, Docker, n8n, model dan komponen lain tunduk pada lisensi/ketentuan masing-masing.

**Maintainer / repository:** [kakrusliandika — TenRusl-AI-Content-Factory](https://github.com/kakrusliandika/TenRusl-AI-Content-Factory)

- 🐛 [Issues](https://github.com/kakrusliandika/TenRusl-AI-Content-Factory/issues)
- 🔄 [Pull requests](https://github.com/kakrusliandika/TenRusl-AI-Content-Factory/pulls)
- 🏷️ [Releases](https://github.com/kakrusliandika/TenRusl-AI-Content-Factory/releases)
- 📝 [Changelog](CHANGELOG.md)

---

<div align="center">

**🎬 TenRusl AI Content Factory**

Local-first • CPU-first • Secure • Human-reviewed

[⬆️ Kembali ke daftar isi](#daftar-isi)

</div>
