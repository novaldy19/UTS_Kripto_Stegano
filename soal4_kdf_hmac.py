import os
import sys
import json
import time
import hmac
import base64
import hashlib
import getpass

from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from data_dummy import PESAN_NILAI

ITERASI_PBKDF2 = 600_000
VERSI = 1

class IntegritasGagal(Exception):
    pass

def ambil_kata_sandi(kid: str) -> bytes:
    nilai = os.environ.get(f"UTS_PASS_{kid}")
    if nilai is None:
        nilai = getpass.getpass(f"Kata sandi untuk kunci {kid}: ")
    return nilai.encode()

def turunkan_kunci(kata_sandi: bytes, salt: bytes, kdf: str, iterasi: int):
    if kdf == "pbkdf2-sha256":
        bahan = PBKDF2HMAC(algorithm=hashes.SHA256(), length=64, salt=salt,
                           iterations=iterasi).derive(kata_sandi)
    elif kdf == "argon2id":
        from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
        bahan = Argon2id(salt=salt, length=64, iterations=iterasi, lanes=4,
                         memory_cost=64 * 1024).derive(kata_sandi)
    else:
        raise ValueError("KDF tidak dikenal")
    return bahan[:32], bahan[32:]

def _b64(b): return base64.b64encode(b).decode()
def _unb64(s): return base64.b64decode(s)

def _data_untuk_mac(p: dict) -> bytes:
    header = json.dumps({k: p[k] for k in ("v", "kid", "kdf", "iter")}, sort_keys=True).encode()
    return header + _unb64(p["salt"]) + _unb64(p["nonce"]) + _unb64(p["ct"])

def bungkus(pesan: bytes, kid: str, kdf: str = "pbkdf2-sha256") -> dict:
    salt = os.urandom(16)
    nonce = os.urandom(16)
    iterasi = ITERASI_PBKDF2 if kdf == "pbkdf2-sha256" else 3
    k_enc, k_mac = turunkan_kunci(ambil_kata_sandi(kid), salt, kdf, iterasi)
    enc = Cipher(algorithms.AES(k_enc), modes.CTR(nonce)).encryptor()
    ct = enc.update(pesan) + enc.finalize()
    p = {"v": VERSI, "kid": kid, "kdf": kdf, "iter": iterasi,
         "salt": _b64(salt), "nonce": _b64(nonce), "ct": _b64(ct)}
    p["mac"] = _b64(hmac.new(k_mac, _data_untuk_mac(p), hashlib.sha256).digest())
    return p

def buka(p: dict) -> bytes:
    minimum = ITERASI_PBKDF2 if p.get("kdf") == "pbkdf2-sha256" else 3
    if p.get("iter", 0) < minimum:
        raise IntegritasGagal("jumlah iterasi KDF di bawah kebijakan minimum")
    k_enc, k_mac = turunkan_kunci(ambil_kata_sandi(p["kid"]), _unb64(p["salt"]), p["kdf"], p["iter"])
    harap = hmac.new(k_mac, _data_untuk_mac(p), hashlib.sha256).digest()
    if not hmac.compare_digest(harap, _unb64(p["mac"])):
        raise IntegritasGagal("tag HMAC tidak cocok")
    dec = Cipher(algorithms.AES(k_enc), modes.CTR(_unb64(p["nonce"]))).decryptor()
    return dec.update(_unb64(p["ct"])) + dec.finalize()

def rotasi(p: dict, kid_baru: str) -> dict:
    return bungkus(buka(p), kid_baru, p["kdf"])

def ubah_byte(s_b64: str, idx: int = 0) -> str:
    b = bytearray(_unb64(s_b64))
    b[idx] ^= 0x01
    return _b64(bytes(b))

def coba(nama, p):
    try:
        hasil = buka(p)
        print(f"  {nama:<44} DITERIMA  ({hasil[:30].decode(errors='replace')}...)")
        return True
    except IntegritasGagal as e:
        print(f"  {nama:<44} DITOLAK   ({e})")
        return False

