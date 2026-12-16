import os
import sys
import io

import numpy as np
from PIL import Image
from scipy.stats import chi2
from skimage.metrics import structural_similarity as ssim
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data_dummy import PESAN_NILAI

OUT = "output"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(2026)

def bytes_ke_bit(data: bytes) -> np.ndarray:
    return np.unpackbits(np.frombuffer(data, dtype=np.uint8))

def sisipkan(citra: np.ndarray, pesan: bytes) -> np.ndarray:
    header = len(pesan).to_bytes(4, "big")
    bit = bytes_ke_bit(header + pesan)
    datar = citra.flatten().copy()
    if len(bit) > len(datar):
        raise ValueError(f"Pesan terlalu besar: {len(bit)} bit > kapasitas {len(datar)} bit")
    datar[: len(bit)] = (datar[: len(bit)] & 0xFE) | bit
    return datar.reshape(citra.shape)

def ekstrak(citra: np.ndarray, maks_byte: int = 10**7) -> bytes:
    datar = citra.flatten()
    panjang = int.from_bytes(np.packbits(datar[:32] & 1).tobytes(), "big")
    panjang = min(panjang, maks_byte, (len(datar) - 32) // 8)
    bit = datar[32: 32 + panjang * 8] & 1
    return np.packbits(bit).tobytes()

def ber(asli: bytes, hasil_citra: np.ndarray) -> float:
    n = (4 + len(asli)) * 8
    bit_asli = bytes_ke_bit(len(asli).to_bytes(4, "big") + asli)
    bit_baca = hasil_citra.flatten()[:n] & 1
    return float(np.mean(bit_asli != bit_baca))

def mse(a, b):
    return float(np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2))

def psnr(a, b):
    m = mse(a, b)
    return float("inf") if m == 0 else 10 * np.log10(255.0 ** 2 / m)

def ssim_rgb(a, b):
    return float(ssim(a, b, channel_axis=2, data_range=255))

def jpeg(citra, kualitas):
    buf = io.BytesIO()
    Image.fromarray(citra).save(buf, "JPEG", quality=kualitas)
    buf.seek(0)
    return np.array(Image.open(buf).convert("RGB")), buf.getbuffer().nbytes

def ubah_ukuran(citra, skala):
    h, w = citra.shape[:2]
    kecil = Image.fromarray(citra).resize((int(w * skala), int(h * skala)), Image.BICUBIC)
    return np.array(kecil.resize((w, h), Image.BICUBIC))

def chi_square_pov(nilai: np.ndarray) -> float:
    hist = np.bincount(nilai, minlength=256).astype(np.float64)
    genap, ganjil = hist[0::2], hist[1::2]
    harap = (genap + ganjil) / 2
    sel = harap > 4
    stat = np.sum((genap[sel] - harap[sel]) ** 2 / harap[sel])
    df = int(sel.sum()) - 1
    return float(1 - chi2.cdf(stat, df)) if df > 0 else 0.0

def kurva_chi(citra, langkah=50):
    datar = citra.flatten()
    titik = np.linspace(len(datar) / langkah, len(datar), langkah).astype(int)
    return titik / len(datar) * 100, [chi_square_pov(datar[:t]) for t in titik]

