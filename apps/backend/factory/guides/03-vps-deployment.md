# ☁️ Deployment VPS — v1.3.0
## 1. Kapasitas & persiapan
Linux AMD64 dengan Docker Engine native, Compose, Python 3.10+, systemd dan sudo; ARM64 harus diverifikasi. Gunakan operator non-root terpercaya. Docker group setara akses root. Pilih provider dan lokasi sesuai biaya, kuota dan izin hosting. [Profil dan anggaran](22-profiles-integrations.md) membedakan CPU Docker, RAM, root storage dan volume/model.

~~~bash
cat /etc/os-release
uname -m
free -h
df -h / /data  # hilangkan /data bila tidak ada
docker info --format 'CPU={{.NCPU}} RAM={{.MemTotal}} Root={{.DockerRootDir}}'
docker compose version
~~~

Instabox: contoh sebelumnya Docker 2 CPU, RAM 7.8 GiB, root bebas 11 GiB awal, /data 16 GiB (kemudian root 3.7 GiB). Mini/lite layak dinilai, standard/full HOLD. Angka bukan keadaan saat ini. Periksa [Instabox fresh deployment](23-deployment-reference.md).
## 2. SSH dan firewall
Buat SSH key di laptop jika provider mendukung, upload public key saja. Gunakan username/port aktual. Verifikasi host key. Uji login kedua sebelum mengubah SSH. Instal Docker dari [panduan OS](02-local-installation/README.md) dan dokumentasi resmi. Batasi SSH pada admin; buka 80/443 hanya bila HTTPS dibutuhkan. Docker published ports dapat melewati firewall host; selalu gunakan loopback dan provider firewall. Docker resmi: https://docs.docker.com/engine/network/port-publishing/ (versi sebelum 28.0.0 memiliki caveat L2 untuk port loopback).

## 3. Source: clone atau ZIP
Pada VPS: pilih direktori project baru, clone, kemudian verifikasi commit yang benar-benar memuat v1.3.0. Repository main bisa berubah.
~~~bash
git clone https://github.com/kakrusliandika/TenRusl-AI-Content-Factory.git TenRusl-AI-Content-Factory
cd TenRusl-AI-Content-Factory
git log -1 --oneline
git status --short
grep 'tenrusl-content-factory:1.3.0' compose.yml
~~~
Alternatif: transfer ZIP release dari laptop menggunakan SCP, ekstrak isi ZIP datar ke direktori kosong. Gunakan nama file aktual dan jangan overwrite instalasi lama.
~~~bash
mkdir TenRusl-v130
unzip TenRusl-AI-Content-Factory-v1.3.0-Deployment-Docs-Synchronized.zip -d TenRusl-v130
cd TenRusl-v130
sha256sum -c MANIFEST.sha256
~~~
## 4. Instalasi
~~~bash
bash install.sh --profile lite --check-only
bash install.sh --profile lite
python3 scripts/manage.py config-check
python3 scripts/manage.py status
curl -fsS http://127.0.0.1:8000/healthz
~~~
Jika HOLD jangan lanjut; pilih mini atau tambah resource. `--prepare-only` membuat .env tanpa start, berguna untuk disk bind dan prasyarat full. Contoh semua profil/flag: [22](22-profiles-integrations.md). Jangan menjalankan agent sebagai root. Agent systemd memproses tindakan allowlist saja.
## 5. Akses privat (direkomendasikan)
Di VPS baca bootstrap password secara privat: `python3 scripts/manage.py credentials`. Di **laptop**, ganti USER/SERVER dan port SSH sesuai provider.
~~~bash
ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30   -L 127.0.0.1:18001:127.0.0.1:8000 USER@SERVER
~~~
Terminal diam normal; jangan tutup selama tunnel dipakai. Di terminal laptop lain `curl -fsS http://127.0.0.1:18001/healthz`. Buka http://127.0.0.1:18001/ dan /api/control/ui. Untuk komponen gunakan tunnel per port sesuai [referensi](23-deployment-reference.md). Jangan memindahkan binding server ke 0.0.0.0.

## 6. Domain HTTPS (opsional, fresh)
DNS A/AAAA, TCP 80/443, port tidak konflik, firewall/VPN untuk admin:
~~~bash
bash install.sh --profile lite --mode vps --domain factory.example.com --check-only
bash install.sh --profile lite --mode vps --domain factory.example.com
~~~
Ganti domain dengan domain aktual. Caddy melalui panel, cookie Secure; login HTTP via tunnel tidak sesuai saat Secure aktif. Pada existing deployment lakukan maintenance, review .env/overlay dan backup; installer tidak mengubah mode diam-diam. Jika proxy existing (Nginx/Caddy), gunakan local mode + HTTPS reverse proxy ke 127.0.0.1:8000; set COOKIE_SECURE=true setelah TLS valid; jangan aktifkan dua proxy yang berebut port. n8n/gateway tetap privat. 
## 7. Operasi dan pengujian
App Manager → periksa anggaran, konfigurasi dan instal komponen yang didukung. Connections → uji n8n/gateway. Operations → pantau ID sama. Security → rotasi admin. Backup/restore SQLite panel atau full CLI untuk PostgreSQL. Uji [acceptance](18-testing.md), [maintenance](10-maintenance.md) dan [upgrade](19-control-center-upgrade.md). Free provider tidak menjamin compute gratis 24/7; cek biaya dan resource yang tertinggal.
