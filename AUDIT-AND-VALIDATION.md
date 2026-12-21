# Addendum v1.3.0 — Deployment & documentation synchronization
- 45 canonical guides mirrored byte-for-byte in backend, including workflow catalog and deployment reference. Root README remains in source bundle; historical audit scores below are retained, not newly reassessed.
- Rechecked active commands, platform caveats, preflight, private port mapping, service config, backup/restore and security. Docker config check command, Compose matrix CI, scoped PostgreSQL/Caddy resource/logging, n8n timezone, Instabox model path and fresh directory checks added.
- 41 offline Python tests pass (one live Compose matrix test skipped), four JS tests pass. YAML syntax, docs links and embed parity pass. No Docker/Cargo/live VPS validation; no security certification. Refer to VALIDATION.txt.
- No upstream repository or VPS was modified.

---

# Audit v1.3.0 — Profile, connection, configuration and panel

Date: 21 December 2026. Basis: supplied RC.3 full-source ZIP and operator's historical Instabox terminal results. The ratings below are engineering estimates based on inspected source and offline test evidence, not live benchmark/security certification. No repository/server changes.

| Category | Score / 100 | Evidence and remaining issue |
|---|---:|---|
| Install/profile contract | 88 | Six profiles and fail-closed preflight; Docker installation not executed here |
| Resource planning | 87 | Separate root/data, Docker CPU/RAM, cumulative reservations; unpack/build peak estimates, not hard quotas |
| Queue and operation recovery | 92 | Durable handoff and regression tests, throttled monitoring; real systemd cross-UID staging outstanding |
| n8n/automation | 85 | Fixed internal credential/API, paginated workflow inventory, inactive import; live account/credential/run pending |
| MCP/CLI/skills | 84 | Three scoped local tools + confirmation; compatibility handshake, no MCP client conformance test |
| AI policy & diagnostics | 84 | Local only, no paid fallback; model inference live pending, advisor not auto shell |
| Web UI and UX | 84 | Original vector, SVG icon navigation, responsive CSS, config and preflight dialogs; browser binary missing |
| Backend/API security | 86 | Auth/CSRF, fixed endpoints, private file mode, no web Docker socket; independent penetration/dependency scan pending |
| Multimedia/media | 80 | Existing local FFmpeg test passes; Piper/Whisper/other packages not full pipeline adapters |
| Backup/recovery | 81 | SQLite transactional snapshots tested; PostgreSQL panel snapshot and external service backup remain gaps |
| Dependency reproducibility | 77 | Existing pins retained; extended wheel draft helper with review gate; upstream CVE/latest scan not completed |
| Full component coverage | 58 | Full covers supported targets only, account/adapter/runtime dependencies remain |
| Release readiness | 73 | 36 Python + 4 JS tests pass; live Docker, Rust, visual E2E, PostgreSQL, security scan required |

## Changes and priority

