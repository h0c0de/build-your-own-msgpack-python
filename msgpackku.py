"""MessagePack dari nol — build 48 seri build-your-own-x.

Mengikuti spesifikasi resmi (spec.md): setiap nilai diawali satu
byte format; keluarga "fix" menyisipkan nilai/panjang kecil ke
byte itu sendiri, keluarga lain menambah 1/2/4/8 byte big-endian.
Enkoder selalu memilih format terpendek yang sah; dekoder ketat:
0xc1 ditolak (tidak pernah dipakai), data terpotong dan sisa byte
di tingkat atas adalah kesalahan.

Tipe Python <-> MessagePack:
    None          nil
    bool          true/false
    int           keluarga int/uint (rentang -2^63 .. 2^64-1)
    float         float 64 (atau 32 via pak(..., float32=True))
    str           keluarga str (UTF-8)
    bytes         keluarga bin
    list/tuple    keluarga array
    dict          keluarga map
    Ekstensi      keluarga ext/fixext (jenis, data)
    CapWaktu      ext pradefinisi -1 (detik, nanodetik) — dibaca
                  kembali sebagai CapWaktu
"""

import struct
from dataclasses import dataclass

__all__ = ["GalatMsgpack", "Ekstensi", "CapWaktu", "pak", "bongkar",
           "Pembongkar"]


class GalatMsgpack(ValueError):
    """Data tidak sah menurut spek, atau nilai tak terenkode."""


@dataclass(frozen=True)
class Ekstensi:
    jenis: int  # -128..127; negatif dicadangkan spek
    data: bytes


@dataclass(frozen=True)
class CapWaktu:
    """Timestamp pradefinisi (jenis -1): detik epoch + nanodetik."""
    detik: int
    nanodetik: int = 0


# ----------------------------------------------------------------
# Enkoder

def _pak_int(n, keluar):
    if n >= 0:
        if n <= 0x7F:
            keluar.append(n)
        elif n <= 0xFF:
            keluar += b"\xcc" + struct.pack(">B", n)
        elif n <= 0xFFFF:
            keluar += b"\xcd" + struct.pack(">H", n)
        elif n <= 0xFFFFFFFF:
            keluar += b"\xce" + struct.pack(">I", n)
        elif n <= 0xFFFFFFFFFFFFFFFF:
            keluar += b"\xcf" + struct.pack(">Q", n)
        else:
            raise GalatMsgpack("int melebihi uint 64")
    else:
        if n >= -32:
            keluar.append(n & 0xFF)
        elif n >= -128:
            keluar += b"\xd0" + struct.pack(">b", n)
        elif n >= -32768:
            keluar += b"\xd1" + struct.pack(">h", n)
        elif n >= -2147483648:
            keluar += b"\xd2" + struct.pack(">i", n)
        elif n >= -9223372036854775808:
            keluar += b"\xd3" + struct.pack(">q", n)
        else:
            raise GalatMsgpack("int di bawah int 64")


def _kepala_str(panjang, keluar):
    if panjang <= 31:
        keluar.append(0xA0 | panjang)
    elif panjang <= 0xFF:
        keluar += b"\xd9" + struct.pack(">B", panjang)
    elif panjang <= 0xFFFF:
        keluar += b"\xda" + struct.pack(">H", panjang)
    else:
        keluar += b"\xdb" + struct.pack(">I", panjang)


def _kepala_bin(panjang, keluar):
    if panjang <= 0xFF:
        keluar += b"\xc4" + struct.pack(">B", panjang)
    elif panjang <= 0xFFFF:
        keluar += b"\xc5" + struct.pack(">H", panjang)
    else:
        keluar += b"\xc6" + struct.pack(">I", panjang)


def _kepala_wadah(panjang, keluar, dasar_fix, kode16, kode32):
    if panjang <= 15:
        keluar.append(dasar_fix | panjang)
    elif panjang <= 0xFFFF:
        keluar += bytes((kode16,)) + struct.pack(">H", panjang)
    else:
        keluar += bytes((kode32,)) + struct.pack(">I", panjang)


