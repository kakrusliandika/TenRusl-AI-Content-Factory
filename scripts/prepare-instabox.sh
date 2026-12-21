#!/usr/bin/env bash
# Fresh deployment helper. Never chown or overwrite existing directories.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
mountpoint -q /data || { echo '/data must be a separate mounted filesystem'; exit 1; }
[[ "$(id -u)" != 0 ]] || { echo "Run as Docker operator"; exit 1; }
test -f .env || { echo "Run install.sh --prepare-only first"; exit 1; }
create(){ if [[ ! -e "$1" ]]; then sudo install -d -o "$2" -g "$3" -m "$4" "$1"; fi; }
base=/data/tenrusl-factory
create "$base" "$(id -u)" "$(id -g)" 0750
create "$base/runtime" 10001 10001 0750
create "$base/services" "$(id -u)" "$(id -g)" 0750
create "$base/services/n8n" 1000 1000 0700
create "$base/9router" 1000 1000 0700
create "$base/freellmapi" 1000 1000 0700
create "$base/services/searxng" "$(id -u)" "$(id -g)" 0750
create "$base/services/searxng/config" 977 977 0750
create "$base/services/searxng/cache" 977 977 0750
create "$base/services/ollama" 0 0 0750
create "$base/models" "$(id -u)" 10001 2750
for kind in assistant piper whisper llama; do create "$base/models/$kind" "$(id -u)" 10001 2750; done
# Fail clearly if an older root-owned tree blocks the operator; do not rewrite it.
if [[ ! -x "$base" || ! -w "$base/models" || ! -x "$base/models" ]]; then
    echo "HOLD: Operator cannot traverse/write model path. Review existing ownership manually; no recursive chown."
    exit 1
fi
echo "Directories prepared; no existing files changed."
echo "For FRESH install only set FACTORY_INSTABOX_BIND=true and FACTORY_MODELS_DIR=$base/models in .env."
echo "Existing named volumes cannot be retargeted silently. Review backup and existing overrides first."
