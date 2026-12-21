# Deployment Oracle Cloud Infrastructure
Dokumentasi resmi: https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm
Cek kuota, trial dan biaya yang berlaku pada akun Anda; tutorial tidak menjamin gratis atau ketersediaan region.
## 1. Provisioning dari awal
Buka console: **Compute → Instances → Create instance**.
1. Buat compartment dan pilih home region; cek limit Always Free pada console (kapasitas bisa habis).
2. Buat Virtual Cloud Network (VCN), public subnet bila memakai public IP, internet gateway dan route table yang sesuai.
3. Pilih image Ubuntu LTS dan shape AMD64 atau Ampere ARM64 yang benar-benar eligible; pilih boot volume sesuai batas.
4. Tambahkan public SSH key; NSG/security list hanya SSH dari IP admin, 80/443 bila domain. Jangan membuka service internal.
5. Gunakan username image (Ubuntu biasanya ubuntu), copy public IP.
6. Cek idle reclaim dan kuota block storage; backup di luar OCI.
## 2. Install dan transfer source v1.3.0
Gunakan SSH key dan user non-root dari provider. Ikuti [Docker Ubuntu](../02-local-installation/ubuntu.md) atau panduan OS yang sesuai. Transfer source release terpercaya ke direktori baru; jangan overwrite direktori live. Ikuti [VPS universal](../03-vps-deployment.md) untuk clone/ZIP, akses SSH dan opsi HTTPS.

~~~bash
# Jalankan pada root source v1.3.0 di VM
docker compose version
df -h /
bash install.sh --profile lite --check-only
bash install.sh --profile lite
python3 scripts/manage.py config-check
python3 scripts/manage.py status
~~~
Pilih mini/lite/core/standard/full-ai/full-components berdasarkan [preflight](../22-profiles-integrations.md), bukan nama paket VPS. Full butuh terlebih dahulu kapasitas kumulatif dan prasyarat lock/digest. Free-only berarti tidak ada fallback AI berbayar; compute, disk, IP, transfer dan backup provider mungkin berbiaya.

## 3. Akses, integrasi dan acceptance
Gunakan SSH tunnel dari laptop, panel lokal default 8000; jangan publikasi port n8n/gateway/API/DB/AI. HTTPS hanya setelah DNS, firewall dan reverse proxy direview. Buka Control Center, uji agent dan konfigurasi n8n/gateway melalui modal. Lakukan draft/review/render/export, tes backup/restore, lalu [release gate](../18-testing.md). Cek billing, quota, disk dan lifecycle VM.
## 4. Recovery
Gunakan [maintenance](../10-maintenance.md) dengan host fresh serta backup yang telah diuji. Simpan database, media, .env, key n8n dan volume eksternal terpisah. Jangan menghapus volume atau menonaktifkan firewall untuk memperbaiki error.
