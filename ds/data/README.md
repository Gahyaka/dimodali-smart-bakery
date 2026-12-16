# DimoDali Smart Bakery — Data Science & Analytics (`dimodali-data-analytics`)

Repositori aset data, kamus menu, skrip *Exploratory Data Analysis* (EDA), dan dokumentasi Data Science untuk proyek **Capstone Asah 2026 — Tim A26-CS039 (Toko Roti DimoDali)**.

## 📁 Daftar Berkas Utama

| Berkas | Deskripsi | Penggunaan Lintas Tim |
| :--- | :--- | :--- |
| `menu_catalog.json` | Kamus data katalog resmi berisi 43 produk Toko Roti DimoDali beserta harga, masa simpan, batas PO (`H-1`/`H-3`), varian, dan aturan paket Snack Box. | Basis katalog web (Full-Stack) & *knowledge base* RAG Chatbot (Gen AI). |
| `intent_dataset.csv` | Dataset klasifikasi 5 kelas intent (`tanya_produk`, `rekomendasi_paket`, `aturan_pemesanan`, `keluhan`, `out_of_scope`) sebanyak 450 baris seimbang (`400 train`, `25 val`, `25 test`) yang disusun DS dan difinalisasi bersama tim Gen AI. | Data latih, validasi, dan uji model klasifikasi intent pada `dimodali-ai-services`. |
| `dummy_transactions.csv` | Dataset transaksi simulasi (910 baris, Sep–Nov 2026) yang dikalibrasi dengan jam buka & pola belanja UMKM tanpa identitas pribadi pelanggan (*Zero PII*). | Seeder awal database Supabase & analisis EDA. |
| `dummy_transactions_tambahan.csv` | Dataset transaksi simulasi lanjutan (2.793 baris, Des 2025–Agu 2026) untuk melengkapi rentang data 1 tahun penuh (total 3.703 baris simulasi). | Seeder database Supabase & analisis tren bulanan di dasbor Streamlit. |
| `eda_dimodali.ipynb` | Notebook EDA & *Data Wrangling* (*Assessing → Cleaning → Visualisasi*) yang menjawab 4 pertanyaan bisnis UMKM. | Dokumentasi & bukti analisis Data Science. |
| `eda_dimodali.py` | Skrip Python versi ringkas untuk menjalankan ulang ringkasan wrangling & metrik EDA di terminal. | Eksekusi ulang metrik EDA secara lokal. |
| `forecasting_dimodali.ipynb` | Notebook *Time-Series Forecasting* pesanan harian (`80:20` split kronologis, evaluasi *Feature Engineering*, perbandingan 3 model regresi + Naive Lag-7, proyeksi 7 hari ke depan, dan keterbatasan model). | Bukti Side Quest *Model Prediksi* & basis tab prediksi dasbor. |
| `forecasting_dimodali.py` | Skrip Python versi ringkas untuk menjalankan ulang pelatihan & evaluasi model forecasting di terminal. | Verifikasi metrik prediksi secara lokal. |

> **Catatan Kepatuhan Privasi (Zero PII) & Data Demo:** Seluruh dataset transaksi (`dummy_transactions.csv` & `dummy_transactions_tambahan.csv`) merupakan **data simulasi terkalibrasi** dan tidak menyimpan nama, nomor HP, maupun alamat pelanggan. Data ini tidak merepresentasikan omzet riil Toko Roti DimoDali.

---

## 📋 Kamus Data Singkat (`dummy_transactions*.csv`)

| Kolom | Tipe | Keterangan |
| :--- | :--- | :--- |
| `order_id` | String | Kode unik transaksi simulasi (contoh: `ORD-20260901-0008`). |
| `created_at` | Datetime (WIB) | Waktu pencatatan transaksi dalam zona waktu `Asia/Jakarta`. |
| `item_name` | String | Nama produk atau paket yang dipesan (merujuk `menu_catalog.json`). |
| `category` | String | Kategori produk (*Paket Snack Box*, *Kue dan Dessert*, *Roti Manis dan Pastry*, dll.). |
| `quantity` | Integer | Jumlah unit (`pcs`, `loyang`, atau `box`) yang dipesan. |
| `unit_price` | Integer | Harga satuan dalam Rupiah. |
| `total_price` | Integer | Subtotal transaksi (`quantity * unit_price`) dalam Rupiah. |
| `payment_method` | String | Metode pembayaran simulasi (`Tunai`, `QRIS`, `Transfer Bank`). |
| `channel` | String | Saluran pemesanan (`offline` toko fisik / `online` web & WhatsApp). |