| Priority | File / area | Change |
|---|---|---|
| P0 | scripts/manage.py, scripts/bootstrap.py, apps/backend/factory/deployment_plan.py | Profile alias, preflight before config, cumulative estimates, explicit blockers/partial status |
| P0 | scripts/host_capacity.py, scripts/control_agent.py | Inspect actual Docker capacity and filesystem, recheck per operation, non-mutating model file check |
| P0 | apps/backend/factory/integrations.py, control_api.py, control_secrets.py | Admin-only fixed n8n API and credentials, sanitize lists, safe starter import and selection budget |
| P0 | Dockerfile, compose.yml, Dockerfile.control-tools, Cargo manifests/lock | Bundle workflow templates; consistent release tags/build |
| P1 | scripts/factory_cli.py, factory_mcp.py, skills/custom/factory-automation/SKILL.md | Scoped local automation, explicit draft permission, no shell |
| P1 | scripts/extended_lock_draft.py | Validate review-only PyPI wheel report; do not auto-install incompatible dependencies |
| P1 | apps/backend/factory/control_ui/*, apps/panel/ui/src/* | Flat vector, SVG icons, profile/connection navigation, modal setup, status and responsive layout |
| P1 | README.md, docs/22-profiles-integrations.md, embedded guides | Document all profile commands, limits, setup, troubleshooting and tests |
| P0 | tests/test_v130_integration.py, tests/browser_control.py | Coverage for new contracts; real browser fixture extended but local Chromium binary unavailable |

## Remaining release blockers

1. Cold build, real Docker Compose and systemd on target VPS; rebuild Rust/WASM (old generated artifacts omitted).
2. Verify actual dependency versions/CVE and image/model provenance. No blind latest upgrade or floating model download.
3. Full profiles cannot guarantee all 64 catalog items are installed; Ollama needs reviewed digest/model/budget, extended wheels need hash lock, runtime activation, actual multimedia adapters and external OAuth accounts are separate.
4. Actual n8n live API and workflow execution; operator creates n8n owner/API key and attaches scoped Factory credential; no automatic schedule or publishing.
5. Browser E2E desktop/tablet/mobile and accessibility, actual PostgreSQL, complete backup/restore of all volumes, load and storage pressure.
6. Capabilities from historical operator logs (successful render/health) are evidence for earlier Instabox version only, not this source package.

See VALIDATION.txt for exact checks and README for deployment. No claims of zero bugs or universal production compatibility.

---

# Historical RC.3 audit (retained for comparison)

# Audit percakapan, repository, ZIP — TenRusl Content Factory

21 Desember 2026. Baseline public main and embedded archive Git HEAD: 9188d3048a1fb268a48263c9b85a378521830494. The archive tracked tree matched HEAD (148 tracked files); GitHub main ref independently read. Original ZIP, upstream GitHub and Instabox unchanged.

## Timeline dan bukti dari chat

| Fase | Bukti | Konsekuensi |
|---|---|---|
| Host | Debian 13.7 AMD EPYC 4 CPU online, Docker 2 CPU, RAM 7.8 GiB, swap 4 GiB | CPU-first; render satu per waktu. |
| Image build | Images deleted by prune before up; rebuild successful; Rust cache reclaimed 2.9 GB | Hindari global prune dan pisahkan build/runtime. |
| Lite | API, Rust panel, worker, SQLite, bind /data; panel loopback | Pertahankan core. |
| SSH | -N menunggu normal; duplicate tunnel conflict; local ports berbeda dari remote | Jalankan dari laptop, jangan server. |
| Gateways | n8n, 9Router, FreeLLMAPI healthy; auth 200; redirect 307 | Reachability bukan inference. |
| n8n | Tiga workflow imported disabled; health check CLI works alternate broker port | Review workflow dan credential. |
| Pipeline | Draft -> review -> render -> APPROVED; H264/AAC 720p 14.917 detik, SRT, 6/6 decode; three duplicate render IDs same hashes | Pertahankan review manual; template bukan AI research. |
| Extended | Library imports dan libass verified in prior container; model download small JSON SHA256 error; SearXNG wrapper mismatch; local Docker unavailable | Verifikasi Git blob vs LFS, satu restricted agent, pisahkan runtime/probe/functional. |
| Storage | Root 3.7 GiB kosong, /data ~16 GiB, containerd on root | Reserve root 3 GiB, model ke data; tahan komponen berat. |
| Secrets | Pasted credentials (some rotated) and archive .env/monitor.env/local log/Git internals | Exclude from release, rotate exposed active credentials. |

## Rating (engineering estimates; not empirical production certification)

| Category | v1.1.0 estimate | RC estimate |
|---|---:|---:|
| Source hygiene / ZIP safety | 55 | 92 |
| Core workflow | 84 | 86 |
| Control/install UX | 33 | 82 |
| Host execution security | 52 | 78 |
| Resource safeguards | 56 | 81 |
| API access/credentials | 67 | 85 |
| Backup/restore | 48 | 84 |
| Artifact integrity | 60 | 83 |
| Integration coverage | 42 | 67 |
| Monitoring accuracy | 60 | 81 |
| Deployment reproducibility | 66 | 77 |
| Testing | 65 | 81 |
| Production readiness | 58 | 72 |

## File-level changes

| Priority | Paths | Change |
|---|---|---|
| P0 | apps/backend/factory/control_api.py, control_catalog.json, control_secrets.py | Admin operations and catalog, fixed monitor token configuration |
| P0 | scripts/control_agent.py, scripts/setup-control-agent.sh, scripts/control_models.py | Restricted queue, logs, gate, rollback, model files |
| P0 | apps/backend/factory/auth.py, maintenance.py | Password rotation, sessions, backup/restore |
| P0 | apps/backend/factory/api.py, youtube.py | Artifact verification, routes |
| P1 | apps/backend/factory/control_ui/index.html, control.css, control.js | Responsive management, modal logs, history, backups, security |
| P1 | apps/panel/ui/src/lib.rs, control.rs | Link new control center, rebuild WASM |
| P1 | compose.yml, deploy/compose.*.yml, scripts/manage.py, scripts/prepare-instabox.sh | Healthchecks, limits, spool, storage |
| P1 | Dockerfile.control-tools, requirements.extended.lock.example | Hash-locked build; no implicit worker replacement |
| P1 | apps/backend/factory/monitor.py, catalog.json | More accurate coverage |
| P1 | tests/test_control.py, tests/test_factory.py, tests/browser_control.py, .github/workflows/ci.yml | Regressions and browser recipe |
| P1 | docs/19-control-center-upgrade.md, README.md, CHANGELOG.md, .env.example, ignore files, MANIFEST.sha256 | Documentation and release manifest |

## Validation and limits

Local unittest checks executed, including FFmpeg actual render, auth/idempotency, worker recovery, post-approval tamper, SQL/JSON backup, restore guard, checksum, rotation, queue validation, gateway token non-disclosure, symlink reject. See VALIDATION.txt for exact commands/results. JS syntax, Python compilation, Bash syntax, YAML syntax, ZIP integrity and manifest checked. Chromium smoke code is provided but local launcher executable was missing. No successful browser test claim. Docker/Cargo not available; no live compose, Rust build, actual service/model installs, cloud OAuth, full DR, load test or external API account validation executed. Retained v1.1 prebuilt WASM not rebuilt; build updated Rust source at deployment.

## Backlog and decisions

No arbitrary shell or Docker socket in API. No fake success for unimplemented adapters. 5 service targets + 3 model targets, conditional reviewed extended image build. Cloud storage/social integrations, llama.cpp server, voicebox, ComfyUI, Postiz and full pipeline adapters remain pending. Full media and service disaster recovery, external backup import, PostgreSQL panel backup, storage quota, signed manifest, security scans/SBOM, benchmark, live browser/Compose qualification remain necessary before production signoff. Credential rotation should cover any exposed active secrets, not only admin password.

## RC.2 addendum — Smart Installer

User operational evidence: initial core + n8n/9Router/FreeLLMAPI successfully ran on Instabox; SSH forwarding verified, FFmpeg video decode 6/6, job APPROVED; disk root later 3.7 GiB. The previous overall audit remains the RC.1 baseline, not a fresh live test. RC.2 changes default installer, diagnostics, Compose isolation and documentation. No production data, secrets, uploaded API tokens, or previous private config is included.

| Area | Improvement | Evidence / remaining gate |
|---|---|---|
| Install bootstrap | Read-only preflight; core + systemd agent; local assistant queued; safe HOLD | Isolated config test, static/unit checks; live Linux provisioning pending |
| AI safety | Fixed internal endpoint, bounded tokens, categorical error context only, no command execution, fallback | Mock inference and fallback test, no raw-log secret exposure; live inference pending |
| Resource budget | 6 GiB minimum cold build, 3 GiB reserve, AI separate storage/RAM gates | Conservative estimates; Docker/root/containerd actual peak unmeasured |
| UI | AI status and auto diagnosis per failed operation; readable guide | JS syntax and API auth test; browser layout/E2E pending |
| Service rollback | Newly created failed container stopped/removed, retains volume/image and restores env | Static inspection; real rollback and restart testing pending |
| Security / backup | Retains RC.1 safeguards; AI isolated; no public bind | API tests, image CVE scan and real restore remain acceptance gates |

The pinned Qwen 0.5B is a deliberately small advisory model; it cannot guarantee resolution of all OS/provider errors. Installation of Docker prerequisites remains operator-controlled per distribution. Full pipeline integration of external services is not implied. The source ZIP must be rebuilt and tested on staging; no unsafe global prune, automatic billing, or server migration.

## RC.3 addendum — UI and operation reliability

Evidence from RC.2: `submit()` creates request file mode 0660 as container UID/GID 10001; host agent runs as ordinary Docker operator. Directory ownership alone does not grant read access to a file owned by UID 10001 with a different group. The agent silently unlinks invalid/unreadable requests. API lookups also had a request-to-status time-of-check race. Either can produce the reported “Operasi tidak ditemukan” symptom. Exact host cause has not been independently reproduced on Instabox.

Remediation: 0644 non-secret request files under existing private spool directory; agent persists rejection or claim before removing request; API rechecks status and lists queued operations; modal shows real progress, stops repeated 404 polling, keeps last log, and resumes monitoring without re-submission. Legacy missing requests are not replayed. Existing secret and privilege boundaries are retained.

Visual: original flat-vector local illustration, common palette, accessible controls, grouping, all production pages restyled, control app, history, backup, security, guides. No external asset CDN. Legacy prebuilt WASM removed because it predates this version; image builds from current source.

Validation: 19 Python tests, 4 Node state tests, syntax and static asset checks passed. Browser attempt blocked by absent executable; Rust/Docker/systemd verification remains pending. See VALIDATION.txt for the precise test scope.
