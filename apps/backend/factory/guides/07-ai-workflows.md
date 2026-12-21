# AI lokal dan n8n
## Offline mode (default)
Tidak menggunakan token/API eksternal. Template membagi brief menjadi beberapa scene, atau menggunakan naskah yang diberikan. Prompt disimpan; template tidak menginterpretasi creative prompt sebagaimana model AI. Review wajib.
## AI lokal Ollama (opsional)
Periksa dukungan OS/arsitektur dan kapasitas. Hindari model berat pada AMD A8 8GB. Pilih release tag/digest resmi dari https://hub.docker.com/r/ollama/ollama/tags dan model kecil berlisensi sesuai kebutuhan; jangan gunakan layanan model cloud. Edit .env:
```env
FACTORY_OLLAMA=true
OLLAMA_IMAGE=ollama/ollama:TAG_TERVERIFIKASI
OLLAMA_MODEL=NAMA_MODEL_LOKAL
```
Jangan gunakan placeholder literal. Start manager. Download model lokal:
```bash
docker compose --env-file .env -f compose.yml -f deploy/compose.ollama.yml exec ollama ollama pull NAMA_MODEL_LOKAL
```
Jika memakai PostgreSQL/n8n/VPS, tambahkan file Compose lainnya sesuai konfigurasi .env. Image resmi perlu validasi ARM64. Pilih Local Ollama AI di panel. Permintaan dibatasi ke http://ollama:11434 atau localhost dan model yang ditentukan admin. Tidak ada fallback gateway berbayar. Tidak ada billing/quota online detector karena tidak menghubungi model cloud. Hentikan model ketika tidak diperlukan. FreeLLMAPI, 9Router, Pydantic AI dan upstream skills merupakan roadmap, belum terhubung.
## n8n Community opsional
Instalasi baru `bash install.sh --profile core --n8n` atau edit FACTORY_N8N=true dan start. n8n port localhost 5678. Gunakan SSH tunnel pada VPS. Setup akun pemilik. Jangan buka port publik; secure-cookie false hanya untuk loopback/tunnel development. Dokumentasi: https://docs.n8n.io/hosting/installation/docker/.
1. Buka workflow → Import from File pilih 01-manual-draft.json, 02-schedule-draft.json, atau 03-health-check.json di workflows/n8n.
2. Buat Generic Credential → Header Auth: Name Authorization, Value Bearer diikuti AUTOMATION_TOKEN dari .env. Jangan menyimpan token dalam node JSON. Pilih credential pada HTTP Request. Health tidak membutuhkan credential. URL http://api:8000 internal.
3. Ubah JSON body ke brief yang sebenarnya sebelum Execute. Workflow harian inactive; aktifkan hanya setelah test, gunakan idempotency-key harian. n8n hanya mengantre draft, tidak mengapprove atau publish.
4. API automation token boleh POST /api/jobs dan GET /api/automation/jobs/{id}; tidak dapat list semua proyek atau approve. Simpan token aman, rotasi jika bocor. Workflow perlu smoke test setelah import karena versi image belum dijalankan dalam lingkungan audit.
## Prompt files
Lima contoh tersedia di prompts/. Salin isi ke form prompt. AI lokal membaca prompt sebagai data, bukan perintah host. Tidak ada research crawler/stock media downloader otomatis. Sumber URL dicatat secara manual. Review factual dan hak pakai.
