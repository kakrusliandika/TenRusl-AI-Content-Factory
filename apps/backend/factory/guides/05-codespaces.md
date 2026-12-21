# GitHub Codespaces (development/testing)
Codespaces bukan VPS production 24/7. Saat Codespace berhenti, worker berhenti; scheduled draft tidak berjalan sampai aktif. Kuota dan storage tetap perlu dipantau. Referensi: https://docs.github.com/en/codespaces/developing-in-a-codespace/stopping-and-starting-a-codespace dan https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace .
1. Buat repo GitHub private milik Anda. Ekstrak ZIP dan push file source (jangan .env, data, backup, target build).
2. GitHub → Code → Codespaces → Create codespace on branch. Pilih machine type sesuai kapasitas/quota; 4 core, 16GB lebih nyaman untuk build, 32GB storage bisa cepat penuh dengan Rust cache. Gunakan .devcontainer/devcontainer.json; Docker-in-Docker feature memerlukan dukungan environment.
3. Tunggu container siap. `postCreateCommand` membuat .env saja. Buka terminal dalam /workspaces/repo. Jika konfigurasi telah ada, installer mempertahankan.
```bash
docker info
docker compose version
python3 scripts/manage.py start
python3 scripts/manage.py credentials
python3 scripts/manage.py status
```
4. Ports → port 8000 → Private; buka forwarded URL. Jangan gunakan Public untuk dashboard/n8n. Untuk URL HTTPS Codespaces tetap gunakan COOKIE_SECURE=false hanya di development private; production publik menggunakan Caddy dengan cookie secure. noVNC 1996 dari Cloud PC milik Anda adalah layanan terpisah; tidak dipasang atau ditimpa oleh installer.
5. Opsional n8n: ubah FACTORY_N8N=true pada .env dan start, forward 5678 private saja, setup credential.
6. Stop Codespace setelah selesai. Lakukan backup via manager, unduh archive (dan .env secara terpisah dengan aman) ke storage pribadi. Docker-in-Docker volumes mungkin hilang pada full rebuild; /workspaces bukan jaminan volume Docker persisten. Uji restore sebelum rebuild/delete. Jangan commit media atau credentials.
7. Untuk rebuild: backup; Codespaces → Rebuild Container; jalankan start. Jika volume hilang, ikuti restore fresh. Monitor quota Codespaces melalui GitHub Billing.
