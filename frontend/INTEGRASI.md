# FS — antarmuka pelanggan dan pemilik

Salin isi [frontend](https://github.com/Gahyaka/dimodali-web/tree/56f0003/frontend) ke sini. Sertakan `src/`, aset publik, konfigurasi Vite dan Vercel, `package.json`, `package-lock.json`, `frontend/README.md`, dan `.env.example` dengan nilai contoh, lalu tinjau ringkasan bagian **Full-Stack Web & REST API** di `README.md` utama saat membuka PR.

## Menjalankan dan Verifikasi Lokal

Gunakan **Node.js (`>= 20.19.0` atau `>= 22.12.0`)** yang kompatibel dengan `vite` (`^8.3.6`) pada `package-lock.json`. Salin `.env.example` menjadi `.env` (`cp .env.example .env` di Linux/macOS/Bash atau `Copy-Item .env.example .env` di Windows PowerShell), lalu sesuaikan nilainya:

- `VITE_API_BASE_URL` — arahkan ke URL REST API backend Express (lokal: `http://localhost:5000/api/v1`, produksi: URL Railway `/api/v1`).
- `VITE_UMKM_WA_NUMBER` — nomor WhatsApp tujuan pengujian/toko format `628...` (samakan dengan `ADMIN_WHATSAPP_NUMBER` di backend).
- `VITE_STREAMLIT_URL` — tautan aplikasi dasbor Streamlit tim Data Science untuk di-embed pada `/dashboardanalitik`.

> **Catatan Keamanan:** Seluruh variabel `VITE_*` akan masuk ke bundle browser (_client-side_). Jangan pernah menaruh kunci API AI internal, kredensial database, atau `AUTH_SECRET` di `.env` frontend—simpan hanya di backend.

Dari folder `frontend/`, jalankan perintah berikut:

```sh
npm ci
npm run lint
npm run build
npm run dev
```

Aplikasi berjalan di `http://localhost:5173` (atau gunakan `npm run preview` untuk menguji hasil build `dist/`).

## Bukti untuk PR

Sertakan tangkapan layar/rekaman uji singkat beserta URL lingkungan uji (lokal & deployment) untuk alur berikut:

- **Katalog & Peracikan Paket (`/menu`, `/snack-box`, `/rincian-pesanan`):** pencarian/filter kategori & pemuatan gambar (lokal `.webp` + fallback Google Drive), kalkulasi **Custom Snack Box** (min. 20 box, PO H-3, + dus Rp1.000/box), **Paket Standar Rp10.000 (Pilihan A/B/C)**, dan **Box Hantaran Roti Manis** (min. 1 box, maks. 10 pcs/box, PO H-1), penolakan tanggal `H-0` / over-budget, perhitungan **DP 50%** (total ≥ Rp1.000.000), hingga pratinjau & tautan WhatsApp (`wa.me`).
- **Chat AI & Testimoni Sentimen (`/chat-ai`, `/#testimoni`):** pesan sambutan & _quick prompt_, respons RAG, kartu produk terkait, fallback _Mode Bantuan Cepat_ ke WhatsApp saat layanan AI gangguan, serta daftar/filter & pengiriman ulasan pelanggan (`Positif · AI` / `Negatif · AI` / fallback _"Menunggu Klasifikasi AI"_).
- **Portal Pemilik & Responsivitas (`/dashboardanalitik`):** login owner, pemuatan embed dasbor Streamlit (serta tombol _Buka Streamlit Penuh_), aksi _Logout_, auto scroll-to-top saat berpindah halaman, dan tampilan responsif di layar ponsel (`360px–414px`) maupun desktop.

Catat URL lingkungan uji dan hasil tiap alur pada PR. Lihat [skenario bersama](../docs/PENGUJIAN.md).
