---
name: factory-automation
description: Create and inspect a scoped TenRusl draft with the local Factory CLI or MCP bridge. Never approve or publish automatically.
---
# TenRusl Factory automation
Use only a local loopback panel or an authenticated SSH tunnel. Check health first.
Obtain the automation token privately from the operator and provide it in the
environment, never in a command line argument, chat, workflow export or log.
Use factory_health and factory_job_status for reads. For draft creation, get
explicit approval of the title and brief; generate a unique stable idempotency
key and reuse it for the same request only. Call factory_create_draft with
confirm=true. If the response is uncertain, inspect status/history before
retrying. Human review is mandatory for render and publication.

### Deployment v1.3.0
Gunakan endpoint dashboard loopback (atau SSH tunnel privat), periksa health terlebih dahulu. Jangan menyimpan token di skill, log, atau repo. App Manager host agent bukan tool MCP. Lihat docs/22-profiles-integrations.md dan docs/23-deployment-reference.md pada root source.
