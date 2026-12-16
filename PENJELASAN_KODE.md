# Penjelasan Kode UTS Kriptografi dan Steganografi

Dokumen ini menjelaskan setiap file Python di folder `uts_kripto`. Nomor baris mengikuti versi kode tanpa komentar.
Setiap anggota cukup mempelajari bagiannya sendiri dan `data_dummy.py`, tetapi sebaiknya membaca semuanya sekilas.

| File | Pemegang | Soal |
|---|---|---|
| data_dummy.py | Semua | Data bersama |
| soal2a_vigenere.py | B | Soal 2a |
| soal2b_aes_gcm.py | A | Soal 2b |
| soal3_stego_lsb.py | C | Soal 3 |
| soal4_kdf_hmac.py | D | Soal 4 |

Cara menjalankan (dari dalam folder `uts_kripto`, setelah `venv\Scripts\activate`):

```
python soal2a_vigenere.py
python soal2b_aes_gcm.py
python soal3_stego_lsb.py            (atau: python soal3_stego_lsb.py fotoku.png)
python soal4_kdf_hmac.py
```

---

## 1. data_dummy.py (semua anggota)

File ini bukan program, hanya tempat menyimpan data palsu yang dipakai skrip lain.

| Baris | Nama | Isi |
|---|---|---|
| 1 sampai 28 | `TEKS_DUMMY` | Teks bahasa Indonesia sekitar 1.650 huruf tentang pengiriman data nilai kampus. Dipakai Soal 2a karena analisis frekuensi butuh teks yang panjang. |
| 30 sampai 34 | `PESAN_NILAI` | Rekap nilai palsu 3 mahasiswa (NIM disamarkan XXXX). Dipakai Soal 2b, 3, dan 4. |

Skrip lain mengambil data ini dengan `from data_dummy import ...`. Jika isinya diubah, hasil semua soal ikut berubah, jadi ubah sekali saja dan beri tahu seluruh kelompok.

---

## 2. soal2a_vigenere.py (Anggota B)

**Tujuan:** mengenkripsi teks dengan Vigenere, lalu membuktikan bahwa kuncinya bisa ditemukan **tanpa diketahui sebelumnya**, hanya dari ciphertext.

### Bagian awal (baris 1 sampai 23)

- `import ...`: memanggil library. `Counter` untuk menghitung huruf, `matplotlib` untuk membuat grafik.
- `ALFABET`: 26 huruf A sampai Z.
- `OUT = "output"` dan `os.makedirs(...)`: membuat folder `output` untuk menyimpan grafik.
- `PROFIL_ID` (baris 16 sampai 23): perkiraan persentase kemunculan setiap huruf dalam bahasa Indonesia. Huruf A paling sering (sekitar 19%), disusul N, I, E. Angka-angka ini lalu dinormalisasi agar totalnya 1. Profil ini dipakai sebagai "pembanding" saat menebak kunci.

### Fungsi-fungsi

