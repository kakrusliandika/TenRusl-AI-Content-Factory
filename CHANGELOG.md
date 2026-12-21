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
