# 🚀 Deployment TenRusl v1.3.0

Dokumentasi deployment aktif. Untuk urutan lengkap gunakan [VPS](../docs/03-vps-deployment.md), [profil](../docs/22-profiles-integrations.md) dan [Instabox](../docs/23-deployment-reference.md).

## 1. Satu sumber konfigurasi

`compose.yml` adalah core: API, worker, Rust panel. `scripts/compose_config.py` memilih overlay berdasarkan .env; CLI dan host agent menggunakannya bersama. Hindari `docker compose up` tanpa overlay yang sedang aktif. Jangan commit .env atau monitor.env.

| Overlay | Aktivasi | Persistensi | Akses |
|---|---|---|---|
| compose.postgres.yml | FACTORY_DB=postgres | postgres_data | internal db:5432 |
| compose.vps.yml | FACTORY_DEPLOYMENT=vps | caddy_data/config | 80/443 setelah DNS/firewall |
| compose.n8n.yml | FACTORY_N8N=true | n8n_data | host 127.0.0.1:N8N_PORT, default 5678 |
| compose.9router.yml | FACTORY_9ROUTER=true | router_data | 127.0.0.1:20128 |
| compose.freellmapi.yml | FACTORY_FREELLMAPI=true | freeapi_data | 127.0.0.1:3001 |
| compose.searxng.yml | FACTORY_SEARXNG=true | config/cache | 127.0.0.1:8888 |
| compose.ollama.yml | FACTORY_OLLAMA=true | ollama_data | internal ollama:11434 |
| compose.llama.yml | FACTORY_LLAMA=true | model bind read-only | internal ai_assist:8080 |
| compose.instabox-lite.yml | FACTORY_INSTABOX_BIND=true | fresh bind mounts /data | no extra port |

Flags diatur agent dari UI untuk target terkelola; tidak berarti setiap flag dapat diaktifkan tanpa validasi resource dan secrets. Tag/digest review wajib; jangan memakai placeholder. Port dashboard di browser/tunnel tidak mengubah port container.

## 2. Fresh install

~~~bash
bash install.sh --profile lite --check-only
bash install.sh --profile lite
python3 scripts/manage.py config-check
python3 scripts/manage.py status
~~~

`config-check` menjalankan Compose config --quiet tanpa start/pull/build dan tidak mencetak secrets; bukan pengujian health. `--check-only` menghitung kapasitas, sedangkan `--prepare-only` membuat config dan tidak start. Gunakan profil lain sesuai hasil preflight. Untuk native Desktop/WSL/Codespaces gunakan core-only flags sesuai panduan OS.

## 3. Data, batasan dan upgrade

- Root Docker/containerd dan model/volume disk harus dinilai terpisah. Jika satu filesystem, budget dijumlah. Jangan memindahkan Docker storage otomatis.
- Instabox overlay tidak memigrasikan named volume lama, tidak memindahkan postgres/caddy atau image store. Gunakan hanya fresh install dan review ownership existing.
- Caddy dan PostgreSQL memakai limit dan log rotation. CPU cap bukan jaminan throughput; ukur beban nyata. TLS health harus diuji pada domain aktual.
- Backup, rotasi password, stop agent, rollback: [maintenance](../docs/10-maintenance.md), [upgrade](../docs/19-control-center-upgrade.md).
- Nilai N8N_PORT/FACTORY_TIMEZONE di .env berlaku untuk n8n; workflow template memiliki timezone Asia/Jakarta sendiri.
- Status image/tag yang ditemukan bukan CVE/lisensi certification. Uji live sesuai [testing](../docs/18-testing.md).
