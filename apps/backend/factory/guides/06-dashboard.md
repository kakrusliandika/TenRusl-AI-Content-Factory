# Web panel Rust
Panel dibuat seluruhnya melalui Rust WASM dan web-sys DOM APIs; Rust Axum menangani routing dan streaming ke backend. WASM-bindgen menghasilkan binding JS untuk kompatibilitas browser; tidak ada source React/TS/HTML manual. CSS berada di konstanta Rust.
## Navigasi
- Ringkasan: queue, review, approval, publikasi dan worker online
- Proyek baru: brief, naskah, 5 prompt, sumber, bahasa ID/EN, mode draft yang tersedia
- Antrean: status dan progress
- Pusat review: pilih job, naskah, preview 16:9/9:16, QC, subtitle, revisi/approval, jadwal export, paket publikasi
- Publikasi: pilih job disetujui, catat ID posting manual
- Sistem & worker: tipe database, disk volume, heartbeat, CPU/RAM cgroup worker (bila tersedia), status job
- Log aktivitas: event job dan keamanan dasar
- Panduan: langkah operasi
Toggle ID/EN dan system/dark/light disimpan dalam browser. Beberapa label teknis tetap English. Panel responsif; tampilan native browser dari DOM, bukan canvas; keyboard/form accessibility dipertahankan.
## Operasional
Login dengan akun admin generated saat install. Tidak ada pendaftaran publik. Jangan berikan kredensial pada editor eksternal tanpa mekanisme role. Untuk service start/stop/upgrade/backup gunakan scripts/manage.py; tidak ada web shell atau Docker socket. Rencana multi-server monitoring, graphs CPU/RAM dan OAuth dashboard belum tersedia.
## Approval detail
Naskah harus disetujui sebelum worker render. Draft video ditinjau manual secara teknis/editorial. Checkbox konfirmasi wajib. Review otomatis tidak membuktikan hak penggunaan atau fakta. Waktu ekspor menggunakan datetime browser dan epoch; jika belum due, paket tidak bisa diunduh. Tidak ada otomatis publish. Export zip menyimpan video, SRT, script, quality.json dan metadata.
