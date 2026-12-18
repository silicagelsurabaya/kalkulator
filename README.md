# kalkulator

Mesin kalkulator Desiccanto (silica gel) & MasterDry (container desiccant) untuk
<https://silicagel.id/kalkulator-silica-gel-dan-desiccant/>.

Repo ini **hanya berisi JavaScript sisi browser** untuk kalkulator. HTML form,
CSS, dan data komoditas/material tetap ada di WordPress (snippet WPCode
`kalkulator-desiccanto-v2.4.0.php`), dan perhitungan PHP di snippet itu hanya
dipakai sebagai fallback bila JS gagal dimuat.

## Isi

| File | Keterangan |
| --- | --- |
| `sg-kalkulator.js` | Logika hitung, validasi, render HTML hasil, dan interaksi UI (`window.SG23Calc`). Tanpa dependensi. |
| `tests/test_kalkulator_parity.py` | Tes paritas: hasil JS harus identik dengan PHP (angka + HTML) untuk 12 kasus di fixture. |
| `tests/kalkulator_parity_harness.mjs` | Harness kecil yang memuat `sg-kalkulator.js` di Bun/Node lalu membandingkan dengan fixture. |
| `tests/fixtures/kalkulator_cases.json` | Data komoditas/material + 12 kasus uji + HTML hasil yang direkam dari PHP asli. |
| `.github/workflows/test.yml` | Menjalankan tes tiap push/PR. Tidak butuh secret. |

## Cara dipakai di WordPress

Snippet WPCode `kalkulator-desiccanto-v2.4.0.php` memuat file ini lewat CDN
jsDelivr:

```
https://cdn.jsdelivr.net/gh/silicagelsurabaya/kalkulator@main/sg-kalkulator.js
```

- Repo harus **publik** (jsDelivr gratis hanya menyajikan repo publik).
- jsDelivr meng-cache `@main` sampai ±12 jam. Setelah mengubah `sg-kalkulator.js`,
  buka `https://purge.jsdelivr.net/gh/silicagelsurabaya/kalkulator@main/sg-kalkulator.js`
  dan naikkan `SG_V23_VERSION` di snippet WordPress. Untuk rilis yang stabil,
  buat tag (mis. `v2.4.1`) lalu ganti `@main` di `SG_V23_SCRIPT_URL` menjadi
  `@v2.4.1` — cache-nya permanen dan tidak perlu purge.
- Jangan menaruh API key atau data rahasia apa pun di file ini: semua isinya
  bisa dibaca pengunjung situs.

## Menjalankan tes

```bash
python3 -m unittest discover -s tests -v
```

Butuh `bun` atau `node` untuk harness. Tes paritas membandingkan
`sg-kalkulator.js` dengan fixture (direkam dari PHP v2.3.3/v2.4.0 memakai
`sg_v23_calculate()` + `sg_v23_result_html()`), jadi tidak perlu PHP saat tes
berjalan.

## Aturan saat mengubah rumus

1. Ubah PHP di snippet WordPress dan `sg-kalkulator.js` sekaligus — keduanya
   harus menghasilkan angka, pesan error, dan HTML yang sama.
2. Rekam ulang fixture (12 kasus + contoh awal) dari PHP, lalu jalankan tes.
3. Naikkan `SG_V23_VERSION` di snippet WordPress dan purge jsDelivr.
4. Jika markup/atribut `data-sg23-*` di form berubah, sesuaikan selektor di
   bagian `init()` pada `sg-kalkulator.js` dan di snippet.
