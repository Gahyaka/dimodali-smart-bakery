# Pengujian DimoDali Smart Bakery

**Ruang lingkup per 20 Desember 2026.** Pemeriksaan berkas mengacu pada [kode gabungan 46cb42c](https://github.com/Gahyaka/dimodali-smart-bakery/tree/46cb42c) (pasca-merge `fix/ds-minor-review` `d4ffa81` yang menyamakan `ds/dashboard/app.py` dengan `elvinaa12/dimodali-sales-dashboard@2ba1bd1`). Hasil verifikasi gabungan pada commit final masih menunggu laporan uji lintas layanan (M4) dan akan dimutakhirkan pada bagian akhir dokumen ini. Uji komponen, laporan tim dan pemeriksaan situs sebelumnya dicatat terpisah beserta tanggalnya.

## Pemeriksaan ulang 17 Desember

| Objek | Langkah | Hasil dan batas pemeriksaan |
| --- | --- | --- |
| [CSV transaksi](../ds/data/) | Gabungkan 910 dan 2.793 baris. Hitung ID unik, nilai kosong dan hasil perkalian jumlah dengan harga satuan. | 3.703 ID unik, 0 nilai kosong, seluruh subtotal sesuai. Total simulasi Rp286.395.500. Urutan jumlah box standar adalah C (5.585), A (5.105), B (4.605). |
| [Peramalan](../ds/data/forecasting_dimodali.py) | Susun seri 362 hari, buang tujuh hari awal untuk fitur historis dan gunakan 284 hari latih serta 71 hari uji. | Perhitungan ulang Ridge menghasilkan MAE 1.2729, RMSE 1.4396, MAPE 12.8306% dan R² 0.3762. RMSE Lag-7 sebesar 1.7361. Skor satu langkah ini dipakai saat memilih model. Belum ada evaluasi independen untuk setiap horizon. |
| [Paket standar](https://dimodali.vercel.app/snack-box) | Coba 19, 20 dan 100 box. Periksa tanggal pengambilan. | Pada 19 box tombol belum aktif. Total 20 box Rp200.000. Total 100 box Rp1.000.000 dengan DP Rp500.000. Besok belum dapat dipilih. Tanggal paling awal tiga hari setelah pemesanan. |
| Custom Snack Box | Tetapkan anggaran Rp5.000 per box untuk susunan senilai Rp11.500 per box. | Selisih Rp6.500 per box dan tombol lanjut nonaktif. |
| Web pelanggan dan portal | Buka enam rute pada lebar 390 piksel. | Tidak teramati luapan horizontal. Portal menampilkan formulir login. Tidak ada login, pesanan, ulasan atau pesan WhatsApp baru pada pemeriksaan ini. |
| [Kesehatan backend](https://dimodali-production.up.railway.app/api/v1/health) dan [Swagger AI](https://dimodali-ai-services.onrender.com/docs) | Periksa respons halaman. | Keduanya merespons HTTP 200. Status dokumentasi tidak membuktikan kemampuan inferensi. |

## Pengujian otomatis katalog

Jalankan `npm --prefix backend test` dari akar monorepo. Pada 17 Desember 2026, kelima [uji katalog](../backend/test/catalog.test.js) lulus secara lokal dengan Node.js 20.17.0. Skrip ini hanya menggunakan modul bawaan Node.js. Untuk menjalankan keseluruhan web, ikuti versi Node.js dalam [panduan instalasi](../README.md).

1. Periksa jumlah ID unik dan harga satuan untuk 43 produk.
2. Cocokkan katalog dan aturan pemesanan di backend, AI dan DS.
3. Periksa harga Rp10.000, minimal 20 kotak dan waktu persiapan tiga hari untuk paket A, B dan C.
4. Cocokkan batas jumlah, biaya dus dan waktu persiapan rekomendasi dengan aturan snack box.
5. Cocokkan ID isian setiap rekomendasi, lalu hitung ulang total dan pastikan biaya dus ditambahkan sekali jika disertakan.

Pengujian ini tidak mengirim permintaan ke API, database, WhatsApp atau layanan AI.

## Pengujian yang dilaporkan tim

Rujukan untuk asesor tersedia di Bagian 5 Project Brief, termasuk Dokumen Testing FS dan bukti dasbor. Tanggal berikut menunjukkan kapan data diperiksa atau dilaporkan.

- **14 Desember, SQL dan dasbor.** Tim mencocokkan 3.716 pesanan dan nilai checkout Rp290.229.500. Filter `SNACKBOX` menghasilkan 339 pesanan senilai Rp153.150.000.
- **15 Desember, laporan web.** Tim mencatat empat skenario simulator, dua alur checkout (`MIXED` dengan DP 50% dan `SINGLE` dengan pengambilan esok hari), login dan logout pemilik, serta tampilan 390 × 844 dan 1280 × 800. Tim mempersingkat batas waktu respons menjadi 50 ms saat menguji penanganan gangguan chat dan ulasan. Pada chat, pengguna dapat membuka Mode Bantuan Cepat dan menghubungi admin melalui WhatsApp.
- **16 Desember, tangkapan layar dasbor.** Terlihat 3.717 pesanan senilai Rp290.312.500. Jumlah ini berasal dari waktu pengamatan berbeda. Penyebab selisih belum ditelusuri per ID. Nilai checkout mencakup simulasi dan pengujian web, sedangkan pembayaran dikonfirmasi terpisah.
- **Sumber jawaban chat.** Tim melaporkan pengujian API setelah [filter dokumen produk](../ai/app/services/rag_service.py) dan [pemeriksaan harga katalog](../backend/src/routes/chat.js) diterapkan. Kartu aturan Rp0 tidak muncul dalam skenario tersebut. Uji akurasi jawaban lintas skenario masih diperlukan.

## Bukti komponen pada 10–13 Desember

Hasil ini tetap mengacu pada versi dan tanggal masing-masing pengujian.

| Lingkup dan tanggal | Skenario | Hasil pengamatan |
| --- | --- | --- |
| [FastAPI lokal](https://github.com/Gahyaka/dimodali-ai-services/tree/4b4e654), 10 Desember 2026 | 50 kasus klasifikasi, routing dan validasi | 49 lulus. SEN-05 menghasilkan label negatif untuk referensi positif. Generasi RAG memakai respons pengganti dan sebagian uji ambang memakai skor yang diatur. |
| [Data simulasi](https://github.com/Gahyaka/dimodali-data-analytics/tree/081b81d), 13 Desember 2026 | Hitung ID unik dan bandingkan jumlah × harga dengan subtotal | 3.703 ID unik dari 3.703 baris. Seluruh subtotal sesuai. |
| [Simulator web](https://dimodali.vercel.app/snack-box), 13 Desember 2026 | Pilih Paket Standar A untuk 19, 20, dan 100 box | 19 ditolak. Pratinjau 20 box berjumlah Rp200.000. Untuk 100 box, total Rp1.000.000 dan DP Rp500.000. Uji berakhir sebelum pengiriman. |
| [Custom Snack Box](https://dimodali.vercel.app/snack-box), 13 Desember 2026 | Pada layar 390 × 844, pilih 20 box dengan anggaran Rp12.000 per box. Sesuaikan isian awal hingga tiap box berisi satu lemper ayam, satu pastel, dan satu kue soes. | Rp8.000 untuk isi dan Rp1.000 untuk dus. Total Rp180.000 tampil hingga jendela konfirmasi. Dialog dibatalkan sebelum pesanan tercatat. |
| [Dasbor mandiri](https://dimodali-sales-dashboard.streamlit.app/), 13 Desember 2026 | Gunakan Supabase periode 1 Desember 2025 sampai 11 Desember 2026. Pilih tampilan ringkasan pesanan, lalu filter SNACKBOX. | Dasbor menyebut 3.714 pesanan saat terhubung. Setelah filter, indikator menampilkan 339 pesanan. Tombol unduh berubah mengikuti tampilan tabel. Berkas hasil unduhan dan sesi login pemilik belum diuji. |

**Catatan untuk FS dan DS.** Pada [kode backend](../backend/src/routes/orders.js#L260-L264) (sumber `dimodali-web@56f0003`), produk berkategori Paket Snack Box ikut menentukan tipe keranjang. Karena itu, 339 pesanan dengan tipe `SNACKBOX` dapat mencakup paket standar. Untuk menghitung paket custom saja, periksa rincian produk dan kelompok isian pada sumber data.

## Verifikasi yang perlu diulang pada satu versi gabungan

Catat commit tiap layanan, tanggal, data uji, hasil aktual dan tautan bukti pada setiap baris. Gunakan akun dan nomor uji. Hindari menyertakan identitas pribadi dalam bukti.

| Pemilik | Tindakan | Hasil yang diharapkan | Hasil dan bukti |
| --- | --- | --- | --- |
| FS | Tambah produk dan paket, periksa tanggal, checkout pada lingkungan uji | Rekap, harga, kode pesanan dan isi WhatsApp konsisten | Uji 17 Desember berhenti di pratinjau. Cocokkan rekaman checkout lengkap dengan commit rilis. |
| AE dan FS | Minta saran paket sesuai anggaran, kirim pertanyaan di luar topik | Harga cocok dengan katalog, sumber aturan tidak muncul sebagai produk Rp0, topik asing ditangani | Ada bukti filter produk dan uji komponen. Ulangi permintaan anggaran dan luar topik dari web. |
| AE dan FS | Uji ulasan positif, negatif serta gangguan API | Status simpan dan hasil klasifikasi atau pesan pengganti terlihat | Tim menguji gangguan. Periksa label kedua jenis ulasan dan hasil simpan pada versi yang sama. |
| DS dan FS | Masuk, filter jenis pesanan, bandingkan KPI dengan data sumber, ekspor dan keluar | Jumlah ID unik dan subtotal benar, ekspor sesuai pilihan, portal kembali meminta login | KPI sudah dicocokkan pada 14 Desember. Periksa isi berkas ekspor dan status sesi setelah logout. |
| PM dan tim | Ulangi alur utama di desktop dan HP dari versi yang akan dikumpulkan | Setiap langkah panduan sesuai aplikasi dan tautan bukti dapat dibuka asesor | Lebar 390 piksel sudah diperiksa. Ulangi seluruh langkah panduan pada dua ukuran dan periksa akses bukti. |