def _pak_capwaktu(cw, keluar):
    if not 0 <= cw.nanodetik <= 999_999_999:
        raise GalatMsgpack("nanodetik di luar 0..999999999")
    if cw.nanodetik == 0 and 0 <= cw.detik <= 0xFFFFFFFF:
        keluar += b"\xd6\xff" + struct.pack(">I", cw.detik)
    elif 0 <= cw.detik <= 2 ** 34 - 1:
        gabungan = (cw.nanodetik << 34) | cw.detik
        keluar += b"\xd7\xff" + struct.pack(">Q", gabungan)
    else:
        keluar += b"\xc7\x0c\xff" + struct.pack(">Iq", cw.nanodetik,
                                                 cw.detik)


def _pak_ext(e, keluar):
    if not -128 <= e.jenis <= 127:
        raise GalatMsgpack("jenis ext harus -128..127")
    data = bytes(e.data)
    n = len(data)
    tetap = {1: 0xD4, 2: 0xD5, 4: 0xD6, 8: 0xD7, 16: 0xD8}
    if n in tetap:
        keluar.append(tetap[n])
    elif n <= 0xFF:
        keluar += b"\xc7" + struct.pack(">B", n)
    elif n <= 0xFFFF:
        keluar += b"\xc8" + struct.pack(">H", n)
    else:
        keluar += b"\xc9" + struct.pack(">I", n)
    keluar.append(e.jenis & 0xFF)
    keluar += data


def _pak_objek(obj, keluar, float32):
    if obj is None:
        keluar.append(0xC0)
    elif obj is True:
        keluar.append(0xC3)
    elif obj is False:
        keluar.append(0xC2)
    elif isinstance(obj, CapWaktu):
        _pak_capwaktu(obj, keluar)
    elif isinstance(obj, Ekstensi):
        _pak_ext(obj, keluar)
    elif isinstance(obj, int):
        _pak_int(obj, keluar)
    elif isinstance(obj, float):
        if float32:
            keluar += b"\xca" + struct.pack(">f", obj)
        else:
            keluar += b"\xcb" + struct.pack(">d", obj)
    elif isinstance(obj, str):
        mentah = obj.encode("utf-8")
        _kepala_str(len(mentah), keluar)
        keluar += mentah
    elif isinstance(obj, (bytes, bytearray)):
        _kepala_bin(len(obj), keluar)
        keluar += bytes(obj)
    elif isinstance(obj, (list, tuple)):
        _kepala_wadah(len(obj), keluar, 0x90, 0xDC, 0xDD)
        for item in obj:
            _pak_objek(item, keluar, float32)
    elif isinstance(obj, dict):
        _kepala_wadah(len(obj), keluar, 0x80, 0xDE, 0xDF)
        for k, v in obj.items():
            _pak_objek(k, keluar, float32)
            _pak_objek(v, keluar, float32)
    else:
        raise GalatMsgpack(
            f"tipe tak didukung: {type(obj).__name__}")


def pak(obj, *, float32=False):
    """-> bytes MessagePack dengan format terpendek."""
    keluar = bytearray()
    _pak_objek(obj, keluar, float32)
    return bytes(keluar)


# ----------------------------------------------------------------
# Dekoder

class _Pembaca:
    def __init__(self, data):
        self.data = bytes(data)
        self.pos = 0

    def ambil(self, n):
        if self.pos + n > len(self.data):
            raise GalatMsgpack("data terpotong")
        potong = self.data[self.pos:self.pos + n]
        self.pos += n
        return potong

    def u8(self):
        return self.ambil(1)[0]

    def angka(self, fmt):
        return struct.unpack(fmt, self.ambil(struct.calcsize(fmt)))[0]


def _baca_ext(pembaca, panjang):
    jenis = struct.unpack(">b", pembaca.ambil(1))[0]
    data = pembaca.ambil(panjang)
    if jenis == -1:
        return _baca_capwaktu(data)
    return Ekstensi(jenis, data)


