# 💾 Maintenance, backup, restore, upgrade — v1.3.0
## Status & log
```bash
python3 scripts/manage.py status
python3 scripts/manage.py doctor
python3 scripts/manage.py logs
```
Ctrl+C pada log hanya keluar streaming. `stop` menghentikan services, data retained. `start` rebuild bila perlu dan start. Windows gunakan py -3. Worker heartbeat dianggap offline setelah lease timeout; job yang hilang lease menjadi RECOVERY_REQUIRED, retry hanya setelah periksa.
## Sebelum maintenance
Pastikan antrean job dan operasi agent kosong; pause n8n schedule dan upload. Pada host systemd yang memang menjalankan agent: `sudo systemctl stop tenrusl-control-agent.service`. Jangan gunakan stop sebagai cancel operation. Selesai dan terverifikasi: `sudo systemctl start tenrusl-control-agent.service`. Untuk agent foreground hentikan proses operator setelah queue kosong.

## Snapshot panel (SQLite)
Control Center → Backup: SQL/JSON logis manual/otomatis (jadwal 6–168 jam, default 24 jam; retensi tujuh snapshot otomatis). Restore menggunakan canonical JSON terpercaya lokal, cek hash, buat snapshot pre-restore dan transaksi; tidak menjalankan SQL arbitrary. Tidak mencakup video, settings, akun/sesi, model atau volume integrasi. PostgreSQL gunakan full backup CLI.

## Backup full CLI
```bash
python3 scripts/manage.py backup
```
Manager menghentikan panel/API/worker selama backup, menyalin factory_data ke data.tar + pg_dump bila PostgreSQL, lalu restart. Jalankan saat maintenance window; pastikan tidak ada upload CLI yang sedang berjalan dan n8n tidak menulis ke API. Archive zip **tidak terenkripsi**, enkripsi secara terpisah/off-site, verifikasi SHA256. .env dan N8N volume tidak disertakan; simpan .env/private credentials secara terpisah. Untuk n8n hentikan n8n terlebih dahulu, backup volume n8n_data dan encryption key, restore sesuai docs resmi. Caddy cert dan Ollama model dapat diprovision ulang.
Contoh off-site setelah rclone encrypted remote dikonfigurasi dan diuji:
```bash
rclone copy backups/ encrypted-remote:TenRusl/backups
rclone check backups/ encrypted-remote:TenRusl/backups --one-way
```
jangan simpan .env plaintext di Google Drive/cloud. Periksa kapasitas dan kelas penyimpanan/billing.
## Restore ke instalasi fresh, tidak overwrite otomatis
1. Verifikasi file archive berasal dari backup Anda, checksum dan mode DB cocok. Siapkan host/VM baru dengan project yang belum pernah start. Ekstrak source release yang sama.
2. `bash install.sh --profile lite --prepare-only` (atau --profile core jika backup PostgreSQL). Simpan/ganti .env secret lama secara aman jika diperlukan. Build image tanpa start: `docker compose -f compose.yml build`; jika postgres tambahkan -f deploy/compose.postgres.yml. Jangan initialize API sebelum restore.
3. `python3 scripts/manage.py restore PATH_BACKUP --confirm-fresh`. Restore memeriksa volume kosong dan database kosong; pada error jangan hapus data lama. Restore hanya data terpercaya; tidak ada merge/migrasi antar DB. Jika sebelumnya sudah start target, provision host/project yang benar-benar fresh.
4. Restore CLI sudah menghapus sesi lama. Login ulang, cek job history, preview, review, draft/render. Jangan mengulang restore pada target yang sudah terisi.
## Upgrade dan rollback
Backup + release lama + .env. Review changelog/schema, checkout release baru dan build di staging. `python3 scripts/manage.py upgrade` backup sebelum rebuild; tidak ada automatic transactional rollback lintas versi. Jika gagal, stop, gunakan release lama pada host fresh dan restore archive kompatibel. Jangan downgrade schema tanpa migrasi yang dirancang.
## Uninstall
`python3 scripts/manage.py uninstall` menghapus container/network, volume tetap. Untuk decommission permanen, backup dan test restore dulu, baru hapus volume project secara eksplisit melalui Docker (destruktif). Hapus cloud VM, disk, IP, snapshot yang tidak digunakan setelah verifikasi.

## Wajib periksa ruang sementara
Backup/restore full CLI membuat file sementara data.tar/database.dump dan ZIP. Pastikan TMPDIR (Linux) berada pada filesystem privat berkapasitas cukup, bukan tmpfs kecil.
~~~bash
mkdir -p "$HOME/tenrusl-private-tmp"
chmod 700 "$HOME/tenrusl-private-tmp"
TMPDIR="$HOME/tenrusl-private-tmp" python3 scripts/manage.py backup
~~~
Instabox: pilih direktori privat di /data yang benar-benar dapat ditulis operator. `--output` bisa menentukan tujuan ZIP. Jangan menggunakan restore/upgrade sebagai perintah install baru otomatis.
