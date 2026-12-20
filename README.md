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
- **Pencatatan checkout.** Tabel pesanan tidak memerlukan kolom nama, nomor HP atau alamat pembeli. Gunakan data simulasi saat menguji. Hindari identitas pribadi pada kolom catatan, percakapan dan ulasan.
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
        DB[("PostgreSQL Supabase\norders, order_items,\nchat_logs, store_reviews")]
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
| **Isi & Kemasan** | Custom memakai harga isian ditambah dus Rp1.000 per box. Paket standar sudah termasuk kemasan. | Box Hantaran berisi maksimal 10 roti manis per box tanpa biaya dus tambahan. |
| **Minimal Order** | **20 box** | **Tanpa minimal order** (mulai 1 item/box) |
| **Batas Waktu PO** | Minimal **H-3** sebelum pengambilan | Minimal **H-1** sebelum pengambilan |
| **Skema Harga & DP** | Paket Standar `Rp10.000/box` (A, B, C) atau Custom sesuai budget; **DP 50%** jika total `>= Rp1.000.000` | Mengikuti harga katalog produk; **DP 50%** jika total `>= Rp1.000.000` |

#### Skema basis data (`backend/prisma/schema.prisma`)

Dua CSV transaksi hanya memuat data simulasi. Di aplikasi, `notes`, `user_message`, `customer_name` dan `review_text` dapat memuat identitas yang diketik pengguna. Periksa isi sebelum membagikan tangkapan layar atau ekspor. Login portal web tidak mengatur akses ke URL Streamlit yang dibuka langsung.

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

> Untuk pengembangan lokal, samakan `INTERNAL_API_KEY` di AI dan `AI_SERVICE_API_KEY` di backend. Simpan nilai lokal di `.env` masing-masing layanan. Jangan menyalin kunci produksi ke contoh konfigurasi, log atau dokumentasi.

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
  - Dua CSV mencakup 362 hari. Setelah tujuh hari awal untuk menghitung fitur historis, 284 hari digunakan untuk melatih model (8 Desember 2025–17 September 2026) dan 71 hari untuk mengevaluasi model (18 September–27 November 2026).
  - **Ridge Regression** menghasilkan MAE `1.2729`, RMSE `1.4396`, MAPE `12.8306%` dan R² `0.3762` pada CSV. RMSE pembanding Naive Lag-7 adalah `1.7361`. Tim memilih dan melaporkan model pada 71 hari yang sama. Hasil ini bersifat eksploratif untuk prediksi satu hari dengan riwayat aktual. Akurasi proyeksi 3, 7 dan 14 hari perlu diuji terpisah.
- **Dasbor Analitik Pemilik (`ds/dashboard/` — Streamlit):**
  - Menyajikan **6 tab analitik** (termasuk tab **`🔮 Prediksi Pesanan (ML)`** untuk horison `3 / 7 / 14 hari`) lengkap dengan 4 kartu KPI, filter rentang tanggal, kategori, dan jenis keranjang (`order_type`), label transparan *"Mode: Data Demo & Uji Coba"*, ekspor CSV, serta pilihan dua sumber data (**Database Live Supabase** melalui akun *read-only* `ds_reader` dan **Unggah File CSV**).
  - Pada 14 Desember 2026, tim mencocokkan jumlah pesanan dan nilai checkout di dasbor dengan SQL Supabase. Hasilnya 3.716 pesanan senilai Rp290.229.500, termasuk 339 pesanan `SNACKBOX` senilai Rp153.150.000. [Catatan per tanggal](docs/PENGUJIAN.md) membedakan data demo ini dari 3.703 transaksi CSV. Pembayaran dikonfirmasi terpisah melalui WhatsApp.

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

Dua notebook di [`ai/scripts/`](ai/scripts/) memuat eksperimen klasifikasi. [Catatan pengujian](docs/PENGUJIAN.md) memisahkan hasil komponen, laporan tim dan pemeriksaan pada situs demo.

### 6.1 Model 1 — Klasifikasi 5 Intent (`Calibrated LinearSVC + FeatureUnion`)

Dibandingkan 6 konfigurasi (`MNB`, `LogReg`, `SVC` masing-masing baseline dan *tuned* `FeatureUnion` TF-IDF Word + Char; tabel lengkap 6 model di [`ai/README.md`](ai/README.md)). Model terpilih **`SVC + FeatureUnion (Tuned)`** mencapai **5-Fold CV F1 `0.8475`**, **Validation Macro-F1 `0.8792`** (`n=25`), **Test Accuracy `0.9200`**, **Test Macro-F1 `0.9192`** (`n=25`), **10/10** benar pada uji chat pendek/slang WA, dan pada **10 pertanyaan Out-of-Scope (OOD)** mencatat **`7` langsung `out_of_scope` (`>= 0.60`) + `3` tertahan `fallback` (`< 0.60`) = `0/10` salah lolos**.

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

