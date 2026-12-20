# FS — API pemesanan dan layanan web

Salin isi [backend](https://github.com/Gahyaka/dimodali-web/tree/56f0003/backend) ke sini, termasuk kode Express, schema dan konfigurasi Prisma, berkas paket, lockfile, konfigurasi Railway serta contoh environment yang sudah disanitasi. Sertakan juga `README.md` lengkap dari root `dimodali-web` sebagai `backend/README.md`, lalu tinjau ringkasan bagian **Full-Stack Web & REST API** di `README.md` utama bila ada pembaruan.

## Menjalankan setelah kode masuk

Siapkan `.env` lokal sesuai `.env.example` dan gunakan database uji dengan skema yang sesuai. Cek `DATABASE_URL`, `DIRECT_URL`, `FRONTEND_URL` dan konfigurasi akun demo. Pastikan `AI_SERVICE_BASE_URL` menunjuk prefix API FastAPI dan nilai `AI_SERVICE_API_KEY` cocok dengan `INTERNAL_API_KEY` di layanan AI.

Dari folder `backend/`, jalankan perintah berikut:

```sh
npm ci
npx prisma db push
npm run dev
```

_(Instalasi `npm ci` otomatis menjalankan `prisma generate` lewat `postinstall`; `npx prisma db push` menyinkronkan tabel ke database uji.)_

Setelah server berjalan di `http://localhost:5000/api/v1`, verifikasi:

1. `GET /api/v1/health` mengembalikan `200` dengan `database: "CONNECTED"`.
2. `GET /api/v1/products` (termasuk pencarian/filter & resolusi `image_url`/`fallback_image_url`) dan `GET /api/v1/products/recommendations`.
3. Penolakan input tidak valid (`400`) oleh validasi Zod pada `POST /api/v1/orders`, `/reviews`, dan `/chat`.
4. Simulasi kegagalan layanan AI: `POST /api/v1/chat` tetap mengembalikan `200` dengan pesan fallback + `action` `wa_redirect`, dan `POST /api/v1/reviews` tetap menyimpan ulasan (`201`) dengan `sentiment_label: null`.

## Bukti untuk PR

Sertakan bukti hasil uji dan ringkasan database untuk alur berikut:

- **Checkout, DB & WhatsApp (`POST /api/v1/orders`):** Pengujian nomor & database uji untuk transaksi `SINGLE` (termasuk Box Hantaran maks. 10 pcs/box, PO H-1), `SNACKBOX` (min. 20 box, PO H-3, item kemasan `DUS-BOX` Rp1.000/box atau Paket Standar `SBX-042`–`044`), dan `MIXED`, perhitungan DP 50% (≥ Rp1.000.000), baris tersimpan di `orders` & `order_items`, serta pratinjau tautan `wa.me`.
- **Sesi Owner, Log Chat & Sentimen Ulasan:** Pengujian `POST /api/v1/auth/login` & `GET /api/v1/auth/me` (termasuk penolakan `401` tanpa Bearer token), pencatatan `chat_logs` (normal maupun `is_fallback: true`), serta `GET/POST /api/v1/reviews` dan hasil klasifikasi sentimen pada tabel `store_reviews`.
- **Keselarasan Data dengan Tim DS:** Verifikasi konsistensi nilai `order_type` (`SINGLE` | `SNACKBOX` | `MIXED`), `item_group_id` (`SB-1`, `HB-1`, `null`), `is_snackbox_item`, `box_count`, `subtotal`, item `DUS-BOX`, dan zona waktu `Asia/Jakarta` (`created_at` & `pickup_date`), serta akses _read-only_ PostgreSQL untuk tim DS.

Lihat [Skenario bersama](../docs/PENGUJIAN.md).
