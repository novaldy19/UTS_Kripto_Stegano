import os
import hashlib
from collections import Counter

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

from data_dummy import PESAN_NILAI, TEKS_DUMMY

def sidik_jari(kunci: bytes) -> str:
    return hashlib.sha256(kunci).hexdigest()[:16]

def enkripsi(kunci: bytes, plaintext: bytes, aad: bytes):
    nonce = os.urandom(12)
    ct_dan_tag = AESGCM(kunci).encrypt(nonce, plaintext, aad)
    return nonce, ct_dan_tag

def dekripsi(kunci: bytes, nonce: bytes, ct_dan_tag: bytes, aad: bytes) -> bytes:
    return AESGCM(kunci).decrypt(nonce, ct_dan_tag, aad)

def uji(nama, fungsi):
    try:
        hasil = fungsi()
        print(f"  [{nama}] DITERIMA -> {hasil[:40]!r}...")
    except InvalidTag:
        print(f"  [{nama}] DITOLAK  -> InvalidTag (autentikasi gagal)")

def main():
    print("=" * 70)
    print("SOAL 2b - AES-256-GCM (pyca/cryptography)")
    print("=" * 70)

    kunci = AESGCM.generate_key(bit_length=256)
    aad = b"header:prodi=IF;semester=ganjil-2026;jenis=rekap-nilai"
    pt = PESAN_NILAI.encode()

    nonce, ct = enkripsi(kunci, pt, aad)
    print(f"Kunci      : 256 bit, sidik jari SHA-256 = {sidik_jari(kunci)} (kunci asli tidak ditampilkan)")
    print(f"Nonce (hex): {nonce.hex()}  ({len(nonce)*8} bit)")
    print(f"AAD        : {aad.decode()}")
    print(f"Plaintext  : {len(pt)} byte -> {pt[:60]!r}...")
    print(f"Ciphertext : {len(ct)-16} byte -> {ct[:-16].hex()[:64]}...")
    print(f"Tag GCM    : {ct[-16:].hex()}  (128 bit)")

    print("\n[1] Dekripsi normal")
    print(f"  Hasil: {dekripsi(kunci, nonce, ct, aad).decode()[:60]}...")

    print("\n[2] Uji integritas bawaan GCM")
    ct_ubah = bytearray(ct)
    ct_ubah[5] ^= 0x01
    uji("ciphertext diubah 1 bit", lambda: dekripsi(kunci, nonce, bytes(ct_ubah), aad))
    uji("AAD diubah (semester palsu)", lambda: dekripsi(kunci, nonce, ct, aad.replace(b"ganjil", b"genap")))
    uji("kunci salah", lambda: dekripsi(AESGCM.generate_key(bit_length=256), nonce, ct, aad))
    uji("nonce salah", lambda: dekripsi(kunci, os.urandom(12), ct, aad))
    uji("data asli", lambda: dekripsi(kunci, nonce, ct, aad))

    print("\n[3] Enkripsi ulang plaintext yang sama -> ciphertext berbeda (nonce baru)")
    n2, ct2 = enkripsi(kunci, pt, aad)
    print(f"  CT ke-1 (32 hex awal): {ct.hex()[:32]}")
    print(f"  CT ke-2 (32 hex awal): {ct2.hex()[:32]}")

    print("\n[4] Demonstrasi bahaya NONCE REUSE (jangan dilakukan di produksi)")
    p1 = b"Nilai Mahasiswa A: 87 (LULUS)"
    p2 = b"Nilai Mahasiswa B: 41 (GAGAL)"
    n_sama = os.urandom(12)
    c1 = AESGCM(kunci).encrypt(n_sama, p1, None)[:-16]
    c2 = AESGCM(kunci).encrypt(n_sama, p2, None)[:-16]
    xor_ct = bytes(a ^ b for a, b in zip(c1, c2))
    pulih_p2 = bytes(a ^ b for a, b in zip(xor_ct, p1))
    print(f"  C1 XOR C2 == P1 XOR P2 ? {xor_ct == bytes(a ^ b for a, b in zip(p1, p2))}")
    print(f"  Penyerang yang tahu P1 memulihkan P2: {pulih_p2.decode()}")

    print("\n[5] Perbandingan distribusi byte (teks panjang)")
    data = TEKS_DUMMY.encode()
    _, ct_panjang = enkripsi(kunci, data, None)
    def top(b):
        return ", ".join(f"{chr(k) if 32 < k < 127 else hex(k)}:{v}" for k, v in Counter(b).most_common(5))
    print(f"  5 byte terbanyak plaintext : {top(data)}")
    print(f"  5 byte terbanyak ciphertext: {top(ct_panjang[:-16])}")
    print(f"  Byte unik plaintext={len(set(data))}, ciphertext={len(set(ct_panjang[:-16]))} dari 256")

if __name__ == "__main__":
    main()