| Baris | Fungsi | Cara kerja |
|---|---|---|
| 25 | `bersihkan(teks)` | Mengubah teks jadi huruf kapital dan membuang spasi, angka, tanda baca. |
| 28 | `vigenere(teks, kunci, dekripsi)` | Setiap huruf digeser sejauh posisi huruf kunci. Huruf kunci dipakai bergantian: huruf ke-0 memakai kunci[0], huruf ke-6 memakai kunci[0] lagi (untuk kunci 6 huruf). Rumus: C = (P + K) mod 26. Untuk dekripsi, geserannya dibalik (negatif). |
| 38 | `index_of_coincidence(teks)` | Menghitung peluang dua huruf yang diambil acak dari teks adalah huruf yang sama. Teks bahasa alami punya IC tinggi (sekitar 0,08 untuk bahasa Indonesia), teks acak rendah (sekitar 0,038). |
| 45 | `kasiski(ct)` | Mencari potongan 3 huruf (trigram) yang muncul berulang di ciphertext, lalu mencatat jaraknya. Pengulangan itu biasanya terjadi karena kata yang sama terenkripsi dengan posisi kunci yang sama, sehingga jaraknya merupakan kelipatan panjang kunci. Fungsi ini lalu menghitung faktor yang paling sering muncul. |
| 60 | `tebak_panjang_kunci(ct)` | Mencoba panjang kunci m = 1 sampai 16. Untuk setiap m, ciphertext dipecah menjadi m kolom (huruf ke-0, m, 2m, ... masuk kolom 0, dan seterusnya), lalu dihitung rata-rata IC kolom. Jika m benar, setiap kolom hanya teks biasa yang digeser, sehingga IC-nya tinggi seperti bahasa alami. |
| 68 | `chi_square(kolom, geser)` | Mengukur seberapa jauh frekuensi huruf sebuah kolom (setelah dianggap digeser sejauh `geser`) dari profil bahasa Indonesia. Makin kecil nilainya, makin cocok. |
| 78 | `pulihkan_kunci(ct, m)` | Untuk setiap kolom, coba 26 pergeseran dan pilih yang chi-square-nya paling kecil. Pergeseran itu adalah huruf kunci untuk kolom tersebut. |
| 86 | `grafik_frekuensi(...)` | Membuat dua grafik batang: frekuensi huruf plaintext dan ciphertext, disimpan ke `output/soal2_frekuensi_vigenere.png`. |

### Fungsi `main()` (baris 103 sampai akhir)

1. Membaca kunci dari variabel lingkungan `VIGENERE_KEY_DEMO`. Kalau kosong, memakai `"KAMPUS"`.
2. Mengenkripsi teks dummy, lalu memastikan dekripsi dengan kunci benar menghasilkan teks semula (`assert`).
3. Mencetak IC plaintext, IC ciphertext, dan IC acak sebagai pembanding.
4. Menjalankan uji Kasiski.
5. Menampilkan rata-rata IC untuk m = 1 sampai 16. Panjang kunci dipilih sebagai **m terkecil yang IC-nya minimal 90% dari IC tertinggi**. Alasannya, kelipatan panjang kunci (12, 18) juga memberi IC tinggi, jadi yang terkecil adalah panjang sebenarnya.
6. Memulihkan kunci, mendekripsi, dan menghitung persentase kecocokan dengan plaintext asli.
7. Menyimpan grafik.

### Pertanyaan yang mungkin muncul saat presentasi

- **Mengapa Vigenere bisa dibobol?** Karena kuncinya berulang. Setiap kolom hanyalah Caesar cipher biasa yang masih membawa pola huruf bahasa Indonesia.
- **Apa itu IC?** Ukuran seberapa "tidak acak" sebuah teks. Dipakai untuk menemukan panjang kunci.
- **Bagaimana agar Vigenere lebih kuat?** Kunci sepanjang pesan dan benar-benar acak (one-time pad), tetapi itu tidak praktis. Solusi modernnya adalah AES.

---

## 3. soal2b_aes_gcm.py (Anggota A)

**Tujuan:** mengenkripsi pesan dengan AES-256-GCM memakai library resmi, lalu membuktikan bahwa data yang diubah pasti ditolak.

### Bagian awal (baris 1 sampai 8)

- `from cryptography.hazmat.primitives.ciphers.aead import AESGCM`: library **pyca/cryptography**, library kriptografi Python yang terverifikasi dan dipakai luas. Soal melarang implementasi AES buatan sendiri, karena itu kita memakai library ini.
- `InvalidTag`: jenis error yang muncul ketika pemeriksaan keaslian data gagal.

### Fungsi-fungsi

| Baris | Fungsi | Cara kerja |
|---|---|---|
| 10 | `sidik_jari(kunci)` | Mengambil 16 karakter pertama dari hash SHA-256 kunci. Dipakai agar kita bisa menunjukkan "identitas" kunci di layar **tanpa menampilkan kunci aslinya**. |
| 13 | `enkripsi(kunci, plaintext, aad)` | Membuat **nonce acak 12 byte (96 bit)** yang baru setiap kali, lalu mengenkripsi. Hasil `encrypt` = ciphertext + **tag 16 byte** di ujungnya. |
| 18 | `dekripsi(...)` | Membuka ciphertext. Sebelum mendekripsi, GCM memeriksa tag. Jika ciphertext, AAD, kunci, atau nonce tidak cocok, langsung muncul `InvalidTag`. |
| 21 | `uji(nama, fungsi)` | Fungsi bantu: menjalankan satu percobaan dekripsi, lalu mencetak DITERIMA atau DITOLAK. |

