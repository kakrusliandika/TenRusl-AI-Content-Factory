# VPS gratis/berbayar — panduan universal dari awal
## 1. Pilih kapasitas
Ubuntu LTS AMD64 paling sederhana. ARM64 memerlukan semua image dan wheels kompatibel. Lite 2–4 vCPU/4–8GB/30+GB, Core 4 vCPU/8GB/50+GB, Standard 4–8 vCPU/16GB/80+GB sebagai estimasi. Build Rust bisa lebih berat dari runtime. Free VPS micro 1 GB tidak cocok pipeline video; jangan memaksa. Provider gratis bisa menghentikan instance; kuota, disk, bandwidth, IP dan backup mungkin berbayar.
## 2. SSH dan hardening
Buat SSH key di komputer lokal:
```bash
ssh-keygen -t ed25519 -C tenrusl-operator
```
Tambahkan file public .pub saja pada portal provider. Simpan private key. Buat VM dengan image tepercaya, region, disk, public IP bila perlu. Firewall cloud batasi 22/tcp ke IP Anda; buka 80/443 hanya untuk HTTPS production. Jangan buka 5432, 8000, 5678, 11434 dan Docker socket. Perhatikan Docker port mapping dapat melewati UFW, jadi binding dan firewall provider keduanya wajib.
```bash
ssh USER@SERVER_IP
sudo apt update && sudo apt upgrade
sudo apt install -y ca-certificates curl git python3 unzip
```
USER mengikuti image provider. Gunakan user non-root dengan sudo; verifikasi akses SSH key pada sesi kedua sebelum menonaktifkan password login/root login. Terapkan patch rutin. Ikuti [Ubuntu](02-local-installation/ubuntu.md) untuk Docker atau OS sesuai.
## 3. Transfer source
Dari komputer:
```bash
scp TenRusl-AI-Content-Factory-Rust-v1.0.0.zip USER@SERVER_IP:~/
```
Pada server ekstrak; jika repository Git sendiri sudah ada gunakan clone release terpercaya.
```bash
unzip TenRusl-AI-Content-Factory-Rust-v1.0.0.zip
cd TenRusl-AI-Content-Factory
bash install.sh --profile lite
```
## 4. Private access (disarankan free trial)
Dari laptop: `ssh -L 8000:127.0.0.1:8000 USER@SERVER_IP`, buka localhost:8000. Tidak perlu domain, atau port publik UI. Jangan membuka port 8000 ke jaringan luar. Kredensial `python3 scripts/manage.py credentials` pada server.
## 5. Domain dan HTTPS production
Pada instalasi **baru**, buat DNS A/AAAA menuju alamat public server (AAAA hanya jika IPv6 berfungsi). Buka 80/443; pastikan tidak konflik Caddy/Nginx existing. Gunakan:
```bash
bash install.sh --profile core --mode vps --domain factory.example.com
```
Bila sudah terinstal, backup dahulu, pertahankan FACTORY_DB; ubah FACTORY_DEPLOYMENT=vps, FACTORY_DOMAIN=domain aktual, COOKIE_SECURE=true dalam .env lalu manager start. Port internal localhost tidak untuk login HTTP setelah cookie secure. Caddy meminta sertifikat; DNS/routing salah membuat TLS gagal. Jangan set domain contoh secara literal. Dashboard https://domain-anda. Jika menggunakan Nginx existing, pertahankan mode local, reverse_proxy ke localhost:8000, set COOKIE_SECURE=true dan TLS secara eksplisit; jangan aktifkan Caddy bersamaan.
## 6. Verifikasi dan operasi
- `python3 scripts/manage.py status`, `doctor`, `logs`. Pastikan panel, API dan worker running/healthy.
- `curl -fsS https://domain-anda/healthz` → {"status":"ok"}.
- Uji login salah, login benar, create draft, script review, render QC, approval, export. Uji unauthorized request 401 dan port internal tertutup dari jaringan luar.
- Backup terenkripsi off-site, test restore pada instance lain. Jadwalkan backup maintenance, pantau disk. Jangan menganggap free VPS menjamin 24/7 atau backup provider menggantikan restore.
## 7. Biaya dan decommission
Periksa biaya CPU/disk/network/IP/snapshot dan trial expiry pada portal. Budget alert bukan hard spending cap. Stop VM mungkin masih memicu biaya disk/IP/snapshot. Saat selesai, backup, verifikasi, uninstall container, lalu hapus resource cloud yang tidak digunakan melalui console.
