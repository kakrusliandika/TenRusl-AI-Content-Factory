# TenRusl Control Center — 1.2.0-rc.2

**Fresh install:** see [Smart Installer](20-smart-installer.md). The following manual sequence is an alternative for maintenance/migration.

Release candidate for staging. Production Rust WASM/Axum panel remains intact. New same-origin management page at /api/control/ui uses lightweight JavaScript/CSS served by FastAPI. The updated Rust source links to it from sidebar and service registry; old prebuilt WASM assets are retained as baseline and must be rebuilt for new navigation.

## One-time setup (fresh deployment)

1. Generate private config: bash install.sh --profile lite --mode local --port 8000 --prepare-only. Never copy .env from a ZIP; preserve private config during migration.
2. Fresh Instabox only: review and run scripts/prepare-instabox.sh, then set FACTORY_INSTABOX_BIND=true and FACTORY_MODELS_DIR=/data/tenrusl-factory/models locally in .env. Existing named volumes must not be silently remapped. Custom Compose overlays need manual merge.
3. Run bash scripts/setup-control-agent.sh to prepare restricted spool. Start python3 scripts/control_agent.py in dedicated terminal, or explicitly use bash scripts/setup-control-agent.sh --systemd to install automatic service startup. This uses sudo locally, not a web sudo endpoint.
4. Build backend/panel after checking storage. Use existing reviewed Compose arguments for migration; fresh config: python3 scripts/manage.py start. Never global-prune images/volumes. With 3.7 GiB root free, plan storage or staging build first; Rust build cache may exceed root reserve.
5. Sign in to the panel and open Control Center. Direct URL via existing SSH tunnel: http://127.0.0.1:18001/api/control/ui. Rust WASM/panel binary rebuild required for new navigation. Existing monitor.env links remain operator-controlled.

## Supported operations

- Install/check/start/stop/restart: n8n, 9Router, FreeLLMAPI, SearXNG, llama.cpp troubleshooting assistant, Ollama (requires operator-provided pinned image digest and model name; model loading remains manual). Docker status/health is distinct from functional inference. Already installed containers are not duplicated.
- Multiple selections queued serially, at most eight pending requests. Ollama excluded from mass install. Agent enforces 3 GiB root reserve, estimated size budget, available RAM, data reserve. Already local images reusable. Estimates aren't hard quotas. Rollback restores .env and stops newly failed service, retains image/volume. Crash marks interrupted; no blind replay.
- Download pinned public model revisions using upstream LFS SHA256 or Git blob SHA1 metadata, size cap, partial cleanup. Model files placed in operator-selected model directory or project-local control-models. Check model-specific licensing for commercial use. File presence is not inference success.
- Extended runtime tools image build requires operator-reviewed complete hashed requirements.extended.lock; template provided. Build produces separate image, does not switch API/worker. Activation requires maintenance, dependency/model tests. Existing Instabox extended image must be rebuilt on new source rather than blindly reused.
- Monitor-only Bearer credential configuration/check for 9Router and FreeLLMAPI; mode 0600 in data/control-config, never returned. Empty saved token overrides env token. External inference remains blocked. No arbitrary web-supplied URLs.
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
