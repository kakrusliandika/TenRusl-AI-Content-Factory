# 🎛️ Control Center — v1.3.0
Masuk panel produksi melalui login → Control Center, atau /api/control/ui. Gunakan native Linux dengan host agent online untuk klik-install.
1. **Profiles**: periksa Docker CPU/RAM, root/data, pilih profil; jika HOLD jangan submit.
2. **App Manager**: filter kategori; pilih komponen, buka konfigurasi/detail, cek prasyarat dan anggaran; instal terkelola satu/batch maksimal delapan. Tidak semua item support install. Agent cek resource lagi.
3. **Operations**: modal menampilkan ID/progress/log kategori, error dan diagnosis. Jika koneksi putus pilih Lanjut pantau; tidak submit ulang. Diagnosis llama.cpp atau fallback aturan, tidak mengeksekusi saran otomatis.
4. **Connections**: set API key n8n, uji daftar workflow, import inactive; buat credential Factory Header Auth di editor n8n. Gateway token monitor-only, dashboard port laptop disesuaikan. Reachability bukan inference.
5. **Backup**: manual/otomatis SQL/JSON SQLite, unduh, restore snapshot terverifikasi lokal; tidak mencakup media/secret/volume service. PostgreSQL full archive melalui CLI.
6. **Security**: ganti password dengan password saat ini, minimal 16 karakter; sesi dibatalkan; .env bootstrap tidak berlaku setelah rotasi.
7. **Maintenance**: jalankan manager config-check/status/doctor/logs, review agent journal yang privat. Upgrade dan full-data backup pada maintenance window; tidak ada web shell.
## Komponen
Managed: n8n, 9Router, FreeLLMAPI, SearXNG, llama.cpp, Ollama dengan digest/model/budget, pin model downloads, extended tools build dengan hashed lock. Manual/external: Voicebox, ComfyUI, Redis, noVNC, Postiz, rclone/account/storage/social/analytics; jangan memalsukan status. 
- [Profiles, modal dan n8n](22-profiles-integrations.md)
- [AI workflow dan scope automation](07-ai-workflows.md)
- [Port & VPS](23-deployment-reference.md)
- [Maintenance](10-maintenance.md) dan [Security](09-security.md)
