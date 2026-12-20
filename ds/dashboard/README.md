# Dasbor Analitik Penjualan & Peramalan — Toko Roti DimoDali (`ds/dashboard/`)

Dasbor interaktif berbasis **Streamlit** untuk pemilik **Toko Roti DimoDali** (Tim Capstone Asah 2026 — `A26-CS039`, disusun oleh **Elvina** & **Paulus Pebrianto**).

- **Dasbor Live (Production Demo):** https://dimodali-sales-dashboard.streamlit.app/
- **Embed Portal Pemilik Web:** https://dimodali.vercel.app/dashboardanalitik
- **Repositori Sumber Deployment:** [elvinaa12/dimodali-sales-dashboard](https://github.com/elvinaa12/dimodali-sales-dashboard/tree/2ba1bd1)

---

## 📊 Fitur & Tab Analitik (6 Tab)

1. **🏆 Produk Terlaris & Kategori:** Top 5 produk makanan non-kemasan (filter satuan/hantaran vs isian snack box) & proporsi kontribusi nilai checkout per kategori.
2. **⏰ Jam Checkout & Tren Harian:** Pola jam ramai pemesanan WIB (`07.00` & `16.00–18.00` WIB) dan perbandingan tren bulanan.
3. **🛍️ Tipe Pesanan & Kebijakan DP:** Sebaran keranjang (`SINGLE`, `SNACKBOX`, `MIXED`) serta deteksi pesanan wajib DP 50% (`>= Rp1.000.000`).
4. **📦 Kombinasi Snack Box (Market Basket):** Frekuensi kombinasi racikan *Custom Snack Box* berbasis `item_group_id` serta panduan Paket Standar A, B, dan C.
5. **📑 Eksplorasi & Ekspor CSV:** Pratinjau rincian item (`order_items`) dan ringkasan header (`orders`) beserta unduh CSV sesuai filter aktif.
6. **🔮 Prediksi Pesanan (ML):** Model *time-series forecasting* harian (`3 / 7 / 14 hari ke depan`) menggunakan `Ridge Regression` (dibandingkan dengan `Random Forest`, `Gradient Boosting`, dan `Naive Lag-7`), dilengkapi evaluasi dampak *Feature Engineering*, metrik uji kronologis `80:20` (`MAE`, `RMSE`, `MAPE`, `R²`), serta batas penerapan model.

---

## 🔌 Sumber Data & Catatan Privasi

Dasbor mendukung dua sumber data dari sidebar:
1. **Database Live (Supabase):** Membaca tabel `public.orders` dan `public.order_items` melalui akun *read-only* `ds_reader`.
2. **Unggah File CSV:** Memuat berkas simulasi seperti `dummy_transactions.csv` atau hasil ekspor rincian pesanan.

> **Transparansi Data Demo:** Dasbor menampilkan label **`Mode: Data Demo & Uji Coba`** karena mencakup data simulasi terkalibrasi *Zero-PII* serta pesanan uji coba web (nilai checkout tercatat sebelum konfirmasi pembayaran).

Dua CSV berisi simulasi. Data web dapat memuat catatan bebas pada `orders.notes`. Gunakan contoh tanpa identitas pribadi. Periksa kolom yang ikut diekspor sebelum membagikan CSV. Akses ke URL Streamlit langsung perlu dikelola terpisah dari login portal web. [Lihat hasil pemeriksaan per tanggal](../../docs/PENGUJIAN.md).

---

## 🚀 Cara Menjalankan Secara Lokal

Dari direktori `ds/dashboard/`:

```bash
python -m pip install -r requirements.txt
# Opsional untuk koneksi Supabase lokal (atau langsung pakai opsi Unggah File CSV):
# cp .streamlit/secrets.toml.example .streamlit/secrets.toml
python -m streamlit run app.py
```

Di Windows PowerShell, gunakan `Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml` atau jalankan lewat environment variable:
```powershell
$env:SUPABASE_DB_URL="postgresql+psycopg://USER:PASSWORD@HOST:PORT/postgres?sslmode=require"
python -m streamlit run app.py
```
(Di Bash, gunakan `export SUPABASE_DB_URL="postgresql+psycopg://USER:PASSWORD@HOST:PORT/postgres?sslmode=require"`.)
