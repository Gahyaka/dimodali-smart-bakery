# 🥐 DimoDali Smart Bakery

**Tim Capstone A26-CS039 · Program Asah 2026 led by Dicoding supported by GoTo**  
**Mitra UMKM:** Toko Roti DimoDali — Ibu Prasti *(Sidomulyo, Sendangrejo, Kec. Minggir, Kab. Sleman, DIY)*  
**Advisor Capstone:** Bapak Kuncahyo Setyo Nugroho

> Pengembangan Web Katalog Interaktif, Simulator *Custom Snack Box*, Asisten Rekomendasi Menu Berbasis AI (RAG & Klasifikasi 5 Intent), Analisis Sentimen Ulasan, dan Dasbor Analitik Penjualan Terintegrasi WhatsApp untuk mengoptimalkan alur pemesanan Toko Roti DimoDali.

| Layanan / Deliverable | Tautan Aktif | Fungsi Utama |
| :--- | :--- | :--- |
| **Aplikasi Web Pelanggan** | [dimodali.vercel.app](https://dimodali.vercel.app/) | Katalog 43 produk, simulator 3 mode *snack box*, chat AI, testimoni sentimen, dan checkout *Order-to-WhatsApp*. |
| **Portal Pemilik (Login Owner)** | [dimodali.vercel.app/dashboardanalitik](https://dimodali.vercel.app/dashboardanalitik) | Gerbang autentikasi khusus pemilik toko yang menyematkan dasbor analitik Streamlit. |
| **Dasbor Analitik (Streamlit)** | [dimodali-sales-dashboard.streamlit.app](https://dimodali-sales-dashboard.streamlit.app/) | Visualisasi KPI checkout, produk terlaris, tren waktu WIB, dan pilihan sumber data (Supabase / unggah CSV). |
| **Backend Web API (Express)** | [dimodali-production.up.railway.app/api/v1/health](https://dimodali-production.up.railway.app/api/v1/health) | REST API pemesanan, katalog, ulasan sentimen, autentikasi owner, dan proxy aman menuju layanan AI. |
| **Dokumentasi OpenAPI AI (FastAPI)** | [dimodali-ai-services.onrender.com/docs](https://dimodali-ai-services.onrender.com/docs) | Swagger UI interaktif untuk endpoint `/health`, `/intent/classify`, `/chat`, dan `/sentiment/classify`. |
| **Catatan Pengujian Lintas Role** | [`docs/PENGUJIAN.md`](docs/PENGUJIAN.md) | Hasil uji komponen dan skenario verifikasi end-to-end tim. |

---

## 1. Latar Belakang, Masalah UMKM & Tujuan Solusi

Toko Roti DimoDali melayani penjualan roti harian (roti manis, bolen pisang, pizza mini, mille crepes, marmer cake, kue basah) di toko fisik dengan kasir **Goe POS** (jam operasional `07.00–19.00 WIB`) serta pesanan Pre-Order (PO) *snack box* acara melalui WhatsApp Business. Dari wawancara dan observasi lapangan bersama Ibu Prasti, ditemukan tiga kendala prioritas:

1. **Katalog WhatsApp kaku untuk peracikan paket:** Pelanggan kesulitan memilih kombinasi *snack box* dari 43 produk sesuai anggaran (*budget*), kuota minimal `20 box`, biaya dus `Rp1.000/box`, serta batas PO (`H-1` / `H-3`) secara mandiri.
2. **Tanya-jawab berulang di chat:** Admin harus membalas pertanyaan serupa mengenai harga satuan, varian rasa, masa simpan produk, dan syarat DP `50%` (transaksi `>= Rp1.000.000`) satu per satu.
3. **Pola pesanan online belum tervisualisasi:** Transaksi kasir fisik sudah tercatat di Goe POS, tetapi pola niat pesanan *online* belum terekap dalam dasbor analitik untuk membantu pemilik membaca produk favorit dan jam ramai checkout.

**Solusi & Batasan Cakupan:**
- **Zero-Friction Order-to-WhatsApp:** Pelanggan menelusuri menu, menyimulasikan paket *snack box*, berkonsultasi dengan asisten AI, lalu mengirim rincian pesanan rapi ke WhatsApp admin tanpa wajib membuat akun.
- **Pencatatan Terstruktur Zero PII:** Transaksi checkout dicatat ke PostgreSQL Supabase tanpa nama, nomor HP, atau alamat pelanggan untuk mendukung dasbor analitik pemilik.
- **Yang Tidak Dikerjakan:** Sistem sengaja tidak menggantikan kasir fisik Goe POS maupun konfirmasi pembayaran akhir via WhatsApp (tanpa *payment gateway*, pelacakan kurir otomatis, integrasi stok bahan baku *real-time*, maupun WhatsApp Cloud API berbayar).

### Anggota Tim Capstone (`A26-CS039`)

| Learning Path | Anggota | Tanggung Jawab Utama |
| :--- | :--- | :--- |
| **Next-Gen AI Engineer (AE)** | Gahyaka Ararya Fairuz Rakha Febrila Putra *(PM / Lead)*, Muhammad Faqih Fiddin | Microservice FastAPI (`ai/`), klasifikasi 5 intent, pipeline RAG `ChromaDB` + Gemini, model sentimen ulasan, kontrak REST API. |
| **AI Full-Stack Developer (FS)** | Giganius Revo, Yezha Amanando Rifky Zafian | Frontend React + Vite (`frontend/`), Backend Express + Prisma (`backend/`), simulator 3 mode *snack box*, checkout `wa.me`, testimoni, portal login owner. |
| **Data Science Specialist (DS)** | Paulus Pebrianto, Elvina | Kamus data 43 produk (`menu_catalog.json`), dataset intent, 3.703 baris transaksi simulasi Zero-PII, analisis EDA (`ds/data/`), dasbor Streamlit (`ds/dashboard/`). |

---

## 2. Arsitektur Sistem & Diagram Alur End-to-End

Aplikasi menerapkan arsitektur *decoupled*: seluruh komunikasi dari browser ke database maupun microservice AI melewati backend Express.js agar kredensial internal terlindungi dan aplikasi tetap berjalan (*graceful degradation*) bila layanan AI mengalami *cold start* atau gangguan.

```mermaid
flowchart TB
    subgraph Users["Pengguna"]
        U["Pelanggan\n(Mobile / Desktop)"]
        O["Pemilik Toko\n(Ibu Prasti)"]
    end

    subgraph WebLayer["Full-Stack Web (frontend/ & backend/)"]
        FE["Frontend React 19 + Vite 8\n+ Tailwind CSS v4 (Vercel)"]
        BE["Backend Express 5 + Zod 4\n+ Prisma ORM 6 (Railway)"]
        DB[("PostgreSQL Supabase\norders, order_items,\nchat_logs, store_reviews\n(Zero PII)")]
        FE -- "Axios REST (/api/v1)" --> BE
        BE <--> DB
    end

    subgraph AILayer["Next-Gen AI Microservice (ai/ — FastAPI on Render)"]
        AUTH["X-Internal-API-Key +\nValidasi Pydantic v2"]
        REG["Pre-filter Regex 0-Token\n(Sapaan, Terima Kasih, Ambigu)"]
        INT["Model 1: Klasifikasi 5 Intent\nTF-IDF Word+Char + Calibrated LinearSVC"]
        RAG["Pipeline RAG\nChromaDB (47 dok) +\nGemini 3.5 Flash-Lite"]
        FAQ["Static FAQ Terverifikasi\n(0 Token LLM)"]
        SEN["Model 2: Analisis Sentimen\nTF-IDF 1–2 gram + 4 Fitur Kamus\n+ LogisticRegression"]

        BE -- "Axios (timeout 30s\n+ Graceful Fallback)" --> AUTH
        AUTH -- "/chat & /intent/classify" --> REG
        REG --> INT
        INT -- "tanya_produk /\nrekomendasi_paket" --> RAG
        INT -- "aturan_pemesanan" --> FAQ
        AUTH -- "/sentiment/classify" --> SEN
    end

    subgraph DSLayer["Data Science & Analitik (ds/)"]
        ST["Dasbor Analitik Streamlit\n6 Tab (EDA + Forecasting Ridge)\n(Supabase ds_reader / CSV)"]
    end

    WA["WhatsApp Admin DimoDali\n(wa.me terformat / Redirect)"]

    U --> FE
    O --> FE
    FE -- "Order-to-WhatsApp" --> WA
    INT -- "keluhan / out_of_scope" --> WA
    DB -- "Read-Only (ds_reader)" --> ST
    FE -- "iframe /dashboardanalitik\n(HMAC Login Owner)" --> ST
```

---

## 3. Struktur Direktori Monorepo

```text
dimodali-smart-bakery/
├── .github/
│   └── pull_request_template.md
├── frontend/                     # FS — React 19 + Vite 8 + Tailwind CSS v4 (Vercel)
│   ├── public/images/            # Logo, foto toko, & aset produk lokal (.webp)
│   ├── src/                      # Pages (Beranda, Menu, SnackBox, Rincian, ChatAI, Owner), Context, Services
│   ├── .env.example
│   ├── package.json
│   └── vercel.json
├── backend/                      # FS — Express 5 + Prisma 6 + Zod 4 (Railway)
│   ├── data/                     # Preset rekomendasi snackbox_recommendations.json
│   ├── prisma/                   # schema.prisma (4 tabel), seedReviews.js, backfillSentiment.js
│   ├── src/                      # Routes (/auth, /chat, /orders, /products, /reviews), Middleware, Services
│   ├── menu_catalog.json         # Katalog 43 produk, info toko, & aturan PO
│   ├── .env.example
│   └── package.json
├── ai/                           # AE — FastAPI, artefak .pkl, RAG ChromaDB, & notebook (Terintegrasi)
│   ├── app/                      # Endpoints v1, config, security, schemas, services, models/*.pkl
│   ├── data/                     # menu_catalog.json, intent_dataset.csv, sentiment_dataset.csv
│   ├── scripts/                  # build_vector_store.py, train_intent_model.ipynb, train_sentiment_model.ipynb
│   ├── .env.example
│   ├── render.yaml
│   ├── requirements.txt
│   └── README.md                 # Dokumentasi teknis mendalam AI Microservice
├── ds/
│   ├── data/                     # DS — menu_catalog.json, intent_dataset.csv, dummy_transactions*.csv, eda_dimodali.ipynb/.py, forecasting_dimodali.ipynb/.py, requirements.txt
│   └── dashboard/                # DS — Dasbor Streamlit 6 Tab (app.py, requirements.txt, logo.jpg, .streamlit/config.toml, README.md)
├── docs/
│   └── PENGUJIAN.md              # Ringkasan pengujian komponen dan skenario lintas role
├── .gitignore
└── README.md
```

---

## 4. Spesifikasi Komponen Lintas Learning Path

### 4.1 Full-Stack Web & REST API (`frontend/` & `backend/`)

- **Stack Teknologi:** React 19, Vite 8, Tailwind CSS v4, React Router v7, Axios, Lucide React (`frontend/`); Node.js, Express 5, Prisma ORM 6, Zod 4, Helmet, CORS, `express-rate-limit` (`backend/`); PostgreSQL Supabase (*Connection Pooler* `?pgbouncer=true` & `DIRECT_URL`).
- **Fitur Utama Aplikasi Web:**
  - **Beranda (`/`) & Testimoni Sentimen (`/#testimoni`):** Produk unggulan, alur pemesanan, jam operasional WIB, serta ringkasan statistik & form ulasan pelanggan yang otomatis diklasifikasikan lewat FastAPI (`POST /sentiment/classify`, *rate limit* 5 request/15 menit/IP, fallback aman `null` jika AI gangguan).
  - **Katalog Produk Interaktif (`/menu`):** 43 produk resmi dari `menu_catalog.json` dengan pencarian, filter kategori & favorit, info daya simpan, batas PO, serta *dual-source image loader* (`.webp` lokal → fallback thumbnail Google Drive → ikon cadangan).
  - **Simulator 3 Mode Snack Box (`/snack-box`):** (1) *Custom Snack Box* (min. 20 box, budget Rp5.000–Rp100.000/box, otomatis + dus `Rp1.000/box`, PO H-3), (2) *Paket Standar Rp10.000* Pilihan A/B/C (`SBX-042` s.d. `SBX-044`, min. 20 box, PO H-3), dan (3) *Box Hantaran Roti Manis* (mulai 1 box, maks. 10 pcs/box, PO H-1).
  - **Rincian Pesanan & Order-to-WhatsApp (`/rincian-pesanan`):** Validasi ulang harga dari katalog di backend (anti-manipulasi), validasi tanggal zona WIB (`Asia/Jakarta`), perhitungan otomatis **DP 50%** jika total `>= Rp1.000.000`, penyimpanan ke Supabase, serta generator pesan dan tautan `wa.me`.
  - **Asisten Virtual AI (`/chat-ai` & Floating Bubble):** Salam awal + 6 contoh pertanyaan cepat, rekomendasi menu, dan mode fallback *"Mode Bantuan Cepat"* + tombol WhatsApp saat AI *timeout*/*down*.
  - **Portal Pemilik (`/dashboardanalitik`):** Rute terpisah tanpa navigasi publik yang dilindungi autentikasi token HMAC (`AUTH_SECRET`), menyematkan dasbor Streamlit melalui `iframe` + tombol *"Buka Streamlit Penuh"*.

#### Aturan Bisnis & Pre-Order (Divalidasi di Frontend & Backend)

| Aspek | Snack Box (Ukuran Kecil) | Roti Besar / Box Hantaran |
| :--- | :--- | :--- |
| **Isi & Kemasan** | Aneka snack ukuran kecil + Dus Kemasan (`Rp1.000/box`) | Roti/kue besar atau box roti manis (**maks. 10 pcs/box**, tanpa biaya dus) |
| **Minimal Order** | **20 box** | **Tanpa minimal order** (mulai 1 item/box) |
| **Batas Waktu PO** | Minimal **H-3** sebelum pengambilan | Minimal **H-1** sebelum pengambilan |
| **Skema Harga & DP** | Paket Standar `Rp10.000/box` (A, B, C) atau Custom sesuai budget; **DP 50%** jika total `>= Rp1.000.000` | Mengikuti harga katalog produk; **DP 50%** jika total `>= Rp1.000.000` |

#### Skema Database (`backend/prisma/schema.prisma` — Zero PII)
1. **`orders`:** Header transaksi checkout (`order_code`, `order_type` [`SINGLE` \| `SNACKBOX` \| `MIXED`], `total_amount`, `dp_amount`, `pickup_date`, `notes`, `created_at`).
2. **`order_items`:** Detail item pesanan (`order_id`, `item_group_id` seperti `SB-1` / `HB-1`, `product_id`, `product_name`, `category`, `is_snackbox_item`, `box_count`, `quantity`, `unit_price`, `subtotal`, termasuk item kemasan `DUS-BOX` Rp1.000/box).
3. **`chat_logs`:** Riwayat percakapan chatbot (`session_id`, `user_message`, `bot_reply`, `detected_intent`, `confidence`, `is_fallback`, `created_at`).
4. **`store_reviews`:** Ulasan testimoni & hasil sentimen AI (`customer_name`, `review_text`, `sentiment_label`, `sentiment_confidence`, `sentiment_probabilities`, `source`, `is_visible`, `created_at`).

#### Ringkasan Endpoint Backend Express (`/api/v1`)

| Endpoint | Method | Fungsi |
| :--- | :---: | :--- |
| `/api/v1/health` | `GET` | Status server Express & koneksi PostgreSQL (`200` / `503`). |
| `/api/v1/products`, `/products/recommendations`, `/products/:id` | `GET` | Katalog 43 produk (filter kategori/pencarian/favorit), preset rekomendasi paket, dan detail produk. |
| `/api/v1/orders` | `POST` | Validasi PO/budget/DP 50%, simpan `orders` + `order_items`, dan buat teks + URL `wa.me`. |
| `/api/v1/reviews` | `GET`, `POST` | Daftar ulasan + ringkasan sentimen; kirim ulasan baru (memanggil FastAPI `/sentiment/classify` dengan fallback aman). |
| `/api/v1/chat/health`, `/api/v1/chat` | `GET`, `POST` | Cek kesiapan AI dan proxy chatbot dengan `X-Internal-API-Key`, pencatatan `chat_logs`, serta fallback WhatsApp. |
| `/api/v1/auth/login`, `/api/v1/auth/me` | `POST`, `GET` | Login owner (token Bearer HMAC 12 jam / 7 hari) dan verifikasi sesi portal pemilik. |

---

### 4.2 Next-Gen AI Microservice (`ai/`)

Dokumentasi teknis lengkap tersedia pada [`ai/README.md`](ai/README.md). Microservice FastAPI + Uvicorn (ter-deploy di Render, region Oregon) menyediakan **dua model klasifikasi teks lokal** dan **satu pipeline RAG**:

1. **Model 1 — Klasifikasi 5 Intent & Pre-filter 0-Token:** Regex menyaring sapaan, terima kasih, pujian murni, dan input ambigu tanpa memanggil LLM; model `FeatureUnion` (TF-IDF Word + Char) + `CalibratedClassifierCV(LinearSVC)` memetakan pesan ke 5 intent (`tanya_produk`, `rekomendasi_paket`, `aturan_pemesanan`, `keluhan`, `out_of_scope`) dengan ambang keyakinan `0.60`.
2. **Pipeline Conversational RAG:** `ChromaDB` (47 dokumen terindeks otomatis dari `menu_catalog.json` v1.2) + Google Gen AI SDK (`gemini-3.5-flash-lite`, fallback `gemini-2.5-flash-lite`, embedding `gemini-embedding-001`), dilengkapi 6 lapis *guardrails* dan objek aksi `wa_redirect`.
3. **Model 2 — Analisis Sentimen Ulasan:** `FeatureUnion` (TF-IDF 1–2 gram + 4 fitur kamus negasi/kontras domain bakery pada `ai/app/services/sentiment_features.py`) + `LogisticRegression` untuk mengelompokkan ulasan pelanggan (`positif` / `negatif`).

| Endpoint FastAPI | Method | Autentikasi | Deskripsi |
| :--- | :---: | :---: | :--- |
| `/api/v1/health` | `GET` | Publik | Diagnostik kesiapan layanan, ChromaDB, model intent, dan model sentimen. |
| `/api/v1/intent/classify` | `POST` | `X-Internal-API-Key` | Prediksi 5 kelas intent beserta skor probabilitas. |
| `/api/v1/chat` | `POST` | `X-Internal-API-Key` | Alur penuh pre-filter, intent routing, RAG ChromaDB + Gemini, FAQ statis, dan `wa_redirect`. |
| `/api/v1/sentiment/classify` | `POST` | `X-Internal-API-Key` | Prediksi sentimen ulasan (`positif` / `negatif`); fallback aman `HTTP 503` jika artefak `.pkl` tidak tersedia. |

> **Catatan Keamanan API Key:** Nilai contoh `dmd_secret_ai_key_2026_xyz123` pada berkas `.env.example` hanya merupakan **token *dummy* untuk pengembangan lokal**, bukan kredensial produksi. Lingkungan produksi Render dan Railway memakai *secret environment variable* terpisah yang dikelola secara privat.

---

### 4.3 Data Science, EDA & Dasbor Analitik (`ds/data/` & `ds/dashboard/`)

- **Aset Data & Kamus Data (`ds/data/`):**
  - `menu_catalog.json` (43 produk terverifikasi UMKM), `intent_dataset.csv` (450 baris seimbang 5 kelas), `eda_dimodali.ipynb` / `eda_dimodali.py`, `forecasting_dimodali.ipynb` / `forecasting_dimodali.py`, serta dua berkas transaksi simulasi Zero-PII (`dummy_transactions.csv` 910 baris Sep–Nov 2026 dan `dummy_transactions_tambahan.csv` 2.793 baris Des 2025–Agu 2026; total **3.703 baris**, `0` duplikat, `0` nilai kosong, `100%` subtotal cocok = `Rp286.395.500`).
  - **9 Kolom `dummy_transactions*.csv`:** `order_id` (kode unik), `created_at` (waktu WIB), `item_name`, `category`, `quantity`, `unit_price`, `total_price`, `payment_method` (`Tunai`/`QRIS`/`Transfer Bank`), dan `channel` (`offline`/`online`).
- **Ringkasan 4 Pertanyaan Bisnis & Temuan EDA (Data Simulasi 3.703 Baris):**
  1. **Produk & Kategori Terlaris:** *Paket Snack Box 10k — Pilihan C* memimpin (`5.585` box / `36,5%`), diikuti *Pilihan A* (`5.105` box / `33,4%`) dan *Pilihan B* (`4.605` box / `30,1%`); kategori *Paket Snack Box* menyumbang `53,41%` dari total nilai checkout simulasi (`Rp286.395.500`).
  2. **Jam Ramai Pemesanan (WIB):** Puncak pagi terjadi pukul **07.00 WIB** (`884` transaksi) dan puncak sore pukul **16.00–18.00 WIB** (`1.452` transaksi).
  3. **AOV & Kewajiban DP 50%:** Pesanan `online` memiliki AOV lebih tinggi (`Rp330.461`) dibanding `offline` (`Rp36.912`) karena dominasi pesanan *Snack Box*, dengan `23` transaksi bernilai `>= Rp1.000.000`.
  4. **Acuan Kombinasi Paket:** Tiga paket standar Rp10.000 (A, B, C) dan sistem *Custom Snack Box* menjadi acuan panduan paket pada dasbor Streamlit.
- **Model Forecasting Pesanan Harian (`forecasting_dimodali.ipynb`):**
  - Menggunakan *temporal split* `80:20` tanpa kebocoran data pada seri kontinyu `362` hari (`284` hari latih `2025-12-08`–`2026-09-17`, `71` hari uji `2026-09-18`–`2026-11-27` setelah 7 hari awal `lag_7`).
  - Membandingkan `Naive Lag-7` dan 3 model regresi sebelum vs sesudah *Feature Engineering* (`day_of_week`, `is_weekend`, `sin/cos_dow`, `is_payday`, `lag_1`, `lag_7`, `rolling_mean_7`, `rolling_std_7`), dengan penurunan RMSE test **Ridge `-21,0%`**, **Random Forest `-28,6%`**, dan **Gradient Boosting `-34,8%`**. Model terpilih **Ridge Regression** mencatat `MAE = 1,2729`, `RMSE = 1,4396`, `MAPE = 12,83%`, `R² = 0,3762` pada CSV uji (`MAE = 1,29`, `RMSE = 1,45`, `R² = 0,375` pada data Supabase).
- **Dasbor Analitik Pemilik (`ds/dashboard/` — Streamlit):**
  - Menyajikan **6 tab analitik** (termasuk tab **`🔮 Prediksi Pesanan (ML)`** untuk horison `3 / 7 / 14 hari`) lengkap dengan 4 kartu KPI, filter rentang tanggal, kategori, dan jenis keranjang (`order_type`), label transparan *"Mode: Data Demo & Uji Coba"*, ekspor CSV, serta pilihan dua sumber data (**Database Live Supabase** melalui akun *read-only* `ds_reader` dan **Unggah File CSV**).
  - Verifikasi langsung pada 14–15 Desember menunjukkan KPI dasbor cocok **100%** dengan query SQL Supabase (`3.716` pesanan, nilai checkout `Rp290.229.500`; filter `SNACKBOX`: `339` pesanan, `Rp153.150.000`).

---

## 5. Sumber Data, Dataset & Lisensi

| Dataset / Sumber | Jenis Data | Asal & Lisensi | Batasan Penggunaan |
| :--- | :--- | :--- | :--- |
| `menu_catalog.json` (`43` produk) | Primer UMKM + Pengayaan Atribut | Daftar menu resmi, aturan PO, dan wawancara pemilik **Toko Roti DimoDali (Ibu Prasti)**. | Bersifat statis; perlu diperbarui bila harga/menu toko berubah. Tidak memuat data omzet riil. |
| `intent_dataset.csv` (`450` baris) | Sintetis (Tim DS & AE) | Disusun mandiri oleh Tim A26-CS039 (`90` pesan/kelas: `400` train, `25` val, `25` test; `0` duplikat). | Belum sepenuhnya mewakili seluruh ragam bahasa pelanggan nyata di lapangan. |
| `sentiment_dataset.csv` (`700` baris) | Publik Teradaptasi + Sintetis | Adaptasi ulasan makanan/minuman dari **[PRDECT-ID: Indonesian Product Reviews Dataset](https://data.mendeley.com/datasets/574v66hf2v/1)** (Sutoyo et al., Mendeley Data, lisensi **CC BY 4.0**) + data sintetis merujuk pola ulasan Google Maps (`350` positif / `350` negatif). | Tidak menyalin identitas pengulas; belum mewakili distribusi sentimen nyata Toko Roti DimoDali. |
| `dummy_transactions*.csv` (`3.703` baris) | Dummy / Simulasi Terkalibrasi | Disusun mandiri oleh Tim DS (*Zero PII*, tanpa nama/HP/alamat pelanggan). | **Bukan data penjualan asli UMKM**; khusus untuk uji analitik dan demonstrasi dasbor. |
| API & Pustaka Utama | Open-Source & Proprietary API | Google Gemini API (`google-genai==1.5.0`), React 19 (MIT), Express 5 (MIT), Prisma 6 (Apache-2.0), FastAPI (MIT), Scikit-Learn (BSD-3-Clause), ChromaDB (Apache-2.0), Streamlit (Apache-2.0). | Layanan cloud berjalan pada paket *free tier* (Vercel, Railway, Render, Supabase, Streamlit Cloud). |

---

## 6. Evaluasi Model, Pengujian Sistem & Keterbatasan

Bagian ini merangkum kinerja **dua model klasifikasi teks** (`ai/scripts/`) serta hasil pengujian fungsional lintas komponen. Seluruh skor metrik model dilaporkan secara seragam dalam **format desimal 4 angka**.

### 6.1 Model 1 — Klasifikasi 5 Intent (`Calibrated LinearSVC + FeatureUnion`)

Dibandingkan 6 konfigurasi (`MNB`, `LogReg`, `SVC` masing-masing baseline dan *tuned* `FeatureUnion` TF-IDF Word + Char; tabel lengkap 6 model di [`ai/README.md`](ai/README.md)). Model terpilih **`SVC + FeatureUnion (Tuned)`** mencapai **5-Fold CV F1 `0.8475`**, **Test Accuracy `0.9200`**, **Test Macro-F1 `0.9192`** (`n=25`), **10/10** benar pada uji chat pendek/slang WA, dan pada **10 pertanyaan Out-of-Scope (OOD)** mencatat **`7` langsung `out_of_scope` (`>= 0.60`) + `3` tertahan `fallback` (`< 0.60`) = `0/10` salah lolos**.

| Confusion Matrix Data Uji Intent (`n=25`) | `aturan_pemesanan` | `keluhan` | `out_of_scope` | `rekomendasi_paket` | `tanya_produk` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`aturan_pemesanan`** | **5** | 0 | 0 | 0 | 0 |
| **`keluhan`** | 0 | **5** | 0 | 0 | 0 |
| **`out_of_scope`** | 1 | 0 | **4** | 0 | 0 |
| **`rekomendasi_paket`** | 0 | 0 | 0 | **5** | 0 |
| **`tanya_produk`** | 0 | 0 | 0 | 1 | **4** |

*Kedua prediksi yang meleset berada di bawah ambang `0.60` sehingga aman tertahan mekanisme fallback klarifikasi (`0` kesalahan lolos ambang).*

### 6.2 Model 2 — Analisis Sentimen Ulasan (`LogisticRegression + 4 Fitur Kamus`)

Dievaluasi pada 700 ulasan seimbang (`560` dev / `140` hold-out test):

| Konfigurasi Model Sentimen | 5-Fold CV Macro-F1 (`X_dev`, 560) | 5-Fold CV Akurasi (`X_dev`, 560) | Hold-out Test (`140`) |
| :--- | :---: | :---: | :---: |
| Baseline (`TF-IDF 1–2 gram + LogisticRegression`) | 0.7909 | 0.7911 | — |
| **`FeatureUnion` (`TF-IDF` + 4 Fitur Kamus) + `LogReg (C=10, w_kamus=0.2)` *(Terpilih)*** | **0.8748** | **0.8750** | **Macro-F1 0.8207 / Acc 0.8214** |
| Eksperimen Pembanding: Fine-tuned `IndoBERT-Lite` *(Tidak di-deploy)* | — | — | Macro-F1 0.9285 / Acc 0.9286 |

| Confusion Matrix Hold-out Sentimen (`n=140`) | Prediksi `negatif` | Prediksi `positif` | Recall Kelas |
| :--- | :---: | :---: | :---: |
| **Asli `negatif` (`70`)** | **62** | 8 | `0.8857` |
| **Asli `positif` (`70`)** | 17 | **53** | `0.7571` |

- **Validasi Silang Penuh (`5-Fold CV` 700 data):** Rata-rata Macro-F1 **`0.8756`** (`+0.0839` naik dibanding baseline pada `X_dev`). Pola kesalahan menunjukkan model lebih konservatif pada pujian implisit tanpa kata sifat eksplisit (`17` positif terprediksi negatif vs `8` negatif terprediksi positif).
- **Alasan Pemilihan vs `IndoBERT-Lite`:** Meskipun *fine-tuning* `IndoBERT-Lite` mencapai Macro-F1 `0.9285` (Acc `0.9286`), ukuran artefak (`~45.25 MB`) dan kebutuhan RAM proses (`~1.8 GB`) melampaui batas **Render Free Tier (`512 MB` RAM)**. Produksi memakai `LogisticRegression + FeatureUnion` yang ringan dan stabil, sementara `IndoBERT-Lite` (termasuk opsi **kuantisasi/kompresi model**) dicatat sebagai arah pengembangan lanjutan.

### 6.3 Ringkasan Pengujian Fungsional & Keterbatasan Sistem

- **Hasil Pengujian Terverifikasi ([`docs/PENGUJIAN.md`](docs/PENGUJIAN.md)):** `49/50` skenario komponen FastAPI lulus (termasuk `18/18` validasi input HTTP 422/401/200), `4/4` skenario Simulator 3 Mode Snack Box & validasi PO/budget lulus, `2/2` skenario Checkout Order-to-WhatsApp (`MIXED` DP 50% & `SINGLE` H+1) lulus, *graceful degradation* saat layanan AI mati lulus di `/chat-ai` & `/#testimoni`, responsivitas `390×844` & `1280×800` pada 5 halaman lulus (`0` overflow), login-logout portal pemilik `/dashboardanalitik` lulus, dan KPI dasbor Streamlit cocok **100%** dengan query SQL Supabase (`3.716` pesanan).
- **Keterbatasan Sistem:**
  1. Pelatihan model AI dan analitik dasbor didominasi data sintetis/simulasi sehingga penghematan waktu layanan dan dampak bisnis nyata baru dapat diukur setelah sesi demonstrasi serta pemakaian bersama Ibu Prasti.
  2. Filter `doc_type == "product"` sudah diterapkan pada `ai/app/services/rag_service.py` sehingga dokumen `INFO-STORE` dan `RULE-*` tidak lagi memancarkan kartu sumber `Rp0` dari microservice AI (efek pada layanan produksi berlaku penuh setelah redeploy Render dan sinkronisasi fungsi `enrichSources()` di backend web).
  3. Instance *free tier* Render mengalami *cold start* setelah 15 menit tidak aktif (dimitigasi *timeout* Axios 30 detik, *keep-alive ping* `/api/v1/health`, dan *graceful degradation* ke tombol WhatsApp).

---

## 7. Panduan Instalasi & Menjalankan Lokal

### Prasyarat
- **Node.js v18+ / LTS** dan `npm` (untuk `frontend/` & `backend/`)
- **Python 3.11** (untuk `ai/` & `ds/`)
- Akun **Supabase PostgreSQL** dan **Google Gemini API Key**

### A. Microservice AI (`ai/`) — Port `8000`
```bash
cd ai
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1  |  macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
copy .env.example .env    # Isi GEMINI_API_KEY dan sinkronkan INTERNAL_API_KEY
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
# Swagger UI: http://localhost:8000/docs
```

### B. Backend Express (`backend/`) — Port `5000`
```bash
cd backend
npm ci
copy .env.example .env    # Isi DATABASE_URL (?pgbouncer=true), DIRECT_URL, AI_SERVICE_BASE_URL, AI_SERVICE_API_KEY, AUTH_SECRET, OWNER_*
npx prisma generate
npx prisma db push
npm run dev
# Health Check: http://localhost:5000/api/v1/health
```

### C. Frontend React + Vite (`frontend/`) — Port `5173`
```bash
cd frontend
npm ci
copy .env.example .env    # Isi VITE_API_BASE_URL, VITE_UMKM_WA_NUMBER, VITE_STREAMLIT_URL
npm run dev
# Build & lint: npm run lint && npm run build
```

### D. EDA, Forecasting & Dasbor Streamlit (`ds/`) — Port `8501`
```bash
# Menjalankan ulang ringkasan EDA & evaluasi model forecasting lokal
cd ds/data
python -m pip install -r requirements.txt
python eda_dimodali.py
python forecasting_dimodali.py

# Menjalankan dasbor analitik Streamlit (pilih Unggah File CSV atau salin secrets.toml.example)
cd ../dashboard
python -m pip install -r requirements.txt
# Untuk mode Database Live Supabase (read-only), siapkan .streamlit/secrets.toml:
#   [connections.supabase]
#   url = "postgresql://..."
# atau set environment variable SUPABASE_DB_URL sebelum menjalankan Streamlit.
# (Mode "Unggah File CSV" tetap dapat dijalankan secara lokal tanpa kredensial Supabase.)
python -m streamlit run app.py
```

---

## 8. Repositori Komponen & Status Konsolidasi

Repositori ini menghimpun seluruh komponen proyek Tim `A26-CS039` dalam satu monorepo. Kode sumber masing-masing komponen juga terdokumentasi pada repositori pengembangan berikut:

| Komponen | Folder Monorepo | Repositori Sumber | Status Integrasi |
| :--- | :--- | :--- | :---: |
| **Next-Gen AI Microservice** | [`ai/`](ai/README.md) | [Gahyaka/dimodali-ai-services](https://github.com/Gahyaka/dimodali-ai-services/tree/ba5feb9) | **Terintegrasi** (`ba5feb9`) |
| **Full-Stack Web (Frontend & Backend)** | [`frontend/`](frontend/INTEGRASI.md), [`backend/`](backend/INTEGRASI.md) | [Gahyaka/dimodali-web (`b0bdb6c`)](https://github.com/Gahyaka/dimodali-web/tree/b0bdb6c) | **Terintegrasi** ([PR #1](https://github.com/Gahyaka/dimodali-smart-bakery/pull/1); sumber `b0bdb6c`) |
| **Data Science & EDA** | [`ds/data/`](ds/data/INTEGRASI.md) | [Gahyaka/dimodali-data-analytics](https://github.com/Gahyaka/dimodali-data-analytics/tree/bebf26e) | **Terintegrasi** (`bebf26e`) |
| **Dasbor Analitik Streamlit** | [`ds/dashboard/`](ds/dashboard/INTEGRASI.md) | [elvinaa12/dimodali-sales-dashboard](https://github.com/elvinaa12/dimodali-sales-dashboard/tree/e7184df) | **Terintegrasi** (`e7184df`) |

Panduan langkah penyalinan berkas dan pemeriksaan PR untuk masing-masing folder tersedia pada berkas `INTEGRASI.md` di tiap subfolder.
