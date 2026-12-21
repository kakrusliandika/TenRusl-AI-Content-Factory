# 🧭 Referensi deployment v1.3.0 — Instabox, Compose & port
## 🧱 Adapter dan overlay
Compose utama menjalankan api/worker/panel. Manager dan agent membaca .env lewat scripts/compose_config.py, memilih overlay PostgreSQL, VPS, n8n, 9Router, FreeLLMAPI, Ollama, SearXNG, llama dan bind storage. File custom lama dimuat sesudah overlay; khusus gateway override hanya dimuat ketika kedua gateway aktif. Audit override yang menunjuk image 1.1.0/extended lama. Jangan memakai wrapper lama bila tidak merefleksikan pemilihan Compose aktual.
~~~bash
python3 scripts/manage.py config-check
python3 scripts/manage.py status
python3 scripts/manage.py doctor
~~~
Config-check memvalidasi struktur Compose tanpa mencetak secrets/start/pull; doctor membutuhkan worker berjalan. Detail overlay: deploy/README.md pada root source.

## 💾 Fresh Instabox dengan /data
Verifikasi mount, bukan hanya direktori: `findmnt /data`, `df -h / /data /tmp`, `docker system df`. Gunakan source di filesystem persisten. Root Docker dan /var/lib/containerd tidak dipindah otomatis. Jangan memaksa cold build bila root kurang.
1. Jalankan `bash install.sh --profile lite --prepare-only` pada direktori **fresh**.
2. Jalankan `bash scripts/prepare-instabox.sh` sebagai user non-root bersudo. Direktori baru dibuat dengan owner yang diperlukan; existing tidak di-chown. HOLD bila user tidak dapat menulis/traverse model path; periksa manual.
3. Edit .env privat, **hanya setelah memastikan volume project belum ada/dibuat**:
~~~dotenv
FACTORY_INSTABOX_BIND=true
FACTORY_MODELS_DIR=/data/tenrusl-factory/models
~~~
4. `bash install.sh --profile lite --check-only` kemudian `bash install.sh --profile lite` jika PASS. Preflight konservatif juga mempertimbangkan lokasi project.
5. Verifikasi mount aktual dan service. SQLite/media ada di runtime; n8n/router/freeapi/searxng/ollama memiliki bind sendiri. Model assistant/piper/whisper/llama di models. PostgreSQL/Caddy tetap named volumes Docker, demikian image/build cache. Keputusan desain ini tidak menjanjikan seluruh data di /data.
6. Existing named volumes tidak dapat dialihkan hanya dengan toggle. Lakukan migrasi terencana atau clean install yang telah dikonfirmasi. Jangan pakai global prune, down -v atau rm -rf sebagai default.

## 🔌 Port dan tunnel
| Layanan | Alamat host VPS default | Port laptop contoh |
|---|---|---|
| Panel | 127.0.0.1:8000 | 18001 |
| n8n | 127.0.0.1:5678 | 15678 |
| 9Router | 127.0.0.1:20128 | 20128 |
| FreeLLMAPI | 127.0.0.1:3001 | 13001 |
| SearXNG | 127.0.0.1:8888 | 18888 |
| API/worker/PostgreSQL/Ollama/llama | tidak dipublish | tidak diperlukan |
| Caddy mode VPS | 80/443 | HTTPS domain |

Di laptop, satu tunnel dapat membawa beberapa port (jangan duplikasi listener). Ganti USER/SSH_HOST/SSH_PORT menggunakan data portal:
~~~bash
ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -p SSH_PORT   -L 127.0.0.1:18001:127.0.0.1:8000   -L 127.0.0.1:15678:127.0.0.1:5678   -L 127.0.0.1:20128:127.0.0.1:20128   -L 127.0.0.1:13001:127.0.0.1:3001 USER@SSH_HOST
~~~
Hanya forward layanan yang diperlukan. Ganti port remote bila .env berubah. Di laptop uji localhost:18001/healthz, 15678/healthz, 20128/ (redirect dapat normal), 13001/api/ping. Di VPS gunakan port host VPS. API internal n8n memakai http://api:8000, bukan port laptop. Port modal dashboard merupakan preferensi browser. 

## 🧪 Checklist produksi
- [ ] Kapasitas profil lulus dan actual image/platform tersedia.
- [ ] Core sehat, agent heartbeat valid, tidak ada OOM/restart loop, akses admin privat.
- [ ] Uji instalasi/polling/error modal; verifikasi fungsi aktual dan recovery, bukan reachability saja.
- [ ] Rotasi credential yang pernah terungkap; backup/restore, integritas artefak, uji end-to-end.
- [ ] Scan CVE image/dependency dan dependency update review; dokumentasi registry/OS terbaru dicek operator.
