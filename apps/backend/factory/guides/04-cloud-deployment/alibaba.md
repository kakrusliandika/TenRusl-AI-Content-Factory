# Deployment Alibaba Cloud ECS
Dokumentasi resmi: https://www.alibabacloud.com/help/en/ecs/user-guide/create-instances/
Cek kuota, trial dan biaya yang berlaku pada akun Anda; tutorial tidak menjamin gratis atau ketersediaan region.
## 1. Provisioning dari awal
Buka console: **ECS → Instances → Create instance**.
1. Verifikasi akun, cek trial/kuota region dan skema subscription/pay-as-you-go.
2. Pilih VPC, vSwitch, region dan Ubuntu image resmi.
3. Pilih instance type, system disk, bandwidth/public IP sesuai budget.
4. Tambahkan SSH key dan security group minimal 22 dari IP admin, 80/443 untuk HTTPS.
5. Tunggu status Running; cek username image dan SSH ke IP instance.
6. Monitor billing, snapshot, auto-renew dan penghapusan disk/IP terpisah.
## 2. Install dan transfer source
Di laptop, jika belum memiliki key: `ssh-keygen -t ed25519`. Simpan private key, salin hanya file .pub ke provider.
```bash
ssh USER@SERVER_IP
sudo apt update
sudo apt install -y ca-certificates curl git python3 unzip
```
Ganti USER/IP sesuai instance. Gunakan [Docker Ubuntu](../02-local-installation/ubuntu.md) (atau panduan OS sesuai). Verifikasi docker version, docker compose version, df -h. Dari laptop scp ZIP ke server, ekstrak:
```bash
unzip TenRusl-AI-Content-Factory-Rust-v1.0.0.zip
cd TenRusl-AI-Content-Factory
bash install.sh --profile lite
python3 scripts/manage.py credentials
```
Gunakan SSH tunnel dari laptop: `ssh -L 8000:127.0.0.1:8000 USER@SERVER_IP`, lalu http://localhost:8000. Jika membutuhkan HTTPS publik, ikuti bagian domain/Caddy [VPS universal](../03-vps-deployment.md), gunakan mode vps dan domain asli.
## 3. Smoke test dan backup
- Health endpoint, login, script review, render kedua video, approval, export dan catatan upload manual.
- `python3 scripts/manage.py doctor`, status, logs, backup. Simpan backup di luar instance, test restore ke host baru.
- Cek service internal (DB, AI, n8n) tidak bisa diakses dari internet.
- Pantau cash/credit, disk, biaya network. Bila memakai trial, hentikan sebelum habis dan hapus resource tak terpakai setelah backup.
## 4. Recovery
Jika host hilang, buat VM kompatibel baru, restore archive yang diverifikasi mengikuti [maintenance](../10-maintenance.md); simpan .env dan key n8n terpisah. Jangan mematikan firewall untuk menyelesaikan masalah.
