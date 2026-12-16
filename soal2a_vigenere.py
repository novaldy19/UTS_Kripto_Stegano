import os
from collections import Counter
from math import gcd
from functools import reduce

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data_dummy import TEKS_DUMMY

ALFABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
OUT = "output"
os.makedirs(OUT, exist_ok=True)

PROFIL_ID = {
    "A": 19.0, "B": 2.6, "C": 0.7, "D": 3.9, "E": 8.2, "F": 0.2, "G": 3.4,
    "H": 2.4, "I": 8.0, "J": 0.9, "K": 5.3, "L": 3.5, "M": 3.9, "N": 9.4,
    "O": 2.8, "P": 2.6, "Q": 0.01, "R": 4.0, "S": 4.3, "T": 4.6, "U": 5.0,
    "V": 0.2, "W": 0.6, "X": 0.02, "Y": 1.9, "Z": 0.04,
}
_total = sum(PROFIL_ID.values())
PROFIL_ID = {k: v / _total for k, v in PROFIL_ID.items()}

def bersihkan(teks: str) -> str:
    return "".join(c for c in teks.upper() if c in ALFABET)

def vigenere(teks: str, kunci: str, dekripsi: bool = False) -> str:
    kunci = bersihkan(kunci)
    hasil = []
    for i, c in enumerate(teks):
        geser = ALFABET.index(kunci[i % len(kunci)])
        if dekripsi:
            geser = -geser
        hasil.append(ALFABET[(ALFABET.index(c) + geser) % 26])
    return "".join(hasil)

def index_of_coincidence(teks: str) -> float:
    n = len(teks)
    if n < 2:
        return 0.0
    hitung = Counter(teks)
    return sum(f * (f - 1) for f in hitung.values()) / (n * (n - 1))

def kasiski(ct: str, panjang: int = 3):
    posisi = {}
    for i in range(len(ct) - panjang + 1):
        posisi.setdefault(ct[i:i + panjang], []).append(i)
    jarak = []
    for pos in posisi.values():
        if len(pos) > 1:
            jarak += [pos[j + 1] - pos[j] for j in range(len(pos) - 1)]
    faktor = Counter()
    for d in jarak:
        for f in range(2, 21):
            if d % f == 0:
                faktor[f] += 1
    return jarak, faktor

def tebak_panjang_kunci(ct: str, maks: int = 16):
    hasil = []
    for m in range(1, maks + 1):
        kolom = [ct[i::m] for i in range(m)]
        rata_ic = sum(index_of_coincidence(k) for k in kolom) / m
        hasil.append((m, rata_ic))
    return hasil

def chi_square(kolom: str, geser: int) -> float:
    n = len(kolom)
    hitung = Counter(kolom)
    chi = 0.0
    for i, huruf in enumerate(ALFABET):
        diamati = hitung.get(ALFABET[(i + geser) % 26], 0)
        diharapkan = PROFIL_ID[huruf] * n
        chi += (diamati - diharapkan) ** 2 / diharapkan
    return chi

def pulihkan_kunci(ct: str, m: int) -> str:
    kunci = ""
    for i in range(m):
        kolom = ct[i::m]
        terbaik = min(range(26), key=lambda g: chi_square(kolom, g))
        kunci += ALFABET[terbaik]
    return kunci

def grafik_frekuensi(pt: str, ct: str, path: str):
    fp = Counter(pt)
    fc = Counter(ct)
    x = range(26)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4), sharey=True)
    ax[0].bar(x, [fp.get(h, 0) / len(pt) * 100 for h in ALFABET], color="#3b6ea5")
    ax[0].set_title("Frekuensi huruf PLAINTEXT")
    ax[1].bar(x, [fc.get(h, 0) / len(ct) * 100 for h in ALFABET], color="#c0504d")
    ax[1].set_title("Frekuensi huruf CIPHERTEXT Vigenere")
    for a in ax:
        a.set_xticks(list(x))
        a.set_xticklabels(list(ALFABET))
        a.set_ylabel("%")
    plt.tight_layout()
    plt.savefig(path, dpi=130)
    plt.close()

def main():
    kunci_rahasia = os.environ.get("VIGENERE_KEY_DEMO", "KAMPUS")
    pt = bersihkan(TEKS_DUMMY)
    ct = vigenere(pt, kunci_rahasia)

    print("=" * 70)
    print("SOAL 2a - VIGENERE + ANALISIS FREKUENSI")
    print("=" * 70)
    print(f"Panjang plaintext (huruf) : {len(pt)}")
    print(f"Plaintext  (80 awal)      : {pt[:80]}")
    print(f"Ciphertext (80 awal)      : {ct[:80]}")
    assert vigenere(ct, kunci_rahasia, dekripsi=True) == pt
    print("Dekripsi dengan kunci benar: OK (sama dengan plaintext)")

    print("\n[1] Index of Coincidence")
    print(f"  IC plaintext  : {index_of_coincidence(pt):.4f}")
    print(f"  IC ciphertext : {index_of_coincidence(ct):.4f}")
    print(f"  IC acak (1/26): {1/26:.4f}")

    print("\n[2] Uji Kasiski (trigram berulang)")
    jarak, faktor = kasiski(ct)
    print(f"  Jumlah pasangan trigram berulang: {len(jarak)}")
    print(f"  10 jarak pertama: {jarak[:10]}")
    print("  Faktor terbanyak:", ", ".join(f"{f}({n})" for f, n in faktor.most_common(6)))

    print("\n[3] Rata-rata IC per kolom untuk tiap tebakan panjang kunci")
    hasil = tebak_panjang_kunci(ct)
    ic_maks = max(ic for _, ic in hasil)
    for m, ic in hasil:
        tanda = "  <-- tinggi (mirip bahasa alami)" if ic >= 0.9 * ic_maks else ""
        print(f"  m={m:2d}  IC={ic:.4f}{tanda}")
    m_tebak = min(m for m, ic in hasil if ic >= 0.9 * ic_maks)
    print(f"  => Tebakan panjang kunci: {m_tebak}")

    print("\n[4] Pemulihan kunci per kolom (chi-square vs profil bahasa Indonesia)")
    kunci_tebak = pulihkan_kunci(ct, m_tebak)
    print(f"  Kunci hasil serangan : {kunci_tebak}")
    pt_tebak = vigenere(ct, kunci_tebak, dekripsi=True)
    cocok = sum(a == b for a, b in zip(pt, pt_tebak)) / len(pt) * 100
    print(f"  Plaintext pulih (80) : {pt_tebak[:80]}")
    print(f"  Kecocokan dengan plaintext asli: {cocok:.1f}%")

    grafik_frekuensi(pt, ct, f"{OUT}/soal2_frekuensi_vigenere.png")
    print(f"\nGrafik disimpan: {OUT}/soal2_frekuensi_vigenere.png")

if __name__ == "__main__":
    main()
