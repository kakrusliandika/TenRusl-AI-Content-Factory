# Instalasi Windows 10
Windows 10 harus memenuhi persyaratan WSL2 (build 19041+ untuk perintah ini) dan versi Windows yang masih didukung oleh Docker Desktop/patch keamanan. Jika tidak, gunakan Linux VM atau upgrade ke Windows 11.
## 1. WSL2
Buka PowerShell sebagai Administrator:
```powershell
wsl --install -d Ubuntu
wsl --update
wsl -l -v
```
Restart jika diminta, buat user Ubuntu, pastikan versi 2 (bila perlu `wsl --set-version Ubuntu 2`). Panduan: https://learn.microsoft.com/id-id/windows/wsl/install.
## 2. Docker Desktop
Unduh dari https://docs.docker.com/desktop/setup/install/windows-install/. Periksa persyaratan lisensi dan OS. Instal, pilih WSL2 backend dan Linux containers. Settings → Resources → WSL Integration, aktifkan Ubuntu. Jalankan Docker Desktop. Pasang Python 3.10+ untuk PowerShell dari https://www.python.org/downloads/windows/ atau gunakan WSL.
```powershell
docker version
docker compose version
py -3 --version
```
## 3. Instal
Ekstrak ZIP di folder user. Powershell:
```powershell
cd TenRusl-AI-Content-Factory
.\install.ps1 --profile lite --skip-host-agent --skip-ai --check-only
.\install.ps1 --profile lite --skip-host-agent --skip-ai
py -3 scripts/manage.py credentials
py -3 scripts/manage.py status
```
Bila execution policy memblokir script, gunakan `py -3 scripts/manage.py install --profile lite --skip-host-agent --skip-ai` langsung; jangan melemahkan policy global.
Alternatif dari terminal Ubuntu WSL, taruh source di home Linux untuk performa. `bash install.sh --profile lite --skip-host-agent --skip-ai`.
## 4. Penggunaan, resource dan pemulihan
Buka http://localhost:8000. [Universal](universal.md). Jika memori kecil gunakan Lite; atur resource WSL/Docker Desktop dan hindari menjalankan layanan berat bersamaan. Jaga Docker Desktop menyala saat produksi. Jangan shutdown WSL ketika render. Gunakan perintah Python manager pada Windows, bukan .sh.

## 🧩 Batas native Desktop / WSL
Host agent otomatis memerlukan Linux systemd, sudo, context default lokal dan socket Docker native. Docker Desktop atau WSL integration tidak otomatis memenuhi syarat; gunakan core-only. App Manager tetap tampil tetapi tidak dapat memasang layanan melalui agent yang offline. Gunakan Linux VM/VPS dengan Docker native untuk profil standard/full dan klik-install. Periksa disk virtual Docker Desktop secara terpisah (angka host tidak membuktikan ruang VM).

📚 Lanjutkan ke [langkah universal](universal.md), [profil dan integrasi](../22-profiles-integrations.md) serta [referensi deployment](../23-deployment-reference.md). Instruksi ini bukan hasil uji pada setiap versi OS.
