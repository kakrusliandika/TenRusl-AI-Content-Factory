# 📤 Publikasi resmi v1.3.0
## Manual export untuk 6 platform
YouTube landscape/Shorts vertical, TikTok, Facebook, Instagram, Threads, SnackVideo. Approval + jadwal harus due. Paket berisi MP4, SRT, script, QC, metadata. Video H.264/AAC bukan jaminan lolos setiap durasi/caption/rasio platform. Sesuaikan sebelum upload, periksa izin musik/gambar/voice.
1. Buka project Approved, ekspor target platform.
2. Ekstrak ZIP, preview final. Unggah melalui Studio/app resmi platform dengan user yang memiliki hak. Gunakan caption dan privacy yang benar.
3. Setelah publikasi nyata berhasil, catat ID/URL di dashboard. Catatan manual tidak membuktikan upload API. Unique per job/platform, buat job baru untuk post lain.
## YouTube private upload via CLI (opsional)
Referensi https://developers.google.com/youtube/data/guides/using_resumable_upload_protocol dan https://developers.google.com/youtube/data/guides/uploading_a_video.
- Google Cloud Console → project → enable YouTube Data API v3 → OAuth consent screen → OAuth client yang sesuai. Dapatkan OAuth access token dari flow resmi dengan scope youtube.upload, atas akun channel Anda. Jangan masukkan client secret/token ke source, log, shell history atau n8n export. Token expiring, bukan refresh otomatis.
- Approval video terlebih dahulu. Copy job ID dari path API/lihat response /api/jobs (admin). Job schedule harus due. Upload private hanya dilakukan dengan perintah eksplisit. Di host shell:
```bash
read -rs YOUTUBE_ACCESS_TOKEN; echo; export YOUTUBE_ACCESS_TOKEN
docker exec -i -e YOUTUBE_ACCESS_TOKEN tenrusl-factory-worker-1 python -m factory.youtube JOB_ID --variant landscape --confirm-private-upload
unset YOUTUBE_ACCESS_TOKEN
```
Verifikasi nama container aktual dengan manager status. Perintah docker exec menarget worker yang sedang berjalan, sehingga tidak melewatkan overlay aktif. Worker tidak memiliki token secara default. CLI reserve unique record sebelum request, tidak retry otomatis bila hasil meragukan; lihat YouTube Studio untuk verifikasi. Jika UPLOADING/RECOVERY_REQUIRED, **jangan upload ulang membabi buta**. Admin harus rekonsiliasi secara manual; belum ada UI rekonsiliasi record ambiguous. Upload private tidak menjamin izin tayang publik; audit Google API dan pengaturan channel berlaku. Uji mock di tests; tidak ada upload nyata pada validasi ini.
## TikTok, Meta, SnackVideo
TikTok resmi: https://developers.tiktok.com/doc/content-sharing-guidelines/ dan https://developers.tiktok.com/doc/content-posting-api-get-started/. Direct Post memiliki audit dan pembatasan internal/private utility; jangan bypass. Facebook/Instagram/Threads official Meta Developers https://developers.facebook.com/ memerlukan permission per use case dan OAuth. SnackVideo menggunakan manual export karena API resmi belum divalidasi. Jangan pakai private API atau browser bot untuk menghindari aturan. Analytics belum otomatis; referensi posting manual saja.

Control Center menampilkan integrasi storage/publisher sebagai status/konfigurasi atau panduan; tidak menyediakan otomatis OAuth/upload untuk semua provider. Tidak ada perubahan jadwal atau publikasi otomatis oleh MCP/n8n.
