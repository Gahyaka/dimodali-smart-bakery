# DimoDali Smart Bakery

**Tim A26-CS039 · Capstone Asah 2026**

Toko Roti DimoDali menerima pesanan melalui toko dan WhatsApp. Aplikasi membantu pelanggan memilih menu, menghitung biaya snack box, bertanya kepada asisten AI, lalu mengirim rincian pesanan ke admin. Pemilik dapat memeriksa pola checkout melalui dasbor.

[Website](https://dimodali.vercel.app/) · [Portal pemilik](https://dimodali.vercel.app/dashboardanalitik) · [Dokumentasi API AI](https://dimodali-ai-services.onrender.com/docs) · [Catatan pengujian](docs/PENGUJIAN.md)

## Struktur repositori

```text
dimodali-smart-bakery/
├── .github/
│   └── pull_request_template.md
├── frontend/                  # FS — antarmuka React dan Vite
│   └── INTEGRASI.md
├── backend/                   # FS — API Express dan Prisma
│   └── INTEGRASI.md
├── ai/                        # AE — FastAPI, model, RAG dan notebook
│   └── INTEGRASI.md
├── ds/
│   ├── data/                  # DS — katalog, data simulasi dan analisis
│   │   └── INTEGRASI.md
│   └── dashboard/             # DS — dasbor Streamlit
│       └── INTEGRASI.md
├── docs/
│   └── PENGUJIAN.md           # Hasil uji dan skenario lintas role
├── .gitignore
└── README.md
```

Buka `INTEGRASI.md` di folder tujuan untuk melihat berkas yang perlu disalin, cara menjalankan komponen, dan bukti uji yang perlu disertakan. Setelah penggabungan, jalur masuk utama adalah `frontend/package.json`, `backend/package.json`, `ai/app/main.py`, dan `ds/dashboard/app.py`. Katalog serta data simulasi ditempatkan langsung di `ds/data/`.

## Status integrasi

Repositori ini disiapkan untuk pengumpulan kode tim. Folder awal berisi panduan integrasi. Setiap role memasukkan versi yang sudah diuji melalui pull request (PR). Selama konsolidasi, demo menggunakan deployment yang sudah terhubung, termasuk Streamlit dari repo Elvina.

| Role | Penanggung jawab | Tujuan di repo ini | Sumber acuan |
| --- | --- | --- | --- |
| FS | Revo dan Yezha | [frontend/](frontend/INTEGRASI.md) | [React dan Vite](https://github.com/Gahyaka/dimodali-web/tree/b0bdb6c/frontend) |
| FS | Revo dan Yezha | [backend/](backend/INTEGRASI.md) | [Express dan Prisma](https://github.com/Gahyaka/dimodali-web/tree/b0bdb6c/backend) |
| AE | Fairuz dan Faqih | [ai/](ai/INTEGRASI.md) | [FastAPI, model, dan notebook](https://github.com/Gahyaka/dimodali-ai-services/tree/4b4e654) |
| DS | Pebri dan Elvina | [ds/data/](ds/data/INTEGRASI.md) | [Katalog dan data simulasi](https://github.com/Gahyaka/dimodali-data-analytics/tree/081b81d) |
| DS | Elvina dan Pebri | [ds/dashboard/](ds/dashboard/INTEGRASI.md) | [Streamlit](https://github.com/elvinaa12/dimodali-sales-dashboard/tree/3f7bc9d) |

Tautan sumber menunjuk versi yang diperiksa pada 13 Desember 2026. Cantumkan commit sebenarnya di PR jika memakai versi yang lebih baru.

## Cara memasukkan bagian tim

1. Clone repositori ini. Buat branch dari `main` terbaru. Contoh berikut untuk FS. AE dan DS bisa memakai `integrasi/ae`, `integrasi/ds-data`, atau `integrasi/ds-dashboard`.
2. Salin **isi** direktori sumber ke tujuan pada tabel. Contohnya, `frontend/package.json` berada langsung di `frontend/`. Pertahankan struktur impor dan file konfigurasi yang diperlukan. Tinggalkan folder `.git` dari repo asal, dependensi lokal, dan kredensial di luar salinan.
3. Jalankan pemeriksaan pada panduan komponen. Tinjau berkas yang akan masuk sebelum commit.
4. Push branch dan buka PR ke `main`. Sertakan commit sumber, bukti uji, dan kendala. Fairuz meninjau integrasi dan memperbarui [catatan pengujian](docs/PENGUJIAN.md) sesudah penggabungan.

```sh
git clone https://github.com/Gahyaka/dimodali-smart-bakery.git
cd dimodali-smart-bakery
git switch -c integrasi/fs
```

Setelah menyalin dan menguji bagian FS, periksa daftar berkas dan isi perubahan yang akan masuk ke commit. Untuk role lain, sesuaikan folder dan pesan commit.

```sh
git add -- frontend backend
git diff --cached --stat
git diff --cached --check
git diff --cached
```

**Sebelum commit**, pastikan contoh konfigurasi hanya berisi nilai contoh. Periksa juga keluaran notebook, tangkapan layar, dan berkas data. Simpan kredensial, cadangan database, dan ekspor pesanan pelanggan di luar repositori. Untuk membatalkan penambahan satu berkas tanpa menghapus salinan lokal, jalankan `git restore --staged -- nama-berkas`.

```sh
git commit -m "Integrasikan katalog web dan API pemesanan"
git push -u origin HEAD
```

## Alur aplikasi

- **Pemesanan.** React memanggil Express. Backend memvalidasi jumlah, harga dan tanggal, menyimpan checkout di Supabase, lalu membuat pesan WhatsApp. Admin mengonfirmasi pesanan dan pembayaran.
- **Asisten dan ulasan.** Express meneruskan permintaan ke FastAPI. Model intent menentukan alur percakapan. RAG memakai katalog untuk menjawab pertanyaan produk. Model sentimen mengklasifikasikan ulasan.
- **Dasbor.** Portal pemilik menyematkan Streamlit. Dasbor membaca data pesanan dan rincian item atau menerima CSV. Nilai checkout dapat mencakup pesanan yang belum dibayar.

## Sebelum pengumpulan

- [ ] Pastikan semua komponen dapat dijalankan dari clone baru dengan contoh konfigurasi tanpa rahasia.
- [ ] Cocokkan versi katalog, label intent, kontrak API dan skema pesanan antarrole.
- [ ] Verifikasi alur pelanggan dan pemilik, termasuk di ponsel, lalu catat bukti beserta commit uji.
- [ ] Periksa akses asesor ke repo, panduan, slide dan video. Cantumkan tautan versi pengumpulan pada Project Brief.
