# Instalasi macOS Apple Silicon
## 1. Persiapan
```bash
sw_vers
uname -m
sysctl -n hw.memsize
df -h
```
Harapkan arm64. Pasang Docker Desktop yang sesuai arsitektur dari https://docs.docker.com/desktop/setup/install/mac-install/. Pastikan macOS didukung versi Docker tersebut dan periksa lisensi. Jalankan Docker Desktop, alokasikan resource secukupnya. Pasang Python 3.10+ dari python.org atau Homebrew.
```bash
docker version
docker compose version
python3 --version
```
## 2. Installer
```bash
cd TenRusl-AI-Content-Factory
bash install.sh --profile lite
python3 scripts/manage.py credentials
python3 scripts/manage.py doctor
```
Buka http://localhost:8000. Docker Linux VM menjadi runtime. Jangan paksa image AMD64 pada ARM64 kecuali hanya untuk pengujian; emulasi lebih lambat dan tidak dijamin. Pastikan manifest upstream ARM64 dan wheel psycopg/FFmpeg tersedia; bila build gagal gunakan mesin AMD64 yang tervalidasi.
## 3. Produksi dan maintenance
Ikuti [panduan universal](universal.md) untuk review/render/ekspor. Jaga Docker Desktop berjalan, periksa pemakaian disk image. Gunakan backup ke disk berbeda, tidak hanya volume Docker Desktop.
