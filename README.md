# Build Your Own MessagePack

MessagePack — "JSON, tapi biner dan kecil" — dari nol dengan
Python, mengikuti spesifikasi resminya: seluruh keluarga format
(fix*, int/uint, float, str, bin, array, map, ext), enkoder yang
selalu memilih bentuk terpendek, dekoder ketat, dekoder aliran,
dan tipe pradefinisi Timestamp dalam ketiga bentuknya.

Bagian dari seri *build-your-own-x* (build ke-48).

## Isi

- `msgpackku.py` — implementasinya: `pak`, `bongkar`, `Pembongkar`,
  `Ekstensi`, `CapWaktu`.
- `uji_irisan1.py` — enkoder byte-exact per keluarga format.
- `uji_irisan2.py` — dekoder ketat + aliran.
- `uji_irisan3.py` — diferensial pustaka msgpack.
- `CATATAN.md` — konsep inti dan temuan.
- `RENCANA.md` — rencana irisan dan pagar selesai.

## Bukti

- **63 cek, semua lulus** — termasuk 300 nilai acak bersarang yang
  terenkode **byte-identik** dengan pustaka msgpack resmi dan
  terbaca silang sempurna dua arah.

## Menjalankan uji

```
python3 uji_irisan1.py
python3 uji_irisan2.py
python3 -m venv venv && venv/bin/pip install msgpack
venv/bin/python uji_irisan3.py
```

## Contoh pakai

```
from msgpackku import pak, bongkar

data = pak({"halo": [1, 2.5, None, True]})
bongkar(data)          # -> {'halo': [1, 2.5, None, True]}
```
