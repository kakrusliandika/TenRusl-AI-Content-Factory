# 🧑‍💻 GitHub Codespaces v1.3.0 (development)
Codespaces bukan VPS 24/7. Worker berhenti bila Codespace dihentikan. Kuota, billing, storage dan runtime harus diperiksa. Dokumentasi resmi https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace.
1. Push source release terverifikasi ke repo (jangan .env, monitor.env, data, backup atau build artifacts).
2. Code → Codespaces → Create codespace. Pilih machine sesuai [preflight](22-profiles-integrations.md). Devcontainer Ubuntu dengan Docker-in-Docker dan Python 3.12 hanya untuk development. postCreateCommand memeriksa tool, **tidak membuat secrets atau start**.
3. Di terminal project:
~~~bash
docker info
docker compose version
df -h .
bash install.sh --profile lite --skip-host-agent --skip-ai --check-only
bash install.sh --profile lite --skip-host-agent --skip-ai
python3 scripts/manage.py config-check
python3 scripts/manage.py credentials
python3 scripts/manage.py status
~~~
Core-only karena systemd/native Docker host agent tidak dijamin. Jangan mencoba mengatasi dengan mount socket host ke API. Untuk App Manager managed install gunakan VPS native.
4. Ports → port 8000 → Private; buka URL forwarded. Jangan ubah menjadi Public/org. Konfigurasi cookie/protocol diuji secara privat; production gunakan TLS. N8N tidak otomatis dipasang core-only; jangan menganggap port forwarding menginstal layanan.
5. Stop setelah selesai. Sebelum rebuild/delete, lakukan backup data dan .env terpisah secara privat; Docker-in-Docker volumes tidak dijamin persisten. Uji restore dahulu. Jangan simpan secrets di commit.
6. Jalankan [test](18-testing.md), jangan anggap Codespaces membuktikan production compatibility.
