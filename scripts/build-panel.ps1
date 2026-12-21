$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '../apps/panel')
& cargo build --locked --target wasm32-unknown-unknown -p factory-panel-ui --release
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& wasm-bindgen --target web --no-typescript --out-dir dist target/wasm32-unknown-unknown/release/factory_panel_ui.wasm
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& cargo build --locked -p factory-panel-server
exit $LASTEXITCODE
