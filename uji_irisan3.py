"""Irisan 3: diferensial vs pustaka msgpack — enkode byte-identik
dan dekode silang pada nilai acak bersarang. Jalankan dengan
Python venv wasit:

    ../msgpack-ref/venv/bin/python uji_irisan3.py
"""
import math
import random

import msgpack as wasit

from msgpackku import Ekstensi, bongkar, pak

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


def nilai_acak(rng, kedalaman=0):
    pilihan = ["none", "bool", "int", "float", "str", "bin"]
    if kedalaman < 3:
        pilihan += ["list", "dict"]
    jenis = rng.choice(pilihan)
    if jenis == "none":
        return None
    if jenis == "bool":
        return rng.random() < 0.5
    if jenis == "int":
        return rng.choice((
            rng.randrange(-32, 128),
            rng.randrange(-2 ** 31, 2 ** 32),
            rng.randrange(-2 ** 63, 2 ** 64)))
    if jenis == "float":
        return rng.choice((0.0, -1.5, 3.14159, rng.uniform(-1e6, 1e6)))
    if jenis == "str":
        return "".join(rng.choice("abcXYZ 09éü")
                       for _ in range(rng.randrange(0, 40)))
    if jenis == "bin":
        return rng.randbytes(rng.randrange(0, 40))
    if jenis == "list":
        return [nilai_acak(rng, kedalaman + 1)
                for _ in range(rng.randrange(0, 6))]
    return {f"k{i}": nilai_acak(rng, kedalaman + 1)
            for i in range(rng.randrange(0, 5))}


rng = random.Random(48)
beda_pak = beda_bongkar = beda_silang = 0
for _ in range(300):
    v = nilai_acak(rng)
    if pak(v) != wasit.packb(v, use_bin_type=True):
        beda_pak += 1
    if bongkar(wasit.packb(v, use_bin_type=True)) != v:
        beda_bongkar += 1
    if wasit.unpackb(pak(v), raw=False, strict_map_key=False) != v:
        beda_silang += 1
cek(beda_pak == 0, "300 nilai acak: enkode byte-identik msgpack")
cek(beda_bongkar == 0, "300 nilai acak: dekodeku atas byte wasit utuh")
cek(beda_silang == 0, "300 nilai acak: wasit membaca byte-ku utuh")

# Ext lewat wasit: msgpack.ExtType adalah padanan Ekstensi-ku.
e = Ekstensi(7, b"\x01\x02\x03")
cek(wasit.unpackb(pak(e), raw=False) == wasit.ExtType(7, b"\x01\x02\x03"),
    "ext terbaca wasit sebagai ExtType")
cek(bongkar(wasit.packb(wasit.ExtType(7, b"\x01\x02\x03"))) == e,
    "ExtType wasit terbaca sebagai Ekstensi")

# Float khusus yang sama-sama didukung.
for v in (float("inf"), float("-inf")):
    cek(bongkar(wasit.packb(v)) == v and pak(v) == wasit.packb(v),
        f"float {v} identik")

print(f"IRISAN 3 LULUS: {lulus} cek")
