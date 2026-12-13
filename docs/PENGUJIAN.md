# Pengujian DimoDali Smart Bakery

## Acuan sebelum integrasi

Hasil berikut berasal dari komponen dan situs demo. Ulangi pengujian pada commit gabungan sebelum memakai hasilnya untuk rilis.

| Lingkup dan tanggal | Skenario | Hasil pengamatan |
| --- | --- | --- |
| [FastAPI lokal](https://github.com/Gahyaka/dimodali-ai-services/tree/4b4e654), 10 Desember 2026 | 50 kasus klasifikasi, routing dan validasi | 49 lulus. SEN-05 menghasilkan label negatif untuk referensi positif. Generasi RAG memakai respons pengganti dan sebagian uji ambang memakai skor yang diatur. |
| [Data simulasi](https://github.com/Gahyaka/dimodali-data-analytics/tree/081b81d), 13 Desember 2026 | Hitung ID unik dan bandingkan jumlah × harga dengan subtotal | 3.703 ID unik dari 3.703 baris. Seluruh subtotal sesuai. |
| [Simulator web](https://dimodali.vercel.app/snack-box), 13 Desember 2026 | Pilih Paket Standar A untuk 19, 20, dan 100 box | 19 ditolak. Pratinjau 20 box berjumlah Rp200.000. Untuk 100 box, total Rp1.000.000 dan DP Rp500.000. Uji berakhir sebelum pengiriman. |

## Uji setelah penggabungan

Untuk setiap baris, isi hasil aktual, commit, tanggal, dan tautan bukti setelah pengujian. Gunakan data demo, nomor uji dan akun uji.

| Pemilik | Tindakan | Hasil yang diharapkan | Hasil dan bukti |
| --- | --- | --- | --- |
| FS | Tambah produk dan paket, periksa tanggal, checkout pada lingkungan uji | Rekap, harga, kode pesanan dan isi WhatsApp konsisten | Belum diuji pada versi gabungan |
| AE dan FS | Minta saran paket sesuai anggaran, kirim pertanyaan di luar topik | Harga cocok dengan katalog, sumber aturan tidak muncul sebagai produk Rp0, topik asing ditangani | Belum diuji pada versi gabungan |
| AE dan FS | Uji ulasan positif, negatif serta gangguan API | Status simpan dan hasil klasifikasi atau pesan pengganti terlihat | Belum diuji pada versi gabungan |
| DS dan FS | Masuk, filter jenis pesanan, bandingkan KPI dengan data sumber, ekspor dan keluar | Jumlah ID unik dan subtotal benar, ekspor sesuai pilihan, portal kembali meminta login | Belum diuji pada versi gabungan |
| PM dan tim | Ulangi alur utama di desktop dan HP dari versi yang akan dikumpulkan | Setiap langkah panduan sesuai aplikasi dan tautan bukti dapat dibuka asesor | Belum diuji pada versi gabungan |
