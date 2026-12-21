# Local CLI & MCP
CLI: python3 scripts/factory_cli.py --port 8000 health
Set FACTORY_CLI_PORT and FACTORY_AUTOMATION_TOKEN in the MCP client's private environment.
Use the absolute path to scripts/factory_mcp.py as the argument to python3 in your
MCP client stdio configuration. Supports the 2025-11-25 compatibility protocol;
no HTTP listener, arbitrary shell, admin tools or remote installation.

### Deployment v1.3.0
Gunakan endpoint dashboard loopback (atau SSH tunnel privat), periksa health terlebih dahulu. Jangan menyimpan token di skill, log, atau repo. App Manager host agent bukan tool MCP. Lihat docs/22-profiles-integrations.md dan docs/23-deployment-reference.md pada root source.