### Fungsi `main()` (baris 28 sampai akhir)

1. **Membuat kunci 256 bit acak** dengan `AESGCM.generate_key(bit_length=256)`.
2. **AAD** (Additional Authenticated Data): header berisi prodi, semester, jenis dokumen. AAD tidak dienkripsi (boleh terbaca), tetapi ikut diperiksa keasliannya.
3. Mengenkripsi `PESAN_NILAI`, lalu mencetak nonce, ciphertext, dan tag. Yang dicetak dari kunci hanya sidik jarinya.
4. **Uji [1]:** dekripsi normal berhasil.
5. **Uji [2]:** lima percobaan:
   - ciphertext diubah 1 bit (`ct_ubah[5] ^= 0x01` membalik satu bit di byte ke-5),
   - AAD diubah ("ganjil" menjadi "genap"),
   - kunci salah, nonce salah,
   - data asli (sebagai pembanding, harus diterima).
6. **Uji [3]:** pesan yang sama dienkripsi dua kali menghasilkan ciphertext yang berbeda karena nonce-nya baru.
7. **Uji [4], bahaya nonce reuse:** dua pesan dienkripsi dengan kunci dan nonce **yang sama**. Karena GCM pada dasarnya mode CTR, berlaku C1 XOR C2 = P1 XOR P2. Penyerang yang mengetahui isi P1 bisa menghitung P2 tanpa kunci. Ini sebabnya nonce wajib unik.
8. **Uji [5]:** membandingkan byte yang paling sering muncul. Pada plaintext, huruf "a" dan spasi mendominasi. Pada ciphertext, semua 256 nilai byte muncul hampir merata (pola hilang).

### Istilah penting

| Istilah | Penjelasan singkat |
|---|---|
| Plaintext | Data asli |
| Ciphertext | Data hasil enkripsi, tampak acak |
| Kunci | Rahasia 256 bit; siapa pun yang punya kunci bisa membuka data |
| Nonce | Angka sekali pakai, tidak rahasia, tetapi tidak boleh terulang dengan kunci yang sama |
| Tag | "Segel" 128 bit untuk memeriksa apakah data diubah |
| AAD | Data yang tidak dirahasiakan tetapi tetap dilindungi dari perubahan |
| GCM | Galois/Counter Mode: enkripsi (Counter) + autentikasi (Galois) sekaligus, disebut AEAD |

### Pertanyaan yang mungkin muncul

- **Mengapa AES-256, bukan AES-128?** Lebih tahan terhadap komputer kuantum: algoritma Grover hanya memotong kekuatannya menjadi sekitar 128 bit.
- **Mengapa nonce boleh dikirim terbuka?** Nonce bukan rahasia, fungsinya hanya membuat setiap enkripsi berbeda. Yang rahasia hanya kunci.
- **Apa yang terjadi jika 1 bit diubah?** Tag tidak cocok, sehingga muncul `InvalidTag` dan data ditolak seluruhnya.

---

## 4. soal3_stego_lsb.py (Anggota C)

**Tujuan:** menyembunyikan pesan di dalam gambar dengan metode LSB, lalu mengukur kualitas gambar, ketahanan pesan, dan apakah pesan bisa dideteksi.

### Konsep LSB

Setiap piksel punya 3 nilai warna (R, G, B) dari 0 sampai 255, masing-masing disimpan sebagai 8 bit. Bit paling kanan disebut **LSB (Least Significant Bit)**. Mengganti LSB hanya mengubah nilai warna paling banyak 1 (contoh: 120 menjadi 121), sehingga mata tidak bisa melihat bedanya.

