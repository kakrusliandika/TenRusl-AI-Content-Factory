# Instalasi Kali Linux Rolling
Target v1.3.0: Kali Rolling, host development. Gunakan profil lite untuk perangkat 4 core / RAM 8 GB. Dukungan runtime harus diperiksa pada perangkat aktual.
## 1. Preflight
```bash
cat /etc/os-release
uname -m
free -h
df -h
nproc
sudo apt update
sudo apt install -y git curl python3 docker.io
sudo systemctl enable --now docker
```
## 2. Docker Engine dan Compose
Referensi resmi: https://www.kali.org/docs/containers/installing-docker-on-kali/
Periksa docker compose version; bila distro package belum menyediakan Compose v2, gunakan jalur Docker CE Debian sesuai panduan Kali (jangan campur docker.io dan Docker CE). Docker docs Debian: https://docs.docker.com/engine/install/debian/. Jangan memasang package docker yang bukan runtime.
Untuk jalur Docker CE, setelah repository resmi terpasang, install package docker-ce, docker-ce-cli, containerd.io, docker-buildx-plugin, docker-compose-plugin dengan apt/dnf sesuai OS (jangan campur package distro).
```bash
sudo systemctl enable --now docker
sudo docker version
sudo docker compose version
```
Gunakan akun non-root. Jika memilih docker group, grup tersebut setara hak istimewa root; hanya untuk admin terpercaya:
```bash
sudo usermod -aG docker "$USER"
```
Logout/login kembali. Jangan chmod 666 Docker socket. Alternatif rootless jika diuji.
```bash
docker run --rm hello-world
docker compose version
```
## 3. Ekstrak dan instal
```bash
cd TenRusl-AI-Content-Factory
bash install.sh --profile lite --check-only
bash install.sh --profile lite
python3 scripts/manage.py credentials
python3 scripts/manage.py doctor
```
Buka http://localhost:8000. Jalankan pipeline demonstrasi dan backup menurut [panduan universal](universal.md).
## 4. Troubleshooting khusus
- Repository gagal: cocokkan codename, arsitektur dan key; jangan menonaktifkan verifikasi TLS.
- Permission denied: periksa service Docker dan login ulang setelah group.
- Port konflik: pada .env atur LOCAL_PORT=18000, lalu scripts/manage.py start.
- OOM: matikan n8n/Ollama, kurangi FFMPEG_THREADS/worker limit sesuai RAM, cek disk.
- Stop/restart, backup, restore, upgrade dan uninstall: [maintenance](../10-maintenance.md).

## 🧩 Host agent & integrasi v1.3.0
Gunakan Docker lokal dengan systemd, sudo dan operator non-root terpercaya. Jika rootless/remote daemon, jangan meminta installer memasang unit systemd; ikuti core-only `--skip-host-agent --skip-ai`. Setelah PASS buka Control Center (/api/control/ui) untuk App Manager, konfigurasi API n8n/gateway, log operasi, backup SQLite dan password. `--check-only` wajib sebelum memilih profil lebih besar.

📚 Lanjutkan ke [langkah universal](universal.md), [profil dan integrasi](../22-profiles-integrations.md) serta [referensi deployment](../23-deployment-reference.md). Instruksi ini bukan hasil uji pada setiap versi OS.
