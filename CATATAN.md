# Catatan — Build 48: MessagePack

## Konsep inti

- **Satu byte pertama adalah seluruh skemanya.** Bit-bit atas
  byte format membagi ruang 256 nilai menjadi keluarga-keluarga:
  0xxxxxxx fixint positif, 111xxxxx fixint negatif, 101xxxxx
  fixstr... Nilai dan panjang kecil menumpang di sisa bit byte
  yang sama — itulah seluruh sumber kepadatan MessagePack.
- **Enkoder memilih terpendek, dekoder menerima semuanya.**
  Asimetri yang disengaja spek: penulis wajib hemat (128 harus
  menjadi uint 8, bukan int 16), pembaca wajib toleran terhadap
  bentuk boros dari penulis lain. Diferensial build ini menguji
  kedua arah kewajiban itu secara terpisah.
- **Ext adalah katup pelepas spek:** satu byte jenis bertanda
  (-128..127) + data mentah; negatif dicadangkan spek (hanya -1 =
  Timestamp yang sudah terdefinisi), positif bebas untuk aplikasi.
- **Timestamp 64-bit membalik urutan yang intuitif:** nanodetik
  di 30 bit ATAS, detik di 34 bit bawah — supaya nilai gabungannya
  tetap terurut sebagai bilangan utuh.

## Temuan

- Byte 0xc1 adalah satu-satunya byte format yang "tidak pernah
  dipakai" — spek mencadangkannya selamanya; dekoder yang
  menerimanya sebagai apa pun berarti salah baca spek.
- Keluarga bin (0xc4..) dan str 8 (0xd9) adalah tambahan revisi
  2013 untuk memisahkan teks dari biner; dekoder lama menafsirkan
  kepala str sebagai "raw" — alasan format pra-2013 tidak muncul
  di build ini selain sebagai catatan.
- Pustaka wasit (msgpack 1.2.4) dan build ini sepakat pada 300
  nilai acak termasuk float tak-hingga — satu-satunya wilayah yang
  sengaja tidak dibandingkan adalah NaN (tidak sama dengan dirinya
  di bahasa mana pun) dan kunci peta non-string dari wasit yang
  memang di luar model nilai uji.

## Di luar lingkup

- Batas kedalaman/panjang yang dapat dikonfigurasi (pustaka
  produksi menambahkannya sebagai pertahanan DoS; di sini
  kedalaman mengikuti batas rekursi Python).
- Format pra-2013 (raw) — digantikan bin/str oleh spek berjalan.
