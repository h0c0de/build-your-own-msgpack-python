"""Irisan 2: dekoder ketat — semua keluarga format dibaca balik,
bentuk tak sah ditolak, dekoder aliran bekerja per potongan."""
from msgpackku import (CapWaktu, Ekstensi, GalatMsgpack, Pembongkar,
                       bongkar, pak)

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


# Baca balik format NON-terpendek yang sah (dekoder menerima semua
# bentuk keluarga, bukan hanya yang dihasilkan enkoderku).
cek(bongkar(bytes.fromhex("d10080")) == 128, "int 16 berisi 128 terbaca")
cek(bongkar(bytes.fromhex("ce00000005")) == 5, "uint 32 berisi 5 terbaca")
cek(bongkar(bytes.fromhex("da0003616263")) == "abc", "str 16 terbaca")
cek(bongkar(bytes.fromhex("c500020102")) == b"\x01\x02", "bin 16 terbaca")
cek(bongkar(bytes.fromhex("de0001a16101")) == {"a": 1}, "map 16 terbaca")
cek(bongkar(bytes.fromhex("ca3fc00000")) == 1.5, "float 32 terbaca")
cek(bongkar(bytes.fromhex("d505aabb")) ==
    Ekstensi(5, b"\xaa\xbb".replace(b"\xbb", b"\xbb")) and
    bongkar(bytes.fromhex("d505aabb")) == Ekstensi(5, b"\xaa\xbb"),
    "fixext 2 terbaca")

# Timestamp ketiga bentuk.
cek(bongkar(bytes.fromhex("d6ff00000001")) == CapWaktu(1), "ts 32")
cek(bongkar(bytes.fromhex("d7ff0000000800000001")) == CapWaktu(1, 2),
    "ts 64")
cek(bongkar(pak(CapWaktu(2 ** 40, 999_999_999))) ==
    CapWaktu(2 ** 40, 999_999_999), "ts 96 putaran penuh")

# Putaran penuh nilai campuran bersarang.
nilai = {"nama": "vero", "angka": [0, -33, 70000, 2 ** 60],
         "biner": b"\x00\xff", "pi": 3.25, "ok": True, "kosong": None,
         "peta": {1: [True, False], "x": {"y": []}},
         "ext": Ekstensi(9, b"data"), "ts": CapWaktu(1700000000, 42)}
cek(bongkar(pak(nilai)) == nilai, "putaran penuh campuran bersarang")

# Penolakan ketat.
for heks, pesan in (("c1", "0xc1 ditolak"),
                    ("", "data kosong ditolak"),
                    ("a36162", "str terpotong ditolak"),
                    ("0102", "sisa byte ditolak"),
                    ("d6ff0000", "timestamp terpotong ditolak"),
                    ("81a161", "map terpotong ditolak")):
    try:
        bongkar(bytes.fromhex(heks))
        cek(False, pesan)
    except GalatMsgpack:
        cek(True, pesan)

# Dekoder aliran: dua nilai diberi makan per potongan acak.
aliran = Pembongkar()
data = pak([1, 2, 3]) + pak("halo")
hasil = []
for potong in (data[:2], data[2:5], data[5:]):
    aliran.beri(potong)
    while True:
        v = aliran.tarik()
        if v is None:
            break
        hasil.append(v)
cek(hasil == [[1, 2, 3], "halo"], "aliran: dua nilai utuh terambil")

print(f"IRISAN 2 LULUS: {lulus} cek")
