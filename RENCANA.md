# Rencana — Build 48: MessagePack

Seri build-your-own-x, build ke-48. Panduan = spesifikasi resmi
MessagePack (spec.md di msgpack/msgpack). Seluruh keluarga format:
fixint/fixmap/fixarray/fixstr, int/uint 8–64, float 32/64, str &
bin 8/16/32, array & map 16/32, ext & fixext, plus tipe pradefinisi
Timestamp (-1) dalam ketiga bentuknya (32/64/96 bit).

## Irisan

1. **Enkoder terkecil** — pilihan format terpendek per nilai;
   contoh-contoh spek dan nilai tepi keluarga int byte-exact.
2. **Dekoder ketat** — baca balik semua keluarga format, tolak
   0xc1 (tidak pernah dipakai), data terpotong, dan sisa byte;
   bentuk Timestamp 32/64/96.
3. **Diferensial msgpack** — nilai acak bersarang dua arah vs
   pustaka msgpack (enkode byte-identik, dekode silang).

## Pagar selesai

- [x] Irisan 1 lulus uji
- [x] Irisan 2 lulus uji
- [x] Irisan 3 lulus uji
- [x] README + CATATAN lengkap
- [x] Total 63 cek (38+18+7), semua lulus
