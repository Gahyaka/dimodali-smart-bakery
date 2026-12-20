# DimoDali Smart Bakery — Frontend (`frontend/`)

Antarmuka web pelanggan dan portal pemilik untuk **Toko Roti DimoDali**, dibangun menggunakan **React 19 + Vite 8 + Tailwind CSS v4 + React Router v7**.

Dokumentasi arsitektur, alur bisnis, integrasi lintas tim, dan panduan lengkap monorepo tersedia pada [`../README.md`](../README.md) serta panduan integrasi lokal di [`INTEGRASI.md`](INTEGRASI.md).

## Fitur Utama

- **Beranda (`/`) & Testimoni Sentimen (`/#testimoni`)**: Produk unggulan, informasi operasional WIB, serta ulasan pelanggan terhubung analisis sentimen AI.
- **Katalog Produk (`/menu`)**: Pencarian dan filter 43 produk resmi beserta informasi masa simpan dan aturan Pre-Order.
- **Simulator Snack Box & Box Hantaran (`/snack-box`)**: Mode *Custom Snack Box* (min. 20 box, + dus Rp1.000/box, PO H-3), *Paket Standar Rp10.000* (Pilihan A/B/C, min. 20 box, PO H-3), dan *Box Hantaran Roti Manis* (mulai 1 box, maks. 10 pcs/box, PO H-1).
- **Rincian Pesanan (`/rincian-pesanan`)**: Validasi tanggal WIB, kalkulasi DP 50% (≥ Rp1.000.000), dan generator pesan & tautan *Order-to-WhatsApp*.
- **Asisten Virtual AI (`/chat-ai` & Floating Bubble)**: Konsultasi katalog dan paket dengan *graceful fallback* ke WhatsApp Admin.
- **Portal Analitik Owner (`/dashboardanalitik`)**: Gerbang login khusus pemilik toko yang menyematkan dasbor analitik Streamlit.

## Menjalankan Secara Lokal

Gunakan **Node.js `>= 20.19.0` atau `>= 22.12.0`** (disarankan Node.js 22 LTS) dan `npm`. Jalankan dari akar monorepo di PowerShell. Jika `.env` sudah ada, pertahankan isinya. Di Bash, gunakan `cp .env.example .env`.

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
# Isi VITE_API_BASE_URL=http://localhost:5000/api/v1 dan konfigurasi lokal lainnya.
npm run dev
```

Aplikasi berjalan di `http://localhost:5173`. Pastikan variabel `VITE_API_BASE_URL`, `VITE_UMKM_WA_NUMBER`, dan `VITE_STREAMLIT_URL` di `.env` sudah disesuaikan (jangan menyimpan rahasia backend di variabel `VITE_*`).

## Verifikasi Kualitas & Build

```powershell
npm run lint
npm run build
```