---

## 🔍 Ringkasan 4 Pertanyaan Bisnis & Temuan (Data Simulasi 3.703 Baris)

1. **Produk & Kategori Terlaris:** *Paket Snack Box 10k — Pilihan C* mencatat unit tertinggi (5.585 box / 36,5%), diikuti *Pilihan A* (5.105 box / 33,4%) dan *Pilihan B* (4.605 box / 30,1%). Kategori *Paket Snack Box* menyumbang 53,41% dari total nilai checkout simulasi (`Rp 286.395.500`).
2. **Jam Ramai & Tren Bulanan (WIB):** Puncak pagi terjadi pukul **07.00 WIB** (884 transaksi) dan puncak sore pukul **16.00–18.00 WIB** (1.452 transaksi).
3. **Nilai Rata-rata Pesanan (AOV) & DP 50%:** Pesanan `online` memiliki AOV lebih tinggi (`Rp 330.461`) dibanding `offline` (`Rp 36.912`) karena dominasi pesanan partai besar (*Snack Box*), dengan 23 transaksi bernilai `>= Rp 1.000.000` (wajib DP 50%).
4. **Rekomendasi Paket Snack Box:** Tiga pilihan paket standar Rp10.000 (A, B, C) dan *Custom Snack Box* menjadi acuan utama pada dasbor analitik Streamlit.

---

## 🔮 Ringkasan Model Prediksi Pesanan Harian (`forecasting_dimodali.ipynb`)

- **Tugas & Pembagian Data:** *Time-series forecasting* jumlah pesanan harian pada `362` hari simulasi (`355` hari siap fitur setelah `lag_7`), dibagi kronologis `80:20` tanpa kebocoran data (`284` hari latih `2025-12-08` s.d. `2026-09-17`, `71` hari uji `2026-09-18` s.d. `2026-11-27`).
- **Dampak Feature Engineering (`Baseline Kalender` → `Temporal + Lag + Rolling`):** Penambahan `day_of_week`, `is_weekend`, `sin/cos_dow`, `is_payday`, `lag_1`, `lag_7`, `rolling_mean_7`, dan `rolling_std_7` menurunkan RMSE test seluruh model secara konsisten (**Ridge:** `1,8230 → 1,4396` / `-21,0%`; **Random Forest:** `2,0256 → 1,4456` / `-28,6%`; **Gradient Boosting:** `2,3620 → 1,5390` / `-34,8%`).
- **Model Terbaik:** **Ridge Regression** (`MAE = 1,2729`, `RMSE = 1,4396`, `MAPE = 12,83%`, `R² = 0,3762`) mengungguli `Random Forest` (`RMSE = 1,4456`), `Gradient Boosting` (`RMSE = 1,5390`), dan `Naive Lag-7` (`RMSE = 1,7361`).
- **Integrasi & Keterbatasan:** Hasil prediksi terintegrasi pada tab `🔮 Prediksi Pesanan (ML)` di dasbor Streamlit yang ter-embed di portal owner web (`/dashboardanalitik`). Berbasis data simulasi dan belum memasukkan faktor libur nasional atau promo mendadak.

---

## 📊 Tautan Dasbor Analitik (Streamlit)

- **Dasbor Live:** https://dimodali-sales-dashboard.streamlit.app/
- **Repositori Kode Dasbor:** https://github.com/elvinaa12/dimodali-sales-dashboard

### Cara Menjalankan EDA & Forecasting Secara Lokal
```bash
pip install pandas numpy matplotlib seaborn scikit-learn
python eda_dimodali.py
python forecasting_dimodali.py
```