### Bagian awal (baris 1 sampai 17)

- `numpy`: mengolah gambar sebagai array angka.
- `PIL.Image`: membuka dan menyimpan gambar.
- `scipy.stats.chi2`: menghitung p-value uji chi-square.
- `skimage.metrics.structural_similarity`: menghitung SSIM.
- `rng = np.random.default_rng(2026)`: pembangkit angka acak dengan seed tetap, agar hasil percobaan bisa diulang dan sama.

### Fungsi-fungsi

| Baris | Fungsi | Cara kerja |
|---|---|---|
| 19 | `bytes_ke_bit(data)` | Mengubah byte menjadi deretan bit 0 dan 1. |
| 22 | `sisipkan(citra, pesan)` | Menambahkan header 4 byte berisi panjang pesan, mengubahnya jadi bit, lalu meratakan gambar menjadi satu baris angka. Rumus intinya `(nilai & 0xFE) \| bit`: `& 0xFE` mengosongkan LSB, `\| bit` mengisinya dengan bit pesan. Jika pesan lebih besar dari kapasitas, muncul error. |
| 31 | `ekstrak(citra)` | Membaca 32 LSB pertama untuk mengetahui panjang pesan, lalu membaca bit sebanyak panjang x 8 dan menyusunnya kembali menjadi byte. |
| 38 | `ber(asli, hasil_citra)` | Bit Error Rate: persentase bit yang salah dibaca. 0% berarti sempurna, sekitar 50% berarti sama saja dengan menebak acak. |
| 44 | `mse(a, b)` | Mean Squared Error: rata-rata kuadrat selisih piksel. |
| 47 | `psnr(a, b)` | PSNR = 10 x log10(255² / MSE), dalam desibel. Makin tinggi makin mirip. Di atas 40 dB umumnya tidak terlihat oleh mata. |
| 51 | `ssim_rgb(a, b)` | Kemiripan struktur gambar, 1,0 berarti identik. |
| 54 | `jpeg(citra, kualitas)` | Menyimpan gambar sebagai JPEG di memori dengan kualitas tertentu, lalu membukanya lagi. Mensimulasikan gambar yang dikompres. |
| 60 | `ubah_ukuran(citra, skala)` | Mengecilkan gambar lalu membesarkan kembali ke ukuran semula. |
| 65 | `chi_square_pov(nilai)` | **Serangan chi-square Westfeld-Pfitzmann.** LSB hanya menukar nilai dalam pasangan (2k, 2k+1), misalnya 120 dan 121. Bit pesan yang acak membuat jumlah kedua nilai itu cenderung sama. Fungsi ini menguji seberapa "sama" pasangan-pasangan tersebut. p-value mendekati 1 berarti terindikasi ada pesan tersembunyi. |
| 74 | `kurva_chi(citra)` | Menghitung p-value secara bertahap dari 2% sampai 100% bagian gambar, untuk grafik. |

### Fungsi `main()` (baris 79 sampai akhir)

1. **Memilih gambar:** jika ada nama file di perintah (`python soal3_stego_lsb.py fotoku.png`), gambar itu dipakai. Jika tidak, dipakai gambar contoh `coffee` dari scikit-image. Lalu kapasitas dihitung: lebar x tinggi x 3 bit, dibagi 8, dikurangi 4 byte header.
2. **Menyisipkan pesan dummy**, menyimpan hasilnya sebagai PNG (format tanpa kompresi rusak), lalu mengekstrak kembali untuk memastikan pesannya identik.
3. **Tabel 3.1, kualitas:** menyisipkan 4 ukuran muatan (pesan dummy, data acak 10%, 50%, 100% kapasitas), lalu mencetak persentase piksel berubah, MSE, PSNR, dan SSIM. Juga menyimpan gambar selisih yang diperkuat 255 kali agar area penyisipan terlihat.
4. **Tabel 3.2, ketahanan:** gambar stego dikompres JPEG (kualitas 95, 90, 75, 50) dan diubah ukurannya (90%, 50%), lalu dihitung BER dan dicek apakah pesannya masih utuh.
5. **Tabel 3.3, chi-square:** p-value untuk 1%, 10%, dan 100% bagian gambar, pada gambar asli dan semua gambar stego. Grafik kurvanya disimpan.
6. **Histogram:** grafik batang kanal merah nilai 100 sampai 140, gambar asli dan stego 100%. Batang genap berwarna biru, ganjil merah.
7. **Tabel 3.4:** rata-rata selisih jumlah piksel nilai genap dan ganjil pasangannya. Makin kecil berarti makin "rata", tanda LSB.

