# FS — antarmuka pelanggan dan pemilik

Salin isi [frontend](https://github.com/Gahyaka/dimodali-web/tree/b0bdb6c/frontend) ke sini. Sertakan `src/`, aset publik, konfigurasi Vite dan Vercel, `package.json`, `package-lock.json`, `frontend/README.md`, dan `.env.example` dengan nilai contoh, lalu tinjau ringkasan bagian **Full-Stack Web & REST API** di `README.md` utama saat membuka PR.

## Menjalankan setelah kode masuk

Gunakan Node.js yang kompatibel dengan versi Vite pada lockfile. Siapkan `.env` lokal dari contoh. Arahkan `VITE_API_BASE_URL` ke Express, `VITE_STREAMLIT_URL` ke dasbor demo dan `VITE_UMKM_WA_NUMBER` ke tujuan uji. Variabel Vite terlihat di browser. Simpan kunci layanan AI hanya di backend.

Dari folder `frontend/`, jalankan perintah berikut.

```sh
npm ci
npm run lint
npm run build
npm run dev
```

## Bukti untuk PR

- Katalog, filter, kalkulasi Paket Standar dan Custom Snack Box hingga pratinjau WhatsApp.
- Chat AI, respons klarifikasi, kartu produk dan tampilan testimoni.
- Portal pemilik, pemuatan Streamlit serta logout di desktop dan ponsel.

Catat URL lingkungan uji dan hasil tiap alur pada PR. Lihat [skenario bersama](../docs/PENGUJIAN.md).
