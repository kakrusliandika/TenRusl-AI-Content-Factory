# 🎨 v1.3.0 — flat vector & antrean (riwayat perbaikan RC.3)

## 🧭 Navigasi
- **Panel produksi**: login, ringkasan, pembuatan proyek, antrean, review, publikasi, sistem, log, panduan dan monitoring.
- **App Manager** (`/api/control/ui#apps`): komponen per kategori, status, estimasi resource dan instalasi.
- **Riwayat** (`/api/control/ui#operations`): antrean + status, ID, log aman, diagnosis.
- **Backup** (`/api/control/ui#backup`): snapshot logis SQLite SQL/JSON, download, jadwal dan restore terjaga.
- **Keamanan** (`/api/control/ui#security`): rotasi password admin dan pembatalan sesi.

## 🛠️ Mengapa operasi RC.2 bisa hilang?
RC.2 membuat request mode 0660 milik UID/GID container 10001. Operator host dapat memiliki UID/GID lain, tanpa keanggotaan GID 10001. Ia memiliki direktori spool dan dapat menghapus file request tetapi tidak selalu dapat membacanya. RC.2 menghapus request yang gagal validasi tanpa menulis status. Selain itu, GET status dapat mengalami race saat request berpindah menjadi status.

RC.3 menulis request **tanpa secret** mode 0644 dalam direktori privat (spool mode 2750, requests 2770, status 2750; GID 10001). Ini memungkinkan operator direktori membaca request meski berbeda GID. Jangan membuka izin direktori ke publik. Status agen tetap mode 0640. Agen menerbitkan status RUNNING atau FAILED sebelum menghapus request; API membaca status ulang pada race, dan antrean juga tersedia pada riwayat. Request lama yang telah terhapus tidak dapat dihidupkan ulang.

### 🔍 Jika riwayat lama hilang
1. Jangan mengulang instalasi secara membabi buta.
2. Periksa kondisi sebenarnya pada host:
   ```bash
   cd /data/projects/TenRusl-AI-Content-Factory
   docker ps -a --filter label=com.docker.compose.project=tenrusl-factory
   sudo systemctl status tenrusl-control-agent.service --no-pager
   sudo stat -c '%a %u:%g %n' control-spool control-spool/requests control-spool/status
   sudo journalctl -u tenrusl-control-agent.service -n 30 --no-pager
   ```
   Jangan membagikan credential atau raw log sensitif.
3. Pada v1.3.0, gunakan **Lanjut pantau** untuk membaca ulang ID yang sama tanpa POST baru.
4. Jika operasi lama benar-benar hilang, verifikasi container dan file model, lalu pilih ulang hanya layanan yang belum terinstal.

## 📦 Build dan deployment
v1.3.0 adalah ZIP source. Bukan hot-patch file statis. Backend, worker, Rust panel dan agen host harus berasal dari versi yang sama. Jangan menggunakan image RC.2/extended 1.1.0 atau WASM lama untuk v1.3.0.

- Instalasi baru: ekstrak source di direktori bersih, `sha256sum -c MANIFEST.sha256`, `bash install.sh --profile lite --check-only`, lalu `bash install.sh --profile lite`.
- Instabox dengan disk /data: baca docs/20-smart-installer.md dan scripts/prepare-instabox.sh untuk bind mount. Jangan memindahkan storage Docker tanpa perencanaan.
- Upgrade instalasi aktif: tinjau docs/19-control-center-upgrade.md dan docs/20-smart-installer.md. Pastikan tidak ada operasi atau produksi yang sedang berjalan sebelum berhenti/upgrade agen. Pertahankan data dan .env jika tidak memilih clean install. Periksa tag image override dan kapasitas cold build minimal 6 GiB. Jangan hapus volume atau prune image aktif.
- Setelah source v1.3.0 dibangun dan agen v1.3.0 aktif, buka panel melalui tunnel yang sama. Instal komponen kecil yang memang belum ada dan amati progres/log/riwayat.

## 🧪 Validasi
Unit API dan state-machine frontend lulus di workspace audit. Docker, systemd, Rust/WASM build dan browser E2E diperlukan di CI/VPS sebelum menyatakan siap production. Tidak ada perubahan GitHub atau Instabox pada tahap pembuatan ZIP ini. Lihat VALIDATION.txt.

Perbaikan RC.3 di atas dipertahankan; v1.3.0 menambahkan Profiles, Connections dan modal konfigurasi n8n/gateway. [Panduan](22-profiles-integrations.md).