- **Validasi silang.** Pada 560 ulasan pengembangan, macro-F1 naik dari `0.7909` menjadi `0.8748` (selisih `0.0839`). Validasi silang terpisah pada 700 ulasan menghasilkan `0.8756`. Pada 140 ulasan uji, model salah mengelompokkan 17 ulasan positif dan 8 ulasan negatif. Tim memakai kembali set uji saat bereksperimen, lalu melatih artefak akhir pada 700 ulasan.
- **Pilihan model.** Tim memakai Logistic Regression karena kebutuhan RAM eksperimen IndoBERT-Lite sekitar 1,8 GB, melebihi alokasi layanan 512 MB. Artefak IndoBERT-Lite berukuran sekitar 45,25 MB. Skor eksperimen (macro-F1 `0.9285`, akurasi `0.9286`) perlu dibandingkan ulang pada pembagian data dan prosedur yang sama.

### 6.3 Ringkasan Pengujian Fungsional & Keterbatasan Sistem

- **Cakupan bukti.** Uji lokal FastAPI pada 10 Desember meluluskan 49 dari 50 skenario. Tim web mencatat empat uji simulator, dua checkout, penanganan gangguan AI, tampilan layar kecil dan besar, serta login dan logout pemilik. [Log pengujian](docs/PENGUJIAN.md) mencantumkan sumber, tanggal dan langkah yang masih perlu diulang pada satu versi gabungan.
- **Keterbatasan Sistem:**
  1. Pelatihan model AI dan analitik dasbor didominasi data sintetis/simulasi sehingga penghematan waktu layanan dan dampak bisnis nyata baru dapat diukur setelah sesi demonstrasi serta pemakaian bersama Ibu Prasti.
  2. [Layanan AI](ai/app/services/rag_service.py) menyaring dokumen produk. Fungsi `enrichSources()` di [backend](backend/src/routes/chat.js) memeriksa produk dan harga positif. Tim melaporkan kartu aturan Rp0 tidak muncul pada uji API. Gunakan simulator web untuk menghitung harga paket. Akurasi seluruh jawaban RAG belum diukur.
  3. Instance *free tier* Render mengalami *cold start* setelah 15 menit tidak aktif (dimitigasi *timeout* Axios 30 detik, *keep-alive ping* `/api/v1/health`, dan *graceful degradation* ke tombol WhatsApp).

---

## 7. Panduan Instalasi & Menjalankan Lokal

### Prasyarat
- **Node.js `>= 20.19.0` atau `>= 22.12.0`** (disarankan **Node.js 22 LTS**; ESLint membutuhkan `>= 20.19.0` atau `>= 22.13.0` agar bebas peringatan *engine*) dan `npm` untuk frontend serta backend. Uji katalog backend (`backend/test/catalog.test.js`) dapat berjalan pada Node.js `>= 20.17.0`.
- **Python 3.11** (khususnya `3.11.8` sesuai `ai/.python-version`) untuk `ai/` dan `ds/`.
- PostgreSQL untuk pengujian backend dan kunci Gemini untuk fitur generatif serta indeks katalog. Dasbor dapat dibuka dengan CSV tanpa koneksi Supabase.

Buka terminal terpisah dari akar repositori untuk setiap bagian A–D. Perintah di bawah memakai Bash. Di PowerShell, gunakan `Copy-Item .env.example .env`, aktifkan lingkungan virtual dengan `.\.venv\Scripts\Activate.ps1`, dan set variabel lingkungan dengan `$env:NAMA_VAR="nilai"`. Salin templat hanya jika `.env` belum ada, lalu isi konfigurasi lokal sebelum melanjutkan.

### Artefak model AI