def _baca_capwaktu(data):
    if len(data) == 4:
        return CapWaktu(struct.unpack(">I", data)[0], 0)
    if len(data) == 8:
        gabungan = struct.unpack(">Q", data)[0]
        return CapWaktu(gabungan & (2 ** 34 - 1), gabungan >> 34)
    if len(data) == 12:
        nano, detik = struct.unpack(">Iq", data)
        return CapWaktu(detik, nano)
    raise GalatMsgpack("panjang Timestamp harus 4/8/12")


def _baca(pembaca):
    b = pembaca.u8()
    if b <= 0x7F:
        return b
    if b >= 0xE0:
        return b - 256
    if 0xA0 <= b <= 0xBF:
        return pembaca.ambil(b & 0x1F).decode("utf-8")
    if 0x90 <= b <= 0x9F:
        return [_baca(pembaca) for _ in range(b & 0x0F)]
    if 0x80 <= b <= 0x8F:
        return {_baca(pembaca): _baca(pembaca)
                for _ in range(b & 0x0F)}
    if b == 0xC0:
        return None
    if b == 0xC1:
        raise GalatMsgpack("0xc1 tidak pernah dipakai (spek)")
    if b == 0xC2:
        return False
    if b == 0xC3:
        return True
    if b in (0xC4, 0xC5, 0xC6):
        n = pembaca.angka({0xC4: ">B", 0xC5: ">H", 0xC6: ">I"}[b])
        return pembaca.ambil(n)
    if b in (0xC7, 0xC8, 0xC9):
        n = pembaca.angka({0xC7: ">B", 0xC8: ">H", 0xC9: ">I"}[b])
        return _baca_ext(pembaca, n)
    if b == 0xCA:
        return pembaca.angka(">f")
    if b == 0xCB:
        return pembaca.angka(">d")
    if b in (0xCC, 0xCD, 0xCE, 0xCF):
        return pembaca.angka(
            {0xCC: ">B", 0xCD: ">H", 0xCE: ">I", 0xCF: ">Q"}[b])
    if b in (0xD0, 0xD1, 0xD2, 0xD3):
        return pembaca.angka(
            {0xD0: ">b", 0xD1: ">h", 0xD2: ">i", 0xD3: ">q"}[b])
    if 0xD4 <= b <= 0xD8:
        return _baca_ext(pembaca, 1 << (b - 0xD4))
    if b in (0xD9, 0xDA, 0xDB):
        n = pembaca.angka({0xD9: ">B", 0xDA: ">H", 0xDB: ">I"}[b])
        return pembaca.ambil(n).decode("utf-8")
    if b in (0xDC, 0xDD):
        n = pembaca.angka(">H" if b == 0xDC else ">I")
        return [_baca(pembaca) for _ in range(n)]
    if b in (0xDE, 0xDF):
        n = pembaca.angka(">H" if b == 0xDE else ">I")
        return {_baca(pembaca): _baca(pembaca) for _ in range(n)}
    raise GalatMsgpack(f"byte format tak dikenal: {b:#x}")


def bongkar(data):
    """-> objek dari SATU nilai MessagePack; sisa byte = salah."""
    pembaca = _Pembaca(data)
    hasil = _baca(pembaca)
    if pembaca.pos != len(pembaca.data):
        raise GalatMsgpack("sisa byte sesudah nilai pertama")
    return hasil


class Pembongkar:
    """Dekoder aliran: beri makan potongan, tarik nilai utuh."""

    def __init__(self):
        self._buf = bytearray()

    def beri(self, data):
        self._buf += data

    def tarik(self):
        """-> nilai berikutnya, atau None bila belum utuh."""
        pembaca = _Pembaca(bytes(self._buf))
        try:
            hasil = _baca(pembaca)
        except GalatMsgpack as e:
            if str(e) == "data terpotong":
                return None
            raise
        del self._buf[:pembaca.pos]
        return hasil