def main():
    if len(sys.argv) > 1:
        asli = np.array(Image.open(sys.argv[1]).convert("RGB"))
        sumber = sys.argv[1]
    else:
        from skimage import data
        asli = data.coffee()
        sumber = "scikit-image data.coffee() (domain publik)"
    Image.fromarray(asli).save(f"{OUT}/soal3_citra_asli.png")
    kapasitas = asli.size // 8 - 4

    print("=" * 70)
    print("SOAL 3 - STEGANOGRAFI LSB")
    print("=" * 70)
    print(f"Sumber citra : {sumber}")
    print(f"Ukuran       : {asli.shape[1]}x{asli.shape[0]} px, 3 kanal")
    print(f"Kapasitas LSB: {kapasitas:,} byte (1 bit/kanal/piksel)")

    pesan = "Milik Kelompok Kriptografi Noval, Nanang, Karim, Vincent".encode()
    stego = sisipkan(asli, pesan)
    Image.fromarray(stego).save(f"{OUT}/soal3_citra_stego.png")
    hasil = ekstrak(np.array(Image.open(f"{OUT}/soal3_citra_stego.png")))
    print(f"\nPesan disisipkan : {len(pesan)} byte ({len(pesan)/kapasitas*100:.3f}% kapasitas)")
    print(f"Ekstraksi dari PNG: {'IDENTIK' if hasil == pesan else 'RUSAK'}")
    print(f"  -> {hasil.decode(errors='replace')[:70]}...")

    print("\n[Tabel 3.1] Kualitas citra stego vs muatan")
    print(f"{'Muatan':<22}{'Byte':>10}{'Piksel berubah':>16}{'MSE':>10}{'PSNR (dB)':>11}{'SSIM':>8}")
    varian = {"Pesan dummy": pesan}
    for persen in (10, 50, 100):
        varian[f"Acak {persen}% kapasitas"] = rng.integers(0, 256, kapasitas * persen // 100, dtype=np.uint8).tobytes()
    stego_varian = {}
    for nama, isi in varian.items():
        s = sisipkan(asli, isi)
        stego_varian[nama] = s
        berubah = np.mean(s != asli) * 100
        print(f"{nama:<22}{len(isi):>10,}{berubah:>15.3f}%{mse(asli, s):>10.5f}{psnr(asli, s):>11.2f}{ssim_rgb(asli, s):>8.4f}")

    selisih = (np.abs(stego_varian["Acak 50% kapasitas"].astype(int) - asli.astype(int)) * 255).astype(np.uint8)
    Image.fromarray(selisih).save(f"{OUT}/soal3_selisih_x255_muatan50.png")

    print("\n[Tabel 3.2] Ketahanan pesan dummy terhadap manipulasi")
    print(f"{'Manipulasi':<28}{'PSNR thd stego':>15}{'BER':>9}{'Pesan utuh?':>13}")
    uji = [("Tanpa manipulasi (PNG)", stego)]
    for q in (95, 90, 75, 50):
        j, ukuran = jpeg(stego, q)
        uji.append((f"JPEG q={q} ({ukuran/1024:.0f} KB)", j))
        if q == 75:
            Image.fromarray(j).save(f"{OUT}/soal3_stego_setelah_jpeg75.png")
    for sk in (0.9, 0.5):
        uji.append((f"Resize {int(sk*100)}% lalu kembali", ubah_ukuran(stego, sk)))
    for nama, c in uji:
        b = ber(pesan, c)
        utuh = ekstrak(c, maks_byte=len(pesan) * 2) == pesan
        p = psnr(stego, c)
        p_str = "inf" if p == float("inf") else f"{p:.2f} dB"
        print(f"{nama:<28}{p_str:>15}{b*100:>8.2f}%{('YA' if utuh else 'TIDAK'):>13}")
    print("  (BER ~50% = bit hasil ekstraksi setara tebakan acak)")

    print("\n[Tabel 3.3] Serangan chi-square (p-value; ~1 = terdeteksi, ~0 = tidak)")
    print(f"{'Citra':<22}{'1% awal':>10}{'10% awal':>10}{'Seluruh':>10}")
    semua = {"Asli (cover)": asli, **stego_varian}
    for nama, c in semua.items():
        d = c.flatten()
        vals = [chi_square_pov(d[: max(1000, int(len(d) * f))]) for f in (0.01, 0.10, 1.0)]
        print(f"{nama:<22}" + "".join(f"{v:>10.4f}" for v in vals))

    fig, ax = plt.subplots(figsize=(8, 4))
    for nama, c in semua.items():
        x, y = kurva_chi(c)
        ax.plot(x, y, label=nama)
    ax.set_xlabel("Persentase citra yang dipindai (urutan penyisipan)")
    ax.set_ylabel("p-value chi-square")
    ax.set_title("Serangan chi-square Westfeld-Pfitzmann")
    ax.legend()
    ax.grid(alpha=.3)
    plt.tight_layout()
    plt.savefig(f"{OUT}/soal3_kurva_chi_square.png", dpi=130)
    plt.close()

    fig, ax = plt.subplots(1, 2, figsize=(12, 3.8), sharey=True)
    rentang = np.arange(100, 141)
    for a, (nama, c) in zip(ax, [("Asli", asli), ("Stego 100% kapasitas", stego_varian["Acak 100% kapasitas"])]):
        h = np.bincount(c[..., 0].flatten(), minlength=256)[rentang]
        a.bar(rentang, h, color=["#3b6ea5" if v % 2 == 0 else "#c0504d" for v in rentang])
        a.set_title(f"Histogram kanal R - {nama}\n(biru=genap, merah=ganjil)")
        a.set_xlabel("Nilai piksel")
    plt.tight_layout()
    plt.savefig(f"{OUT}/soal3_histogram_pov.png", dpi=130)
    plt.close()

    def selisih_pov(c):
        h = np.bincount(c.flatten(), minlength=256).astype(float)
        return np.mean(np.abs(h[0::2] - h[1::2]))
    print("\n[Tabel 3.4] Rata-rata |h(2k) - h(2k+1)| (makin kecil = makin 'rata')")
    for nama, c in semua.items():
        print(f"  {nama:<22}{selisih_pov(c):>10.1f}")

    print(f"\nBerkas tersimpan di folder {OUT}/ (citra asli, stego, selisih, grafik)")

if __name__ == "__main__":
    main()
