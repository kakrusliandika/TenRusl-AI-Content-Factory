# 1.1.0 — Control Center and stability (release candidate)
- Backend service registry, periodic real network probes with timeout/no redirects, state transition logs, runtime probes and 64-item catalog.
- Rust panel integration registry, dashboard URLs, core installation readiness and embedded guides, error log view, pagination, DB aggregate counts, stale selection protection, theme changes without replacing form.
- Optional Compose overlays for 9Router and FreeLLMAPI requiring operator-reviewed image and credentials; explicit local-only generation policy (external gateways monitor-only).
- Manifest SHA256 required before new approval, free disk floor, offline safe orphan GC command; credential-bound sessions.
- Installer diagnostics and persistent sanitized host operation events; backup partial mode 0600, SHA256 output, restored session deletion.
- 6 backend integration tests; docs and workflow status catalog.
- V1.0 WASM binaries removed; rebuild required. Not a production certification. See VALIDATION.md.

## 1.2.0-rc.1 — Control Center
- Restricted host queue, progress/error modal, history and resource gates.
- Service lifecycle and pinned model downloads; external integrations require review/configuration.
- SQLite SQL/JSON snapshots, schedule and guarded restore, admin password rotation.
- Reverify artifacts at consumption, fixed gateway monitor credential configuration.
- Existing Rust production UI preserved; a lightweight same-origin HTML/CSS/JS extension. Rust rebuild and live deployment validation pending.

## 1.2.0-rc.2 — Smart Installer + Local AI Troubleshooting
- One-command Linux VPS preflight, core startup, systemd restricted agent and queued local assistant setup.
- Pinned CPU llama.cpp, verified small Qwen GGUF, internal isolated network, no external inference.
- Automatic advisory diagnosis in operation modal; bounded categorical context, rule-based fallback.
- Icon-rich README/guide, deployment prerequisites per OS, explicit hold/upgrade procedure.
- RC: deployment and real model inference still require staging validation.

## 1.2.0-rc.3 — Flat Vector Control Center + Operation Reliability
- Consistent blue/lavender/mint flat-vector UI across Rust production pages and App Manager; original local SVG; no CDN or framework additions.
- Grouped component catalog with counts, storage/resource cards, navigational deep links, batch selection capped at eight, redesigned SQL/JSON backup/restore, security, documentation and operation history.
- Stage progress, bounded retry on missing operation status, resumption without duplicate submission, safe log preservation, failed/interrupted diagnostics.
- Host/API spool handoff: private directory traversal, no-secret readable request mode, status before unlink, stable rejection history and queued operation history.
- New API and JS transition regression tests; browser and Rust build are required release gates, not yet executed locally. Generated outdated WASM binaries omitted.

## 1.3.0 — Profiles, automation and integration control
- Six profiles (mini, lite, core compatibility, standard, full-ai, full-components), cumulative root/data/RAM/CPU preflight and explicit prerequisite/partial status.
- Shared capacity planner for host and admin-only panel, including selected-component preflight; separate filesystem estimates and no auto-prune.
- n8n fixed internal API key, sanitized workflow list, inactive starter import without silent duplicate overwrite; internal gateway credentials restricted.
- Local bounded Factory CLI, legacy compatible MCP stdio bridge, and automation skill; scoped token, explicit draft confirmation, no host shell or publish tool.
- New profile, connectivity and automation views; configuration dialogs, original SVG illustrations and icon set, responsive CSS, inherited RC.3 operation recovery and SQLite snapshots.
- Source package version bump and updated deployment guides, 17 new offline regression tests. Docker/real browser/Rust/postgres/live n8n and model acceptance still required.

### v1.3.0 — dokumentasi dan deployment synchronization
- Seluruh panduan aktif OS, VPS/cloud, Codespaces, install/profile, operasi dan security ditinjau; embedded guides sama byte-for-byte.
- Compose overlay reference, bounded PostgreSQL/Caddy logging/resource, timezone n8n, fresh Instabox model path, manager config-check dan CI deployment regressions.
- Versi aplikasi tetap 1.3.0; audit historis dipertahankan. Live deployment masih release gate.
