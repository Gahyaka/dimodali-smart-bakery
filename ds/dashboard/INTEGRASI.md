# DS — dasbor pemilik

Salin isi [repo Streamlit](https://github.com/elvinaa12/dimodali-sales-dashboard/tree/2ba1bd1), termasuk `app.py`, `requirements.txt` (`streamlit>=1.50.0`), `logo.jpg`, `.streamlit/config.toml`, `.streamlit/secrets.toml.example` (tanpa kredensial asli), dan `ds/dashboard/README.md` dalam bahasa Indonesia yang menjelaskan cara menjalankan, 6 tab analitik + forecasting, serta sumber datanya, lalu tinjau bagian **Data Science & Dasbor Analitik** di `README.md` utama saat membuka PR. Selama persiapan demo, portal web tetap menggunakan [deployment Elvina](https://dimodali-sales-dashboard.streamlit.app/). Catat commit sumber saat menyalin kode (`2ba1bd1`).

## Menjalankan setelah kode masuk

Dari folder `ds/dashboard/`, aktifkan lingkungan virtual Python dan jalankan perintah berikut.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Pilih **Unggah File CSV** untuk memakai data simulasi. Untuk Supabase, gunakan akses baca melalui `SUPABASE_DB_URL` atau konfigurasi lokal `.streamlit/secrets.toml`.

## Bukti untuk PR

- Tunjukkan sumber dan periode data, nilai checkout, jumlah pesanan unik serta hasil filter jenis keranjang.
- Periksa isi CSV hasil ekspor untuk tampilan rincian item dan ringkasan pesanan.
- Validasi bersama FS bagaimana paket standar dan custom dikelompokkan. Tunjukkan bahwa pilihan filter mengikuti nilai `order_type` dari sumber.
- Rekam alur dari [portal pemilik](https://dimodali.vercel.app/dashboardanalitik) hingga keluar, termasuk di ponsel.

[Skenario bersama](../../docs/PENGUJIAN.md)