### File yang dihasilkan di `output/`

| File | Isi |
|---|---|
| soal3_citra_asli.png | Gambar asli |
| soal3_citra_stego.png | Gambar berisi pesan |
| soal3_selisih_x255_muatan50.png | Peta piksel yang berubah |
| soal3_stego_setelah_jpeg75.png | Gambar stego setelah JPEG kualitas 75 |
| soal3_histogram_pov.png | Histogram asli vs stego |
| soal3_kurva_chi_square.png | Grafik p-value chi-square |

### Pertanyaan yang mungkin muncul

- **Mengapa JPEG merusak pesan?** JPEG membuang detail halus saat kompresi, sehingga nilai piksel berubah lebih dari 1 dan LSB menjadi acak.
- **Mengapa pesan pendek tidak terdeteksi?** Bagian yang diubah terlalu kecil (sekitar 0,1% piksel), sehingga pola pasangan nilai masih hampir sama dengan gambar asli.
- **Bagaimana agar lebih aman?** Enkripsi pesan dengan AES sebelum disisipkan, sebar posisi bit secara acak memakai kunci, dan gunakan LSB matching (tambah atau kurang 1 secara acak).

---

## 5. soal4_kdf_hmac.py (Anggota D)

**Tujuan:** membuat kunci dari kata sandi secara aman, mengenkripsi pesan, memberi "segel" HMAC, lalu membuktikan bahwa pesan yang diubah pasti ditolak. Juga menunjukkan rotasi kunci.

### Alur besar (skema encrypt-then-MAC)

```
kata sandi + salt acak  --PBKDF2 600.000 putaran-->  64 byte
    32 byte pertama  = kunci enkripsi AES-256
    32 byte terakhir = kunci HMAC
pesan --AES-256-CTR--> ciphertext
HMAC-SHA-256( header + salt + nonce + ciphertext ) --> tag
paket JSON = {v, kid, kdf, iter, salt, nonce, ct, mac}
```

### Bagian awal (baris 1 sampai 20)

- `hmac`, `hashlib`: library bawaan Python untuk HMAC dan SHA-256.
- `PBKDF2HMAC`, `Cipher`, `algorithms`, `modes`: dari library cryptography.
- `ITERASI_PBKDF2 = 600_000`: jumlah putaran sesuai rekomendasi OWASP. Makin banyak putaran, makin lambat setiap tebakan kata sandi bagi penyerang.
- `VERSI = 1`: versi format paket.
- `class IntegritasGagal`: jenis error buatan sendiri, dipakai saat paket ditolak.

### Fungsi-fungsi

