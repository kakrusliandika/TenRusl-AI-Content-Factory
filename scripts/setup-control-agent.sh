#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
[[ $(id -u) != 0 ]] || { echo "Run as existing non-root Docker operator"; exit 1; }
docker info >/dev/null
test -f .env || { echo "Run install --prepare-only first"; exit 1; }
umask 077
test -e monitor.env || touch monitor.env
chmod 600 .env monitor.env
sudo install -d -o "$(id -u)" -g 10001 -m 2750 control-spool
sudo install -d -o "$(id -u)" -g 10001 -m 2770 control-spool/requests
sudo install -d -o "$(id -u)" -g 10001 -m 2750 control-spool/status
echo "Spool ready. Start agent: python3 scripts/control_agent.py"
echo "Keep agent running via systemd or a dedicated terminal. No Docker socket in API."
if [[ ${1:-} == --systemd ]]; then
    root="$(pwd -P)"
    user="$(id -un)"
    [[ "$root" =~ ^/[A-Za-z0-9_./-]+$ && "$user" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "Unsupported path/user for unit; start foreground."; exit 1; }
    tmp="$(mktemp)"
    trap 'rm -f "$tmp"' EXIT
    cat > "$tmp" <<UNIT
[Unit]
Description=TenRusl restricted host control agent
After=docker.service
Requires=docker.service

[Service]
Type=simple
User=$user
WorkingDirectory=$root
ExecStart=/usr/bin/python3 $root/scripts/control_agent.py
Restart=on-failure
RestartSec=5
UMask=0027
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
UNIT
    sudo install -m 0644 "$tmp" /etc/systemd/system/tenrusl-control-agent.service
    sudo systemctl daemon-reload
    sudo systemctl enable --now tenrusl-control-agent.service
    sudo systemctl status --no-pager tenrusl-control-agent.service
fi
