# DS — data, kamus dan analisis

Salin katalog, dataset intent dan CSV simulasi dari [repo analitik](https://github.com/Gahyaka/dimodali-data-analytics/tree/081b81d). Sertakan `README.md` dari `dimodali-data-analytics` sebagai `ds/data/README.md`, tambahkan notebook pengolahan dan analisis, cara menjalankan, serta kamus data, lalu tinjau ringkasan bagian **Data Science & Dasbor Analitik** di `README.md` utama saat membuka PR. Gunakan data yang dapat dibagikan dan jelaskan sumber, periode serta keterbatasannya.

| Berkas | Fungsi | Pemeriksaan sebelum penggabungan |
| --- | --- | --- |
| `menu_catalog.json` | Dasar menu dan aturan toko | Cocokkan ID, harga, ketersediaan dan versi dengan FS dan AE. |
| `intent_dataset.csv` | Teks, label intent dan split | Cocokkan dengan `ai/data/` serta periksa duplikasi antarsplit. |
| `dummy_transactions.csv` dan `dummy_transactions_tambahan.csv` | Simulasi untuk analisis | Periksa ID unik, periode, jumlah unit dan subtotal. |

Pada commit `081b81d`, kedua CSV memuat 910 dan 2.793 baris dengan satu baris per ID. Untuk menilai kombinasi isian, pakai rincian beberapa item dalam paket yang sama dan dokumentasikan pengelompokan berdasarkan pesanan serta paket.

## Bukti untuk PR

Sertakan pertanyaan bisnis, hasil perhitungan yang bisa diulang, temuan, rekomendasi dan batas penerapan ke data toko. Tunjukkan perbandingan satu sampel hasil perhitungan manual dengan indikator dasbor untuk sumber dan filter yang sama.

[Skenario bersama](../../docs/PENGUJIAN.md)
