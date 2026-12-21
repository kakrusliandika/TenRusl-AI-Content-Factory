# 1.1.0 — Control Center and stability (release candidate)
- Backend service registry, periodic real network probes with timeout/no redirects, state transition logs, runtime probes and 64-item catalog.
- Rust panel integration registry, dashboard URLs, core installation readiness and embedded guides, error log view, pagination, DB aggregate counts, stale selection protection, theme changes without replacing form.
- Optional Compose overlays for 9Router and FreeLLMAPI requiring operator-reviewed image and credentials; explicit local-only generation policy (external gateways monitor-only).
- Manifest SHA256 required before new approval, free disk floor, offline safe orphan GC command; credential-bound sessions.
- Installer diagnostics and persistent sanitized host operation events; backup partial mode 0600, SHA256 output, restored session deletion.
- 6 backend integration tests; docs and workflow status catalog.
- V1.0 WASM binaries removed; rebuild required. Not a production certification. See VALIDATION.md.
