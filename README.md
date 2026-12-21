# 🚀 TenRusl AI Content Factory — Rust Control Panel v1.1.0
Self-hosted content production workbench, local-first, CPU-first, Docker-first. Antarmuka web disusun dalam **Rust + WebAssembly (web-sys)**; Axum/Rust melayani panel dan meneruskan API secara same-origin. Tidak ada React, TypeScript, Node.js, atau file HTML frontend yang dipelihara. Browser tetap menerima bootstrap HTML dan binding JavaScript yang dihasilkan/disajikan otomatis untuk memuat WASM. Backend job/AI/media menggunakan Python/FastAPI; FFmpeg untuk render.

## v1.1.0 Control Center
Baca [panduan Control Center](docs/13-control-center.md) untuk monitor, gateway opt-in, instalasi bertahap, log dan maintenance. ZIP berisi source: Docker akan membangun WASM baru. Tidak ada binary v1.0 yang disamarkan sebagai UI baru.

## Status rilis
Ini adalah **fondasi fungsional / release candidate**, bukan sertifikasi production semua OS/provider. Pipeline offline membuat draft (atau naskah sendiri), review, video tipografi 16:9 dan 9:16, audio espeak-ng opsional, SRT, QC FFprobe, approval, ekspor enam platform serta catatan publikasi. AI lokal Ollama dan n8n opsional; upload YouTube private melalui CLI resmi (perlu OAuth dan persetujuan, tidak diuji dengan akun riil). Facebook/Instagram/Threads/TikTok/SnackVideo hanya manual export. Stock media otomatis, voice cloning, generasi gambar, R2, dashboard manajemen server remote, RBAC multi-user, statistik token provider eksternal, full 20 n8n workflows dan API publisher lainnya **belum diimplementasikan**. Jangan gunakan produksi publik sebelum checklist docs/18-testing.md lulus.

## Cepat mulai (Linux/macOS/WSL2)
1. Pasang Docker Engine + Compose v2 atau Docker Desktop yang sesuai OS (lihat docs/02-local-installation/). Pasang Python 3.10+ pada host untuk manager. Docker build butuh internet dan disk yang cukup.
2. Ekstrak ZIP, buka terminal:
   ```bash
   cd TenRusl-AI-Content-Factory
   bash install.sh --profile lite
   python3 scripts/manage.py credentials
   ```
3. Buka http://localhost:8000. Login dengan password random yang dibuat di .env. Jangan bagikan .env atau hasil credentials.
4. Buat proyek, isi brief dan sumber, opsional naskah/prompt. Tunggu draft, edit naskah, setujui rendering, periksa video + subtitle + QC, centang review, setujui dan ekspor.
5. Lihat status `python3 scripts/manage.py status`, log `python3 scripts/manage.py logs`. Hentikan `python3 scripts/manage.py stop`.
Windows PowerShell: ` .\install.ps1 --profile lite `, lalu `py -3 scripts/manage.py credentials`. Docker Desktop harus berjalan dalam mode Linux container.

## Profil
| Profile | DB | Worker | RAM host estimasi | Disk kosong estimasi |
|---|---|---|---|---|
| lite | SQLite | 2 CPU, 2 GiB limit | 4–8 GB | 30+ GB |
| core | PostgreSQL 16 | 2 CPU, 2 GiB limit | 8+ GB | 50+ GB |
| standard | PostgreSQL 16 | 4 CPU, 4 GiB limit | 16+ GB | 80+ GB |
Build Rust dua target dan cache Docker memerlukan ruang/peak RAM lebih dari runtime. Profil belum dibenchmark pada laptop spesifik. Gunakan lite dan satu worker pada AMD A8/RAM 8 GB. Jangan aktifkan Ollama/n8n sekaligus jika kapasitas sempit.
`bash install.sh --profile core --n8n` mengaktifkan n8n opsional. `--prepare-only` menghasilkan rahasia dan konfigurasi tanpa menjalankan container. Mode/profil tidak diubah diam-diam ketika .env sudah ada. Jangan mengganti SQLite ke PostgreSQL tanpa rencana migrasi data; restore hanya sesama tipe DB.

## Dokumentasi
- [Arsitektur, flow, scope](docs/01-architecture.md)
- [Local OS: Kali, Ubuntu, Debian, Red Hat, Windows, macOS](docs/02-local-installation/README.md)
- [VPS universal, gratis/berbayar](docs/03-vps-deployment.md)
- [Cloud providers](docs/04-cloud-deployment/README.md)
- [GitHub Codespaces](docs/05-codespaces.md)
- [Dashboard dan produksi](docs/06-dashboard.md)
- [AI lokal, prompts, workflows](docs/07-ai-workflows.md)
- [6 platform & YouTube CLI](docs/08-publishing.md)
- [Security](docs/09-security.md)
- [Backup, upgrade, restore](docs/10-maintenance.md)
- [Troubleshooting](docs/11-troubleshooting.md)
- [Development & tests](docs/18-testing.md)
- [Laporan validasi](VALIDATION.md)