| Baris | Fungsi | Cara kerja |
|---|---|---|
| 22 | `ambil_kata_sandi(kid)` | Mengambil kata sandi dari variabel lingkungan `UTS_PASS_<kid>`. Kalau tidak ada, meminta lewat `getpass` (ketikan tidak tampil). **Tidak ada kata sandi yang ditulis di kode.** |
| 28 | `turunkan_kunci(...)` | Menjalankan KDF. Mode PBKDF2: HMAC-SHA256 diulang 600.000 kali. Mode Argon2id: butuh memori 64 MiB, sehingga lebih sulit diserang dengan GPU. Hasil 64 byte dibagi dua: kunci enkripsi dan kunci MAC. |
| 40 sampai 41 | `_b64`, `_unb64` | Mengubah byte menjadi teks Base64 dan sebaliknya, agar bisa disimpan di JSON. |
| 43 | `_data_untuk_mac(p)` | Menyusun data yang akan disegel HMAC: header (versi, kid, kdf, iterasi) + salt + nonce + ciphertext. Header ikut disegel agar tidak bisa dimanipulasi. |
| 47 | `bungkus(pesan, kid)` | Membuat salt acak 16 byte dan nonce acak 16 byte, menurunkan kunci, mengenkripsi dengan AES-CTR, menyusun paket, lalu menghitung HMAC dan menyimpannya di `mac`. |
| 59 | `buka(p)` | (1) Menolak jika jumlah iterasi di bawah minimum. (2) Menurunkan kunci dengan salt dari paket. (3) Menghitung ulang HMAC dan membandingkannya dengan `hmac.compare_digest` (perbandingan waktu konstan, mencegah timing attack). (4) **Dekripsi baru dilakukan setelah HMAC valid.** |
| 70 | `rotasi(p, kid_baru)` | Membuka paket dengan kunci lama, lalu membungkus ulang dengan kunci baru dan salt baru. |
| 73 | `ubah_byte(s_b64, idx)` | Fungsi bantu pengujian: membalik 1 bit pada data Base64. |
| 78 | `coba(nama, p)` | Mencoba membuka paket dan mencetak DITERIMA atau DITOLAK beserta alasannya. |

### Fungsi `main()` (baris 87 sampai akhir)

1. Membaca `UTS_ACTIVE_KID` (bawaan `k2026a`) dan memilih KDF (PBKDF2, atau Argon2id jika `KDF=argon2`).
2. Membungkus `PESAN_NILAI`, mengukur waktunya, lalu mencetak paket JSON (ciphertext dipotong agar ringkas) dan menyimpannya ke `output/soal4_paket_contoh.json`.
3. **Tabel 4.1:** 10 skenario uji: paket asli, ciphertext diubah 1 bit, tag diubah, salt diganti, nonce diubah, ciphertext dipotong, iterasi diturunkan, iterasi dinaikkan, bit-flipping nilai, kata sandi salah.
4. **Serangan bit-flipping (kasus 9):** posisi angka "87" dicari, lalu byte ciphertext di posisi itu di-XOR dengan `ord("8") ^ ord("9")`. Karena AES-CTR = plaintext XOR keystream, hasil dekripsinya berubah dari 87 menjadi 97 **tanpa tahu kunci**. Kode juga mendekripsi paket itu tanpa memeriksa HMAC, untuk membuktikan serangan ini lolos jika HMAC tidak dipakai.
5. **Rotasi kunci:** jika `UTS_NEXT_KID` diisi, paket dibungkus ulang dengan kunci baru, lalu dibuktikan bisa dibuka dan salt-nya berbeda.

### Cara menjalankan dengan aman (PowerShell)

```
$env:UTS_ACTIVE_KID="k2026a"
$env:UTS_NEXT_KID="k2027a"
python soal4_kdf_hmac.py
```
Program meminta kata sandi untuk k2026a dan k2027a. Ketikannya tidak muncul di layar, jadi aman untuk direkam.

### Pertanyaan yang mungkin muncul

- **Apa fungsi salt?** Membuat kata sandi yang sama menghasilkan kunci berbeda, sehingga tabel tebakan siap pakai (rainbow table) tidak berguna.
- **Mengapa KDF sengaja dibuat lambat?** Bagi pengguna, 0,2 detik tidak terasa. Bagi penyerang yang mencoba jutaan kata sandi, waktunya menjadi sangat lama.
- **Mengapa kunci enkripsi dan kunci HMAC dipisah?** Praktik baik: satu kunci hanya untuk satu tujuan.
- **Mengapa memakai `compare_digest`, bukan `==`?** `==` berhenti di byte pertama yang berbeda, sehingga waktunya bisa dipakai penyerang untuk menebak tag sedikit demi sedikit.
- **Di mana kunci disimpan?** Kata sandi di pengelola kata sandi atau variabel lingkungan. Kunci turunan hanya ada di memori. Salt, nonce, dan kid boleh disimpan terbuka di paket.
