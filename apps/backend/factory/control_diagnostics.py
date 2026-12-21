"""Fixed error categories and human-reviewed recommendations; no execution."""
RULES={
 "STORAGE":("Penyimpanan tidak cukup","Periksa df -h / /data dan docker system df. Simpan model di disk data; jangan prune volume atau image aktif. Sisakan minimal 3 GiB root dan 2 GiB data."),
 "MEMORY":("Memori tidak cukup","Periksa free -h dan docker stats. Hentikan komponen opsional yang tidak dipakai; jalankan satu job sekaligus. Jangan mengandalkan swap sebagai RAM inferensi."),
 "PERMISSION":("Izin akses ditolak","Periksa id, kepemilikan direktori bind mount dan UID container. Gunakan izin minimum. Jangan chmod 777 atau chmod 666 socket Docker."),
 "PORT":("Port telah digunakan","Periksa ss -ltnp pada host yang benar. Pilih port loopback lain atau hentikan hanya proses yang memang Anda kelola. Periksa ulang SSH forwarding."),
 "IMAGE":("Image tidak tersedia atau tidak kompatibel","Periksa arsitektur uname -m, digest resmi dan akses registry. Jangan mengganti dengan latest atau sumber tidak dikenal."),
 "CHECKSUM":("Verifikasi integritas gagal","Jangan memakai file yang gagal checksum. Verifikasi revision, SHA256/LFS dan ruang disk lalu unduh ulang melalui installer terpercaya."),
 "AUTH":("Autentikasi diperlukan","Verifikasi token melalui halaman pengaturan yang relevan. Jangan menyalin rahasia ke log; rotasi token yang pernah terungkap."),
 "DOCKER":("Daemon Docker tidak siap","Periksa docker info, docker compose version dan systemctl status docker. Pastikan operator berwenang mengakses daemon lokal."),
 "NETWORK":("Koneksi atau resolusi DNS gagal","Periksa DNS, egress HTTPS, koneksi registry dan endpoint internal. Jangan mematikan verifikasi TLS."),
 "HEALTH":("Service tidak sehat atau belum siap","Periksa status container, log lokal yang sudah disanitasi dan dependency. Tunggu readiness; hindari restart berulang tanpa diagnosis."),
 "CONFIG":("Konfigurasi belum memenuhi syarat","Periksa Compose config --quiet (jangan tampilkan secret), variabel wajib dan panduan komponen."),
 "INTERRUPTED":("Operasi terputus","Periksa kondisi aktual container sebelum mengulangi tindakan. Agen tidak me-replay operasi secara otomatis."),
 "UNKNOWN":("Penyebab belum terkonfirmasi","Baca log tahapan dan periksa CPU, RAM, disk, jaringan dan izin. Gunakan diagnosis sebagai hipotesis, bukan bukti.")
}
def classify(message):
    m=message.lower()
    for code,words in (
      ("STORAGE",("storage gate","data storage","no space","reserve","disk","data volume free")),
      ("MEMORY",("ram gate","out of memory","oom","insufficient available memory")),
      ("PERMISSION",("permission denied","izin","not writable")),
      ("PORT",("address already in use","port already")),
      ("CHECKSUM",("checksum","sha256","integrity","pinned model metadata")),
      ("AUTH",("unauthorized","authentication","401","403")),
      ("IMAGE",("manifest unknown","no such image","architecture","image digest")),
      ("DOCKER",("docker daemon","docker not ready")),
      ("NETWORK",("network","dns","connection","urlerror")),
      ("HEALTH",("unhealthy","health","readiness","timeout")),
      ("CONFIG",("compose","configuration","required","invalid","set ollama_model"))):
        if any(w in m for w in words): return code
    return "UNKNOWN"
