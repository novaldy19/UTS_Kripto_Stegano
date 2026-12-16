TEKS_DUMMY = """
Laporan rekapitulasi nilai ujian tengah semester untuk mata kuliah kriptografi
dan steganografi disusun oleh bagian akademik dan dikirimkan kepada dosen
pengampu melalui jaringan kampus. Data ini bersifat rahasia karena memuat nama
mahasiswa, nomor induk, nilai tugas, nilai kuis, dan nilai ujian yang belum
diumumkan secara resmi. Apabila data tersebut disadap atau diubah oleh pihak
yang tidak berwenang, maka keputusan kelulusan mahasiswa dapat menjadi tidak
adil dan reputasi kampus dapat menurun. Oleh karena itu setiap pengiriman data
nilai harus dilindungi dengan enkripsi yang kuat, kunci yang dikelola dengan
baik, serta mekanisme pemeriksaan integritas yang dapat mendeteksi perubahan
sekecil apa pun. Selain data nilai, kampus juga menyimpan data penelitian dosen
yang sedang dalam proses pengajuan paten dan dokumen layanan administrasi
seperti surat keterangan aktif kuliah, transkrip sementara, dan berkas
pengajuan cuti akademik. Dokumen dokumen tersebut sering dikirim melalui surat
elektronik, aplikasi pesan, atau sistem informasi akademik yang dapat diakses
dari jaringan rumah mahasiswa yang tidak sepenuhnya tepercaya. Mahasiswa
pendidikan jarak jauh terutama sering mengakses layanan kampus dari jaringan
publik seperti kafe, perpustakaan umum, atau jaringan seluler bersama. Pada
kondisi seperti ini penyerang dapat melakukan penyadapan pasif, memalsukan
halaman masuk, atau mengubah isi paket data yang lewat. Kelompok kami merancang
solusi sederhana yang menggabungkan enkripsi simetris modern, penurunan kunci
dari kata sandi dengan garam acak, kode autentikasi pesan, dan steganografi
pada citra sebagai lapisan penyembunyian tambahan. Seluruh pengujian dilakukan
dengan data dummy milik kelompok sendiri dan tidak menyentuh sistem kampus
maupun sistem milik pihak lain. Hasil pengujian dicatat dalam tabel dan
dibandingkan untuk menilai kelebihan serta kekurangan setiap metode yang
digunakan dalam proyek ini.
"""

PESAN_NILAI = (
    "REKAP NILAI UTS (DUMMY) | NIM 2404XXXX001 | Nama: Nanang Mulyana | Nilai: 87\n"
    "NIM 2404XXXX002 | Nama: M.Fatkhul Karim | Nilai: 74\n"
    "NIM 2404XXXX003 | Nama: Vincent | Nilai: 91\n"
    "NIM 2404XXXX004 | Nama: Noval | Nilai: 88\n"
)
