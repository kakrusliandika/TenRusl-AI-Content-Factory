# 🔒 Keamanan v1.3.0
- Secret random di .env; jangan commit; Unix chmod 600; Windows ACL user. Admin password minimum 16 karakter. Rotasi password di Control Center → Security menggunakan password saat ini dan password baru minimal 16 karakter; semua sesi dicabut. Setelah rotasi bootstrap .env tidak berlaku. Single-admin, tidak ada RBAC/MFA internal. Untuk deployment publik gunakan trusted network/VPN dan reverse proxy dengan additional auth bila diperlukan.
- HTTPS reverse proxy, cookie HttpOnly, SameSite Strict, Secure pada mode vps; session digest di database, expiry 12 jam. CSRF custom header, tidak ada permissive CORS. Login throttling persisten global (10 gagal/5 menit); kemungkinan DoS global. Tambahkan upstream rate-limit/WAF jika publik.
- Axum proxy batasi request ke 150KB. Backend input divalidasi Pydantic, job queue terbatas. Rendering command array tanpa shell, text media via Pillow, path output server-generated, file allowlist, ffprobe QC. File sumber URL tidak di-fetch. No Docker socket, no shell endpoint. API private; n8n credential tidak boleh admin.
- Wajib review image tag/digest, vulnerability scan Docker dan Cargo/Python dependencies; tag base OS updates tidak immutable, lockfile pin package version. Proyek belum lulus pentest/scan image.
- Database, backup, snapshots mengandung content, session hashes dan metadata; enkripsi backup di luar aplikasi; akses hanya admin. Gunakan off-site storage (rclone encrypted remote jika dipersiapkan pengguna). Jangan simpan secrets di prompt.
- Konten legal, sumber, suara dan fakta diperiksa manusia. Tidak ada voice cloning otomatis.
- Jika kejadian kebocoran: stop public access, rotasi password aktif via panel, rotasi automation token dan token upstream secara terkontrol, recreate service pengguna token, revoke sessions, inspect volume and logs, restore clean backup, test ulang.

## Boundary agen dan koneksi
- Host agent berhak Docker (root-equivalent), bukan sandbox privilege rendah. Direktori spool privat, request tanpa secret, allowlist fixed actions, jangan memberi write source/agent kepada pihak lain. Jangan expose Docker socket/API internal.
- Dialog menyimpan token gateway/n8n secara privat; n8n key terpisah dari bearer automation. Endpoint integrasi yang dikelola fixed. HTTP 200 hanya koneksi. Tidak ada prompt mentah atau credential ke AI diagnosis; external inference diblokir.
- Default loopback; Docker sebelum 28.0.0 memiliki caveat L2. Referensi https://docs.docker.com/engine/network/port-publishing/ dan https://docs.docker.com/engine/security/. Review firewall cloud/host, TLS, dan akses admin.
- Tidak ada klaim bebas CVE; scan dependency/image serta audit secret dan uji ulang sebelum production.
