"""Irisan 1: enkoder — format terpendek per nilai, byte-exact."""
from msgpackku import CapWaktu, Ekstensi, GalatMsgpack, pak

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


def sama(obj, heks, pesan):
    cek(pak(obj) == bytes.fromhex(heks), pesan)


# Skalar dan keluarga fix.
sama(None, "c0", "nil")
sama(False, "c2", "false")
sama(True, "c3", "true")
sama(0, "00", "fixint 0")
sama(127, "7f", "fixint 127")
sama(-1, "ff", "fixint negatif -1")
sama(-32, "e0", "fixint negatif -32")
sama("", "a0", "fixstr kosong")
sama("abc", "a3616263", "fixstr abc")
sama([], "90", "fixarray kosong")
sama({}, "80", "fixmap kosong")
sama([1, 2, 3], "93010203", "fixarray 1,2,3")
sama({"a": 1}, "81a16101", "fixmap a:1")

# Tepi keluarga int: selalu format terpendek berikutnya.
sama(128, "cc80", "128 -> uint 8")
sama(255, "ccff", "255 -> uint 8")
sama(256, "cd0100", "256 -> uint 16")
sama(65536, "ce00010000", "65536 -> uint 32")
sama(2 ** 32, "cf0000000100000000", "2^32 -> uint 64")
sama(-33, "d0df", "-33 -> int 8")
sama(-129, "d1ff7f", "-129 -> int 16")
sama(-32769, "d2ffff7fff", "-32769 -> int 32")
sama(-2 ** 31 - 1, "d3ffffffff7fffffff", "-2^31-1 -> int 64")
sama(2 ** 64 - 1, "cfffffffffffffffff", "uint 64 maks")
sama(-2 ** 63, "d38000000000000000", "int 64 min")

# Float dan wadah menengah.
sama(1.5, "cb3ff8000000000000", "float 64 1.5")
cek(pak(1.5, float32=True) == bytes.fromhex("ca3fc00000"),
    "float 32 atas permintaan")
sama(b"\x01\x02", "c4020102", "bin 8")
sama("x" * 32, "d920" + "78" * 32, "str 8 pada panjang 32")
sama(list(range(16)), "dc0010" + "".join(f"{i:02x}" for i in range(16)),
     "array 16 pada 16 elemen")

# Ext dan Timestamp.
sama(Ekstensi(5, b"\x00"), "d40500", "fixext 1")
sama(Ekstensi(5, b"\x00" * 3), "c70305" + "00" * 3, "ext 8")
sama(CapWaktu(0), "d6ff00000000", "timestamp 32")
sama(CapWaktu(1, 2), "d7ff0000000800000001", "timestamp 64")
sama(CapWaktu(-1, 0), "c70cff00000000ffffffffffffffff",
     "timestamp 96 untuk detik negatif")

# Di luar rentang ditolak.
for obj in (2 ** 64, -2 ** 63 - 1, object(), CapWaktu(0, 10 ** 9)):
    try:
        pak(obj)
        cek(False, f"{type(obj).__name__} harus ditolak")
    except GalatMsgpack:
        cek(True, f"nilai {type(obj).__name__} tak terenkode ditolak")

print(f"IRISAN 1 LULUS: {lulus} cek")
