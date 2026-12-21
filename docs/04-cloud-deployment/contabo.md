# Deployment Contabo VPS
Dokumentasi resmi: https://contabo.com/en/
Cek kuota, trial dan biaya yang berlaku pada akun Anda; tutorial tidak menjamin gratis atau ketersediaan region.
## 1. Provisioning dari awal
Buka console: **Customer panel → VPS / Cloud VPS**.
1. Pilih VPS dengan RAM/disk cukup dan Ubuntu.
2. Konfigurasi region, billing dan SSH.
3. Periksa akses firewall/management console.
4. SSH dan harden host, buat user non-root.
5. Set firewall lokal dan provider, jangan expose service.
6. Backup dan periksa kebijakan resource/renewal.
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
