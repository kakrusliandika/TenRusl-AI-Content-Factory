# Universal setelah Docker terinstal
## 1. Persiapan
- Salin ZIP dari ChatGPT ke disk lokal. Ekstrak seluruh folder, jangan hanya mengekstrak file tertentu. Tempatkan di direktori pengguna normal.
- Linux/macOS/WSL: `uname -m`, `python3 --version`, `docker version`, `docker compose version`, `df -h`. Windows PowerShell: `py -3 --version`, `docker version`, `docker compose version`, `Get-PSDrive C`. Docker harus berjalan, arsitektur x86_64/amd64 atau aarch64/arm64, CPU 64-bit. Gunakan plugin Compose v2 terbaru yang mendukung --wait.
- Build image Rust pertama menggunakan CPU/RAM/disk cukup; arm64 perlu wheel Python dan image upstream kompatibel. Build dan test sebelum klaim support.
## 2. Install
```bash
cd TenRusl-AI-Content-Factory
bash install.sh --profile lite
python3 scripts/manage.py status
python3 scripts/manage.py credentials
```
Jika port 8000 digunakan, pada instalasi baru jalankan `bash install.sh --profile lite --port 18000`. Installer membuat .env dengan permission Unix 0600 dan secret acak. Jangan commit .env; Windows simpan di folder akun pribadi dengan ACL sesuai.
Windows PowerShell gunakan ` .\install.ps1 --profile lite --port 8000 `, lalu `py -3 scripts/manage.py status`. Untuk Windows 10 yang tidak lagi memenuhi dukungan Docker Desktop/OS, gunakan Linux VM terisolasi atau upgrade OS, jangan mengandalkan sistem tanpa patch.
## 3. Akses
Buka http://localhost:8000 (atau port pilihan), login admin. Panel tersedia setelah health API. Browser modern dengan WASM dibutuhkan. Jangan membuka port lokal ke publik.
## 4. Produksi
1. Pilih Proyek baru; bahasa naskah Indonesia/English. Isi judul, brief, sumber 'judul | https://URL', opsional setiap scene naskah satu baris (max 12).
2. Klik Buat draft. Offline template tidak menghubungi AI eksternal. Tunggu SCRIPT_REVIEW.
3. Review, ubah naskah, simpan dan setujui render.
4. Tunggu VIDEO_REVIEW; preview 16:9/9:16, unduh QC JSON, SRT. Jika espeak tidak tersedia mode auto diam; QC menunjukkan voice silent; wajib review ulang.
5. Centang semua pemeriksaan. Tentukan waktu ekspor jika perlu; approve. Ekspor ZIP per platform. Unggah resmi secara manual dan catat ID.
## 5. Operasi sehari-hari
```bash
python3 scripts/manage.py start
python3 scripts/manage.py status
python3 scripts/manage.py doctor
python3 scripts/manage.py logs
python3 scripts/manage.py backup
python3 scripts/manage.py stop
```
Windows ubah python3 menjadi py -3. Status Docker dipisahkan dari status job. Jika render gagal, lihat error dan retry; worker crash lease menjadi RECOVERY_REQUIRED. Jangan hapus volume untuk memperbaiki error.
## 6. Update / restore / uninstall
Ikuti docs/10-maintenance.md, backup dulu. `python3 scripts/manage.py uninstall` hanya menghapus container/network, mempertahankan volume. Pastikan backup dan jangan pakai down -v kecuali benar-benar bermaksud menghapus data.