def main():
    kid = os.environ.get("UTS_ACTIVE_KID", "k2026a")
    kdf = "argon2id" if os.environ.get("KDF") == "argon2" else "pbkdf2-sha256"
    print("=" * 78)
    print("SOAL 4 - KDF + HMAC-SHA-256 (encrypt-then-MAC)")
    print("=" * 78)

    t0 = time.perf_counter()
    paket = bungkus(PESAN_NILAI.encode(), kid, kdf)
    t1 = time.perf_counter()
    rinci = f"{paket['iter']:,} iterasi" if kdf == "pbkdf2-sha256" else "t=3, memori 64 MiB, 4 lane"
    print(f"KDF          : {kdf}, {rinci}, salt 128 bit acak")
    print(f"Waktu turunkan kunci + enkripsi: {(t1-t0)*1000:.0f} ms (memperlambat brute force)")
    print(f"Kunci aktif  : kid={kid} (kata sandi & kunci TIDAK ditampilkan)")
    tampil = dict(paket); tampil["ct"] = tampil["ct"][:40] + "..."
    print("Paket JSON   :", json.dumps(tampil, indent=1))

    with open("output/soal4_paket_contoh.json", "w") as f:
        json.dump(paket, f, indent=2)

    print("\n[Tabel 4.1] Pengujian integritas")
    kasus = [("1. Paket asli", dict(paket))]
    p = dict(paket); p["ct"] = ubah_byte(p["ct"], 5)
    kasus.append(("2. Ciphertext diubah 1 bit", p))
    p = dict(paket); p["mac"] = ubah_byte(p["mac"], 0)
    kasus.append(("3. Tag HMAC diubah", p))
    p = dict(paket); p["salt"] = _b64(os.urandom(16))
    kasus.append(("4. Salt diganti", p))
    p = dict(paket); p["nonce"] = ubah_byte(p["nonce"], 15)
    kasus.append(("5. Nonce diubah", p))
    p = dict(paket); p["ct"] = _b64(_unb64(p["ct"])[:-10])
    kasus.append(("6. Ciphertext dipotong 10 byte", p))
    p = dict(paket); p["iter"] = 1 if kdf == "argon2id" else 1000
    kasus.append(("7. Downgrade iterasi KDF", p))
    p = dict(paket); p["iter"] = paket["iter"] + 1
    kasus.append(("8. Header iterasi dinaikkan 1", p))
    pos = PESAN_NILAI.encode().index(b"87")
    ct = bytearray(_unb64(paket["ct"])); ct[pos] ^= ord("8") ^ ord("9")
    p = dict(paket); p["ct"] = _b64(bytes(ct))
    kasus.append(("9. Bit-flipping nilai 87 -> 97", p))

    hasil = [coba(n, k) for n, k in kasus]

    asli = os.environ.get(f"UTS_PASS_{kid}")
    os.environ[f"UTS_PASS_{kid}"] = "kata-sandi-salah"
    hasil.append(coba("10. Kata sandi salah", dict(paket)))
    if asli is not None:
        os.environ[f"UTS_PASS_{kid}"] = asli

    k_enc, _ = turunkan_kunci(ambil_kata_sandi(kid), _unb64(paket["salt"]), kdf, paket["iter"])
    dec = Cipher(algorithms.AES(k_enc), modes.CTR(_unb64(paket["nonce"]))).decryptor()
    tanpa_mac = dec.update(bytes(ct)) + dec.finalize()
    baris = tanpa_mac.decode().splitlines()[0]
    print(f"\n  Jika HMAC TIDAK diperiksa, serangan no.9 lolos:\n    {baris}")

    print(f"\nRingkasan: {hasil.count(True)} diterima, {hasil.count(False)} ditolak dari {len(hasil)} kasus")

    kid_baru = os.environ.get("UTS_NEXT_KID")
    if kid_baru:
        print(f"\n[Rotasi kunci] {kid} -> {kid_baru}")
        baru = rotasi(paket, kid_baru)
        print(f"  Paket baru kid={baru['kid']}, salt baru={baru['salt'][:12]}...")
        print(f"  Buka dengan kunci baru: {buka(baru)[:30].decode()}...")
        print(f"  Salt lama == salt baru ? {baru['salt'] == paket['salt']}")

if __name__ == "__main__":
    sys.exit(main())