[Unduh ZIP empat artefak model melalui Google Drive](https://drive.google.com/file/d/1LzUSRybHt4GpS8TKX7jsjrlbwOgMfsR5/view?usp=drivesdk) dengan akun asesor yang diberi akses. Berkas yang sama sudah tersedia di [`ai/app/models/`](ai/app/models/). Jika perlu memulihkannya, periksa SHA-256 ZIP dan ekstrak dari akar repositori agar jalurnya tetap sama. Gunakan hanya artefak tepercaya.

```text
af438c1040ec87a9125edde97a8c00f4f7bae49eb4c618dddd4a3f2066193d73
```

Untuk nama berkas, notebook pelatihan dan pengecekan kesiapan model, lihat [README AI](ai/README.md#artefak-dan-pelatihan).

### A. Microservice AI (`ai/`) — Port `8000`
```bash
cd ai
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env    # Isi GEMINI_API_KEY dan INTERNAL_API_KEY lokal
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
# http://localhost:8000/docs dan http://localhost:8000/api/v1/health
```

### B. Backend Express (`backend/`) — Port `5000`

Gunakan basis data uji kosong. Pastikan `DATABASE_URL` dan `DIRECT_URL` mengarah ke basis data tersebut sebelum menjalankan `prisma db push`. `npm ci` menjalankan `prisma generate` melalui `postinstall`.

```bash
cd backend
cp .env.example .env
# Isi DATABASE_URL, DIRECT_URL, AI_SERVICE_API_KEY, AUTH_SECRET dan OWNER_*
# Gunakan AI_SERVICE_BASE_URL=http://localhost:8000/api/v1
npm ci
npx prisma db push
npm run dev
# Health Check: http://localhost:5000/api/v1/health
```

### C. Frontend React + Vite (`frontend/`) — Port `5173`
```bash
cd frontend
npm ci
cp .env.example .env    # Isi VITE_API_BASE_URL=http://localhost:5000/api/v1, VITE_UMKM_WA_NUMBER dan VITE_STREAMLIT_URL
npm run dev
# Build & lint: npm run lint && npm run build
```

### D. EDA, Forecasting & Dasbor Streamlit (`ds/`) — Port `8501`
```bash
# Menjalankan ulang ringkasan EDA & evaluasi model forecasting lokal
cd ds/data
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python eda_dimodali.py
python forecasting_dimodali.py

# Dasbor dapat dijalankan dengan unggahan CSV dalam terminal yang sama
cd ../dashboard
python -m pip install -r requirements.txt
# Untuk mode baca Supabase, salin .streamlit/secrets.toml.example menjadi .streamlit/secrets.toml
# (Bash: cp .streamlit/secrets.toml.example .streamlit/secrets.toml | PowerShell: Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml)
# Gunakan akun baca khusus pengujian, atau set variabel lingkungan SUPABASE_DB_URL
# (Bash: export SUPABASE_DB_URL="..." | PowerShell: $env:SUPABASE_DB_URL="...")
# Lewati konfigurasi Supabase jika memakai CSV.
# Pilih Unggah File CSV dan gunakan berkas dummy_transactions dari ds/data.
python -m streamlit run app.py
```

### Troubleshooting Lokal Singkat
- **Error `ExecutionPolicy` saat aktivasi `.venv` di PowerShell:** jalankan `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` pada sesi terminal aktif sebelum `.\.venv\Scripts\Activate.ps1`.
- **Error `ValueError: numpy.dtype size changed` di `ds/data/`:** terjadi saat skrip dijalankan memakai Python global yang memiliki versi `numpy`/`pandas` berbeda. Jalankan di dalam `.venv` Python `3.11` yang baru dipasang dari `requirements.txt`.
- **Peringatan `EBADENGINE` atau *missing native binding* (`@rolldown/binding-*`) saat `npm ci` / `vite build` di `frontend/`:** `vite` (`^8.3.6`) mensyaratkan Node.js `>= 20.19.0` atau `>= 22.12.0`; mutakhirkan Node.js terlebih dahulu sebelum `npm ci` agar dependensi opsional *native binding* terpasang otomatis.
- **Layanan AI lambat pada permintaan pertama:** instance *free tier* Render tidur setelah 15 menit tidak aktif (`cold start` 30–50 detik); cek `/api/v1/health` terlebih dahulu atau gunakan tombol fallback WhatsApp.

---

## 8. Repositori Komponen & Status Konsolidasi

Repositori ini menghimpun seluruh komponen proyek Tim `A26-CS039` dalam satu monorepo. Kode sumber masing-masing komponen juga terdokumentasi pada repositori pengembangan berikut:

| Komponen | Folder Monorepo | Repositori Sumber | Status Integrasi |
| :--- | :--- | :--- | :---: |
| **Next-Gen AI Microservice** | [`ai/`](ai/README.md) | [Gahyaka/dimodali-ai-services](https://github.com/Gahyaka/dimodali-ai-services/tree/5539f43) | **Terintegrasi** (`5539f43`) |
| **Full-Stack Web (Frontend & Backend)** | [`frontend/`](frontend/INTEGRASI.md), [`backend/`](backend/INTEGRASI.md) | [Gahyaka/dimodali-web](https://github.com/Gahyaka/dimodali-web/tree/56f0003) | **Terintegrasi** ([PR #1](https://github.com/Gahyaka/dimodali-smart-bakery/pull/1) *Merged*; sumber `56f0003`) |
| **Data Science & EDA** | [`ds/data/`](ds/data/INTEGRASI.md) | [Gahyaka/dimodali-data-analytics](https://github.com/Gahyaka/dimodali-data-analytics/tree/bebf26e) | **Terintegrasi** ([PR #3](https://github.com/Gahyaka/dimodali-smart-bakery/pull/3) *Merged*; sumber `bebf26e`) |
| **Dasbor Analitik Streamlit** | [`ds/dashboard/`](ds/dashboard/INTEGRASI.md) | [elvinaa12/dimodali-sales-dashboard](https://github.com/elvinaa12/dimodali-sales-dashboard/tree/2ba1bd1) | **Terintegrasi** ([PR #2](https://github.com/Gahyaka/dimodali-smart-bakery/pull/2), [PR #4](https://github.com/Gahyaka/dimodali-smart-bakery/pull/4), & `fix/ds-minor-review` `d4ffa81`; sumber `2ba1bd1`) |

Panduan langkah penyalinan berkas dan pemeriksaan PR untuk masing-masing folder tersedia pada berkas `INTEGRASI.md` di tiap subfolder.
