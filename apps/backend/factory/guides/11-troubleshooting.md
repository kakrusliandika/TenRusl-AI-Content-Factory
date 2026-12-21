# Troubleshooting
| Gejala | Diagnosa dan tindakan |
|---|---|
| Docker command not found | Ikuti panduan OS, install Engine/Compose atau Desktop. |
| Docker permission denied | Pastikan runtime aktif, user admin terpercaya di group Docker, login ulang. |
| Rust build gagal | Cek internet ke crates.io/static.rust-lang.org, ruang disk, target wasm, Cargo.lock. Pastikan wasm-bindgen CLI 0.2.100 sesuai crate. |
| Blank panel | DevTools network /assets/factory_panel_ui.js & .wasm, MIME application/wasm, CSP wasm-unsafe-eval; reload. |
| 502 | API belum healthy, lihat logs/status. Panel proxy hanya internal. |
| Login gagal | manager credentials; global throttle 5 menit; COOKIE_SECURE=true memerlukan HTTPS. |
| Port bentrok | Set LOCAL_PORT pada .env, start; jika mode VPS port 80/443 harus kosong. |
| Worker offline | Logs worker; database availability; lease; restart service setelah backup. |
| Render gagal | Error job, ffmpeg/ffprobe, font, disk, resource. Retry mengembalikan ke review. |
| Audio diam | TTS_MODE=off atau espeak tidak ada; QC voice=silent. Gunakan auto/required dan periksa audio. |
| Local AI tidak tersedia | Model belum pull, nama salah, memory; nonaktifkan Ollama atau gunakan template. |
| Export 409 | Belum approve atau jadwal belum due. |
| Upload uncertain | Jangan retry; periksa YouTube Studio, rekonsiliasi record secara manual. |
| DNS/TLS gagal | Periksa A/AAAA, security group, domain, port 80/443; Caddy log. |
| Archive restore gagal | Mode DB/schema tidak cocok, target bukan fresh, checksum salah. Jangan hapus volume lama. |
| Codespaces berhenti | Buka kembali, worker restore/lease recovery; backup sebelum rebuild. |
