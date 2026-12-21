#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../apps/panel"
cargo build --locked --target wasm32-unknown-unknown -p factory-panel-ui --release
wasm-bindgen --target web --no-typescript --out-dir dist target/wasm32-unknown-unknown/release/factory_panel_ui.wasm
cargo build --locked -p factory-panel-server
