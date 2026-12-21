# 📋 Cakupan nyata v1.3.0
Katalog 64 kebutuhan adalah inventaris, bukan 64 komponen otomatis. Periksa status operasi dan uji fungsi; target full hanya target terkelola.
| Area | Implementasi | Batas / belum teruji |
|---|---|---|
| Profile/installer | 6 profile, preflight disk/RAM/CPU, host agent Linux, batch/queue | live every VPS/OS, cold build peak |
| UI | Rust produksi + same-origin flat vector Control Center, modal, log, responsive | browser/E2E tiap ukuran, accessibility |
| AI | template, optional Ollama local draft, llama.cpp diagnosis, LOCAL_ONLY | inferensi model/model pull aktual, kualitas, provider fee detection |
| n8n | optional install, scoped API, inventory, inactive import 3 starter | live owner/key/credentials, workflow run, 20-workflow roadmap |
| Gateway | 9Router/FreeLLMAPI install + monitor | external inference tidak diizinkan |
| MCP/CLI/skills | health/draft/status, stdio, local policy | semua client/protocol conformance; arbitrary automation ditolak |
| Multimedia | FFmpeg/FFprobe, eSpeak, SRT, QC; pinned model downloads | Piper/Whisper etc belum production adapters; extended image belum aktif otomatis |
| Research | SearXNG service, Trafilatura/RSS potensial extended runtime | tidak ada crawler/stock downloader otomatis |
| Storage | local, SQLite snapshots, CLI full archive, optional operator rclone | Drive/R2/Workers/OAuth integration; offsite bukan otomatis |
| Publikasi | manual export 6 platform, explicit YouTube private CLI | API publikasi lain, analytics, real upload validation |
| Security | session, CSRF, throttle, password rotation, artifact integrity, private spool | RBAC/MFA, independent security scan/pentest |
| Deployment | Compose overlays, Caddy, Instabox fresh bind, native Docker | live migration/rollback all OS/provider |
Lihat [profil](22-profiles-integrations.md), [deployment](23-deployment-reference.md) dan [testing](18-testing.md). Tidak mengklaim seluruh dependency latest atau siap produksi tanpa acceptance.
