# FS — API pemesanan dan layanan web

Salin isi [backend](https://github.com/Gahyaka/dimodali-web/tree/b0bdb6c/backend) ke sini, termasuk kode Express, schema dan konfigurasi Prisma, berkas paket, lockfile, konfigurasi Railway serta contoh environment yang sudah disanitasi. Sertakan juga `README.md` lengkap dari root `dimodali-web` sebagai `backend/README.md`, lalu tinjau ringkasan bagian **Full-Stack Web & REST API** di `README.md` utama bila ada pembaruan.

## Menjalankan setelah kode masuk

Siapkan `.env` lokal sesuai `.env.example` dan gunakan database uji dengan skema yang sesuai. Cek `DATABASE_URL`, `DIRECT_URL`, `FRONTEND_URL` dan konfigurasi akun demo. Pastikan `AI_SERVICE_BASE_URL` menunjuk prefix API FastAPI dan nilai `AI_SERVICE_API_KEY` cocok dengan `INTERNAL_API_KEY` di layanan AI.

Dari folder `backend/`, jalankan perintah berikut.

```sh
npm ci
npm run dev
```

Instalasi menjalankan `prisma generate`. Cek `GET /api/v1/health`, lalu periksa respons untuk katalog, input tidak valid dan kegagalan layanan AI.

## Bukti untuk PR

- Gunakan nomor dan database uji untuk memeriksa checkout, data `orders` dan `order_items`, serta pesan WhatsApp.
- Tunjukkan cara portal memeriksa sesi pemilik, cara chat disimpan, dan hasil klasifikasi ulasan.
- Cocokkan arti `order_type`, `item_group_id`, `subtotal` dan waktu checkout dengan tim DS.

[Skenario bersama](../docs/PENGUJIAN.md)
