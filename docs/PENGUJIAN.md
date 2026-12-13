# Pengujian DimoDali Smart Bakery

## Acuan sebelum integrasi

Hasil berikut berasal dari komponen dan situs demo. Ulangi pengujian pada commit gabungan sebelum memakai hasilnya untuk rilis.

| Lingkup dan tanggal | Skenario | Hasil pengamatan |
| --- | --- | --- |
| [FastAPI lokal](https://github.com/Gahyaka/dimodali-ai-services/tree/4b4e654), 10 Desember 2026 | 50 kasus klasifikasi, routing dan validasi | 49 lulus. SEN-05 menghasilkan label negatif untuk referensi positif. Generasi RAG memakai respons pengganti dan sebagian uji ambang memakai skor yang diatur. |
| [Data simulasi](https://github.com/Gahyaka/dimodali-data-analytics/tree/081b81d), 13 Desember 2026 | Hitung ID unik dan bandingkan jumlah × harga dengan subtotal | 3.703 ID unik dari 3.703 baris. Seluruh subtotal sesuai. |
| [Simulator web](https://dimodali.vercel.app/snack-box), 13 Desember 2026 | Pilih Paket Standar A untuk 19, 20, dan 100 box | 19 ditolak. Pratinjau 20 box berjumlah Rp200.000. Untuk 100 box, total Rp1.000.000 dan DP Rp500.000. Uji berakhir sebelum pengiriman. |
| [Custom Snack Box](https://dimodali.vercel.app/snack-box), 13 Desember 2026 | Pada layar 390 × 844, pilih 20 box dengan anggaran Rp12.000 per box. Sesuaikan isian awal hingga tiap box berisi satu lemper ayam, satu pastel, dan satu kue soes. | Rp8.000 untuk isi dan Rp1.000 untuk dus. Total Rp180.000 tampil hingga jendela konfirmasi. Dialog dibatalkan sebelum pesanan tercatat. |
| [Dasbor mandiri](https://dimodali-sales-dashboard.streamlit.app/), 13 Desember 2026 | Gunakan Supabase periode 1 Desember 2025 sampai 11 Desember 2026. Pilih tampilan ringkasan pesanan, lalu filter SNACKBOX. | Dasbor menyebut 3.714 pesanan saat terhubung. Setelah filter, indikator menampilkan 339 pesanan. Tombol unduh berubah mengikuti tampilan tabel. Berkas hasil unduhan dan sesi login pemilik belum diuji. |

**Catatan untuk FS dan DS.** Pada [kode backend](https://github.com/Gahyaka/dimodali-web/blob/b0bdb6c/backend/src/routes/orders.js#L258-L264), produk berkategori Paket Snack Box ikut menentukan tipe keranjang. Karena itu, 339 pesanan dengan tipe `SNACKBOX` dapat mencakup paket standar. Untuk menghitung paket custom saja, periksa rincian produk dan kelompok isian pada sumber data.

## Uji setelah penggabungan

Untuk setiap baris, isi hasil aktual, commit, tanggal, dan tautan bukti setelah pengujian. Gunakan data demo, nomor uji dan akun uji.

| Pemilik | Tindakan | Hasil yang diharapkan | Hasil dan bukti |
| --- | --- | --- | --- |
| FS | Tambah produk dan paket, periksa tanggal, checkout pada lingkungan uji | Rekap, harga, kode pesanan dan isi WhatsApp konsisten | Belum diuji pada versi gabungan |
| AE dan FS | Minta saran paket sesuai anggaran, kirim pertanyaan di luar topik | Harga cocok dengan katalog, sumber aturan tidak muncul sebagai produk Rp0, topik asing ditangani | Belum diuji pada versi gabungan |
| AE dan FS | Uji ulasan positif, negatif serta gangguan API | Status simpan dan hasil klasifikasi atau pesan pengganti terlihat | Belum diuji pada versi gabungan |
| DS dan FS | Masuk, filter jenis pesanan, bandingkan KPI dengan data sumber, ekspor dan keluar | Jumlah ID unik dan subtotal benar, ekspor sesuai pilihan, portal kembali meminta login | Belum diuji pada versi gabungan |
| PM dan tim | Ulangi alur utama di desktop dan HP dari versi yang akan dikumpulkan | Setiap langkah panduan sesuai aplikasi dan tautan bukti dapat dibuka asesor | Belum diuji pada versi gabungan |
