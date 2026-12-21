# 🖥️ Instalasi universal v1.3.0
## 1. Source dan prasyarat
Gunakan release ZIP yang telah direview, ekstrak **seluruh isi** ke direktori kosong dengan hak pengguna biasa. Jalankan `sha256sum -c MANIFEST.sha256` bila tersedia (integritas file, bukan tanda tangan). Untuk Git gunakan checkout commit release yang sudah diverifikasi; jangan menganggap main selalu v1.3.0.

~~~bash
python3 --version
docker version
docker compose version
docker info --format 'CPU={{.NCPU}} RAM={{.MemTotal}} Root={{.DockerRootDir}}'
df -h .
~~~
Python host 3.10+, Linux containers amd64/arm64 dengan dependency kompatibel. Ikuti dokumentasi per OS; Docker Compose membutuhkan dukungan --wait. Pilih mini/lite/core/standard/full-ai/full-components sesuai [anggaran profil](../22-profiles-integrations.md).

## 2. Instalasi Linux native (non-root)
~~~bash
bash install.sh --profile lite --check-only
bash install.sh --profile lite
python3 scripts/manage.py config-check
python3 scripts/manage.py status
~~~
Bila HOLD, jangan paksa. `--prepare-only` hanya menghasilkan .env/monitor.env, tidak menjalankan layanan. Untuk port pertama kali tambahkan --port 8001 pada install. Instalasi ulang tidak mengganti profile/port existing secara diam-diam. Host agent membutuhkan default local Docker socket, systemd, sudo dan operator terpercaya.

## 3. Desktop / WSL / Codespaces (core-only)
~~~bash
bash install.sh --profile lite --skip-host-agent --skip-ai --check-only
bash install.sh --profile lite --skip-host-agent --skip-ai
~~~
Windows PowerShell: ganti bash install.sh dengan `.\install.ps1`, kemudian gunakan `py -3 scripts/manage.py status`. Periksa kapasitas runtime VM Docker selain filesystem OS; jangan anggap semua komponen ARM64 tersedia. App Manager tidak menjalankan instalasi tanpa agen. Untuk full gunakan Linux VM sesuai syarat.

## 4. Akses & integrasi
Baca `python3 scripts/manage.py credentials` secara privat hanya untuk bootstrap login. Buka http://127.0.0.1:8000 atau [SSH tunnel VPS](../03-vps-deployment.md). Control Center /api/control/ui: App Manager, Profiles, Connections, Operations, Backup, Security. Uji n8n API, token scoped, aktivasi jadwal manual. Lihat [Control Center](../13-control-center.md). Ganti password di modal Security, bukan .env setelah rotasi.
## 5. Produksi
Buat proyek dengan brief/naskah, sumber dan bahasa. Template tidak menghubungi AI eksternal. Tunggu SCRIPT_REVIEW, edit/approve, tunggu VIDEO_REVIEW, cek kedua video, QC dan SRT, approve lalu export. Periksa kualitas/hak pakai sebelum upload manual. Tidak ada auto-publish. Uji full draft→render→export; health HTTP saja tidak cukup.
## 6. Operasi / pemulihan
Gunakan [maintenance](../10-maintenance.md), [troubleshooting](../11-troubleshooting.md), dan [upgrade](../19-control-center-upgrade.md). Jangan global prune, down -v atau migrasi DB tanpa rencana. Hentikan antrean dan agent sebelum maintenance; data persisten dan secrets harus ditangani sesuai kebijakan.
