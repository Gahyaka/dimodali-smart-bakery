# DS — data, kamus dan analisis

Salin katalog, dataset intent, CSV simulasi, serta notebook & skrip EDA dan forecasting dari [repo analitik](https://github.com/Gahyaka/dimodali-data-analytics/tree/bebf26e). Sertakan `README.md` dari `dimodali-data-analytics` sebagai `ds/data/README.md`, tambahkan `requirements.txt`, notebook pengolahan/analisis/forecasting, cara menjalankan, serta kamus data, lalu tinjau ringkasan bagian **Data Science & Dasbor Analitik** di `README.md` utama saat membuka PR. Gunakan data yang dapat dibagikan dan jelaskan sumber, periode serta keterbatasannya.

| Berkas | Fungsi | Pemeriksaan sebelum penggabungan |
| --- | --- | --- |
| `menu_catalog.json` | Dasar menu dan aturan toko | Cocokkan ID, harga, ketersediaan dan versi dengan FS dan AE. |
| `intent_dataset.csv` | Teks, label intent dan split | Cocokkan dengan `ai/data/` serta periksa duplikasi antarsplit. |
| `dummy_transactions.csv` dan `dummy_transactions_tambahan.csv` | Simulasi untuk analisis | Periksa ID unik, periode, jumlah unit dan subtotal. |
| `eda_dimodali.ipynb` / `eda_dimodali.py` | Data wrangling & EDA 4 pertanyaan bisnis | Pastikan output tereksekusi & angka selaras dengan dasbor. |
| `forecasting_dimodali.ipynb` / `forecasting_dimodali.py` | Model prediksi pesanan harian (`80:20` temporal split) | Pastikan perbandingan model, dampak FE, & keterbatasan tercatat. |
| `requirements.txt` | Daftar dependensi lokal (`pandas`, `numpy`, `matplotlib`, `scikit-learn`) | Jalankan `python -m pip install -r requirements.txt` sebelum skrip. |

Pada commit `bebf26e`, kedua CSV memuat 910 dan 2.793 baris (total 3.703 baris selama 362 hari) dengan satu baris per ID, serta 43 produk di `menu_catalog.json` telah disamakan dengan versi AI & Web. Untuk menilai kombinasi isian, pakai rincian beberapa item dalam paket yang sama dan dokumentasikan pengelompokan berdasarkan pesanan serta paket.

## Bukti untuk PR

Sertakan pertanyaan bisnis, hasil perhitungan yang bisa diulang, temuan, rekomendasi dan batas penerapan ke data toko. Tunjukkan perbandingan satu sampel hasil perhitungan manual dengan indikator dasbor untuk sumber dan filter yang sama.

[Skenario bersama](../../docs/PENGUJIAN.md)
