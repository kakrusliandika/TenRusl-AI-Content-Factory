# TenRusl Control Center — 1.3.0

**Fresh install:** see [Smart Installer](20-smart-installer.md). The following manual sequence is an alternative for maintenance/migration.

Source build for staging. Production Rust WASM/Axum panel remains intact. New same-origin management page at /api/control/ui uses lightweight JavaScript/CSS served by FastAPI. The updated Rust source links to it from sidebar and service registry; outdated generated WASM is omitted and must be rebuilt from the new source.

## 🚀 Fresh deployment / staged migration
1. Fresh: run installer --check-only; use [deployment reference](23-deployment-reference.md) for /data bind, then install normally. Installer sets up spool and native agent. Do not start a second instance before bootstrap.
2. Existing: wait until jobs and agent operations are idle, pause n8n schedules, stop agent, verify free storage, back up data/secrets/other volumes if retaining them. Do not overwrite live source or old named volumes.
3. Stage v1.3.0 source, review override image tags, restore runtime configuration explicitly. Never silently change DB mode. Use manager config-check and build/test on isolated staging. If manually preparing spool, run scripts/setup-control-agent.sh; for systemd use --systemd only when ready to start the reviewed agent.
4. Perform reviewed cutover. Confirm API/panel health, worker heartbeat, agent operation and n8n API. Use existing SSH tunnel, for example /api/control/ui on laptop port 18001. Preserve rollback only for compatible schema/data; no automatic downgrade.
5. A clean install that deliberately discards data is separate and requires operator authorization for exact project/volumes. No global prune.

## Supported operations

- Install/check/start/stop/restart: n8n, 9Router, FreeLLMAPI, SearXNG, llama.cpp troubleshooting assistant, Ollama (requires operator-provided pinned image digest and model name; model loading remains manual). Docker status/health is distinct from functional inference. Already installed containers are not duplicated.
- Multiple selections queued serially, at most eight pending requests. Ollama excluded from mass install. Agent enforces 3 GiB root reserve, estimated size budget, available RAM, data reserve. Already local images reusable. Estimates aren't hard quotas. Rollback restores .env and stops newly failed service, retains image/volume. Crash marks interrupted; no blind replay.
- Download pinned public model revisions using upstream LFS SHA256 or Git blob SHA1 metadata, size cap, partial cleanup. Model files placed in operator-selected model directory or project-local control-models. Check model-specific licensing for commercial use. File presence is not inference success.
- Extended runtime tools image build requires operator-reviewed complete hashed requirements.extended.lock; template provided. Build produces separate image, does not switch API/worker. Activation requires maintenance, dependency/model tests. Existing Instabox extended image must be rebuilt on new source rather than blindly reused.
- Monitor-only Bearer credential configuration/check for 9Router and FreeLLMAPI, plus dedicated n8n API key and starter workflow import; mode 0600 in data/control-config, never returned. Empty saved token overrides env token. External inference remains blocked. No arbitrary web-supplied URLs.
- Cloud/social accounts require OAuth, scoped credentials, quota review, provider-specific adapters and permissions. Manual export remains. No paid fallback, automatic social publishing or fake functional success.
- SQLite logical backup SQL/JSON, authenticated downloads, default every 24h, last seven automatic snapshots retained. Manual/pre-restore snapshots kept. Restore local snapshot verifies hash and canonical JSON (SQL/JSON equivalent siblings; never executes arbitrary SQL). Blocks queued/running work and uploading publications, creates pre-restore snapshot, single transaction. Authentication/settings/sessions, media and other services excluded; invalid media or unfinished work marked recovery required. Original offline full-data backup CLI remains separate. No arbitrary upload/PostgreSQL restore in panel.
- Password update requires session/current password, salted PBKDF2-HMAC-SHA256 600,000 iterations, revokes all sessions. .env bootstrap password no longer valid after rotation. Keep protected full DB/.env backup.
- Artifact integrity rechecked before preview/export/YouTube upload. Unsigned manifest detects corruption, not adversary who can modify both file and manifest.
- Actual installation phase/exit/error categories logged with timestamp, bounded retained history. Raw Docker output intentionally omitted to avoid secrets/signed URLs. Trusted operator may inspect detailed local Docker logs. Modal can close while operation continues.

## Security and validation

Only access via SSH or reviewed HTTPS. Host agent is trusted Docker operator (Docker access root-equivalent); no HTTP listener or Docker socket in API. It accepts fixed allowlisted IDs/actions, validates request paths using O_NOFOLLOW, executes argument arrays without shell. Protect project/.env/agent from untrusted writes. No public gateway dashboard.

Official Docker security: https://docs.docker.com/engine/security/
Containerd image store: https://docs.docker.com/engine/storage/containerd/
SearXNG settings: https://docs.searxng.org/admin/settings/settings.html

Live Docker deploy, upstream pulls, model inference, Rust rebuild, Chromium execution and full disaster recovery remain release gates. Run PYTHONPATH=apps/backend python -m unittest discover -s tests -v; node --check apps/backend/factory/control_ui/control.js; python tests/browser_control.py with Chromium installed; then Rust build and staging Compose smoke. No live server changes made.

## v1.3.0 source synchronization
Gunakan [referensi deployment](23-deployment-reference.md). Agent harus berhenti saat antrean sudah kosong; backup CLI perlu TMPDIR cukup; build staging, `python3 scripts/manage.py config-check` untuk semua overlay aktif. Jangan mengganti SQLite/PostgreSQL atau retarget named volume secara diam-diam. Untuk clean install dengan persetujuan penghapusan data, hanya target project secara eksplisit, bukan global prune. Uji login, n8n API, operation history dan restore.
