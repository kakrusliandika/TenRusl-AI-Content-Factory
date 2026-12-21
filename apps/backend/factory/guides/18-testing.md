# 🧪 Development dan test v1.3.0
## Native backend
Python 3.12, FFmpeg, FFprobe, font DejaVu Sans, espeak-ng (opsional). Jangan jalankan dengan data production.
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.lock
pip check
PYTHONPATH=apps/backend python -m unittest discover -s tests -v
```
PostgreSQL integration: buat database dedicated kosong yang BOLEH dihapus data testnya. Set TEST_POSTGRES=1 dan DATABASE_URL=postgresql://... pada DB test, ulangi unittest. Test suite membersihkan table test; **jangan gunakan production**.
## Rust panel
```bash
rustup toolchain install 1.100.1 --profile minimal --target wasm32-unknown-unknown
rustup default 1.100.1
cargo install wasm-bindgen-cli --version 0.2.100 --locked
cd apps/panel
cargo build --locked -p factory-panel-ui --target wasm32-unknown-unknown --release
wasm-bindgen --target web --no-typescript --out-dir dist target/wasm32-unknown-unknown/release/factory_panel_ui.wasm
cargo build --locked -p factory-panel-server
cd ../..
```
Generated WASM binaries deliberately omitted; Docker rebuilds source. No npm needed. For browser test:
```bash
pip install playwright
python -m playwright install chromium
python tests/browser_smoke.py
python tests/browser_control.py
node --test tests/test_operation_state.mjs
```
Use CHROMIUM_BINARY path if installed via system. PANEL_BINARY override optional. Test creates isolated temp data and launches API/worker/panel on loopback. It does not upload real videos. 
## Container / deployment acceptance
- Gunakan installer --check-only lalu install pada staging. Manager config-check memvalidasi semua overlay aktif; tes build dan restart pada target architecture; inspect logs. Hindari --no-cache bila storage terbatas.
- Repeat full pipeline on Linux AMD64/ARM64, Windows WSL2/Desktop, macOS Intel/ARM64. Validate restart, TTS, export, unauthorized, cancel and lease recovery.
- Verify PostgreSQL, n8n import, Ollama path independently; test backup/restore fresh host including n8n volume and credentials separately.
- Validate HTTPS/cookie/proxy, SSH firewall and external ports on each provider. Run image vulnerability scan and dependency audit. Check disk pressure, malformed inputs, concurrent duplicate jobs, upload failure semantics.
- Smoke test own OAuth account privately only with explicit permission. Check policies and legal rights. Never claim public upload success based on mock test.
- Pass security, load, accessibility, browser and platform testing before declaring production.

Native dev run after building the panel (Linux/macOS/WSL; use test-only password and separate directory):
```bash
export PYTHONPATH=apps/backend
export FACTORY_DATA="$PWD/data-dev"
export ADMIN_PASSWORD='local-development-only-password'
# terminal 1:
python3 -m uvicorn factory.api:app --host 127.0.0.1 --port 8000
# terminal 2, same PYTHONPATH and FACTORY_DATA:
python3 -m factory.worker
# terminal 3 (from root):
FACTORY_API=http://127.0.0.1:8000 PANEL_BIND=127.0.0.1:8080 apps/panel/target/debug/factory-panel-server
```
Open http://localhost:8080. Never use the example password in production. Build scripts: scripts/build-panel.sh or scripts/build-panel.ps1.

## Docs/deploy regression gate
`python -m unittest discover -s tests -p test_deployment_docs.py -v` memeriksa docs embedded, referensi deployment dan konfigurasi. GitHub CI menjalankan merge Compose config pada fixture terisolasi tanpa start/pull. Validasi config bukan live deployment.
