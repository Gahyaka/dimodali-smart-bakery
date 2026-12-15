# DimoDali Smart Bakery

**Tim Capstone A26-CS039 · Program Asah 2026 led by Dicoding supported by GoTo**

Aplikasi web katalog interaktif, simulator *Custom Snack Box*, asisten rekomendasi menu berbasis AI (RAG & klasifikasi 5 intent), analisis sentimen ulasan, serta dasbor analitik pemilik toko untuk mitra UMKM **Toko Roti DimoDali** (Sidomulyo, Sendangrejo, Kec. Minggir, Kab. Sleman, DIY).

| Layanan / Deliverable | Tautan | Fungsi |
| :--- | :--- | :--- |
| **Aplikasi Web Pelanggan** | [dimodali.vercel.app](https://dimodali.vercel.app/) | Katalog 43 produk, simulator 3 mode *snack box*, chat AI, testimoni sentimen, dan checkout *Order-to-WhatsApp*. |
| **Portal Pemilik (Login Owner)** | [dimodali.vercel.app/dashboardanalitik](https://dimodali.vercel.app/dashboardanalitik) | Gerbang autentikasi khusus pemilik toko yang menyematkan dasbor Streamlit. |
| **Dasbor Analitik (Streamlit)** | [dimodali-sales-dashboard.streamlit.app](https://dimodali-sales-dashboard.streamlit.app/) | Visualisasi KPI checkout, produk terlaris, tren waktu, dan pilihan sumber data (Supabase / unggah CSV). |
| **Backend Web API (Express)** | [dimodali-production.up.railway.app/api/v1/health](https://dimodali-production.up.railway.app/api/v1/health) | REST API pemesanan, katalog, autentikasi owner, dan proxy aman menuju layanan AI. |
| **Dokumentasi OpenAPI AI (FastAPI)** | [dimodali-ai-services.onrender.com/docs](https://dimodali-ai-services.onrender.com/docs) | Swagger UI untuk endpoint `/health`, `/intent/classify`, `/chat`, dan `/sentiment/classify`. |
| **Catatan Pengujian Tim** | [`docs/PENGUJIAN.md`](docs/PENGUJIAN.md) | Ringkasan skenario pengujian komponen dan rencana uji lintas komponen. |

---

## 1. Masalah UMKM & Tujuan Solusi

Toko Roti DimoDali (Ibu Prasti) melayani pembelian roti harian melalui toko fisik dengan kasir **Goe POS** (jam operasional `07.00–19.00 WIB`) serta pesanan Pre-Order (PO) paket *snack box* acara melalui WhatsApp Business. Tiga kendala utama yang ditemukan saat observasi dan wawancara UMKM:
1. **Katalog WhatsApp kaku untuk peracikan paket:** Pelanggan kesulitan memilih kombinasi *snack box* dari 43 produk sesuai anggaran, kuota minimal `20 box`, tambahan dus `Rp1.000/box`, dan batas PO (`H-1` / `H-3`) secara mandiri.
2. **Chat tanya-jawab berulang:** Admin harus menjawab pertanyaan manual yang sama soal harga, varian rasa, daya simpan produk, dan syarat DP `50%` (pesanan `>= Rp1.000.000`).
3. **Pola pesanan online belum terekap visual:** Transaksi fisik sudah tercatat di Goe POS, tetapi pola niat pesanan dari kanal *online* belum tervisualisasi untuk membantu pemilik membaca tren produk dan jam ramai checkout.

**DimoDali Smart Bakery** mengoptimalkan proses pra-pemesanan dengan pendekatan **Zero-Friction Order-to-WhatsApp** tanpa mengganti kasir fisik Goe POS maupun kebiasaan konfirmasi pembayaran lewat WhatsApp.

### Anggota Tim Capstone (`A26-CS039`)

| Learning Path | Anggota | Tanggung Jawab Utama |
| :--- | :--- | :--- |
| **Next-Gen AI Engineer (AE)** | Gahyaka Ararya Fairuz Rakha Febrila Putra *(PM / Lead)*, Muhammad Faqih Fiddin | Microservice FastAPI (`ai/`), klasifikasi 5 intent, pipeline RAG `ChromaDB` + Gemini, model sentimen ulasan, kontrak API. |
| **AI Full-Stack Developer (FS)** | Giganius Revo, Yezha Amanando Rifky Zafian | Frontend React + Vite (`frontend/`), Backend Express + Prisma (`backend/`), simulator 3 mode *snack box*, checkout `wa.me`, testimoni, portal login owner. |
| **Data Science Specialist (DS)** | Paulus Pebrianto, Elvina | Kamus data 43 produk (`menu_catalog.json`), dataset intent, 3.703 baris data simulasi Zero-PII, analisis EDA (`ds/data/`), dasbor Streamlit (`ds/dashboard/`). |

---

## 2. Arsitektur & Diagram Alur Sistem

```mermaid
flowchart LR
    U["Pelanggan (Mobile / Desktop)"] --> FE["Frontend Web\nReact + Vite + Tailwind\n(Vercel)"]
    O["Pemilik Toko (Ibu Prasti)"] --> FE
    FE -- "REST API (/api/v1)" --> BE["Backend Web API\nExpress 5 + Zod + Prisma\n(Railway)"]
    BE <--> DB[("Supabase PostgreSQL\norders, order_items,\nchat_logs, store_reviews\n(Zero PII)")]
    BE -- "X-Internal-API-Key\n(Axios 30s + Fallback)" --> AI["AI Microservice\nFastAPI + Uvicorn\n(Render)"]
    AI --> REG["Pre-filter Regex\n(0-Token Sapaan/Ambigu)"]
    REG --> INT["Klasifikasi 5 Intent\nCalibrated LinearSVC"]
    INT -- "tanya_produk /\nrekomendasi_paket" --> RAG["RAG Pipeline\nChromaDB (47 dok) +\nGemini 3.5 Flash-Lite"]
    INT -- "aturan_pemesanan" --> FAQ["Static FAQ Terverifikasi"]
    INT -- "keluhan / out_of_scope" --> WA["Pengalihan wa.me\nAdmin DimoDali"]
    AI --> SEN["Sentimen Ulasan\nLogReg + 4 Fitur Kamus"]
    FE -- "Order-to-WhatsApp\n(wa.me terformat)" --> WA
    DB -- "Read-only (ds_reader)" --> ST["Dasbor Analitik Owner\nStreamlit (5 Tab)\n(Embed di /dashboardanalitik)"]
```

---

## 3. Struktur Folder & Pola Dokumentasi

Repositori ini menggunakan pola **dokumentasi 2-tingkat**:
- **`README.md` (file ini):** Gambaran menyeluruh lintas sistem (masalah, arsitektur, tautan layanan, sumber dataset, ringkasan metrik desimal seragam, dan ringkasan cara menjalankan tiap komponen).
- **`README.md` di tiap subfolder komponen:** Dokumentasi teknis mendalam milik masing-masing *learning path* (`ai/README.md`, `backend/README.md`, `frontend/README.md`, `ds/data/README.md`, dan `ds/dashboard/README.md`).

```text
dimodali-smart-bakery/
├── .github/
│   └── pull_request_template.md
├── frontend/                     # FS — React 19 + Vite 8 + Tailwind CSS v4 (Vercel)
│   └── INTEGRASI.md              # (akan memuat src/, public/, package.json, README.md)
├── backend/                      # FS — Express 5 + Prisma + Supabase PostgreSQL (Railway)
│   └── INTEGRASI.md              # (akan memuat src/, prisma/, menu_catalog.json, README.md)
├── ai/                           # AE — FastAPI, model .pkl, ChromaDB RAG, notebook (Terintegrasi)
│   ├── app/                      # Endpoint v1, config, security, schemas, services, models/*.pkl
│   ├── data/                     # menu_catalog.json, intent_dataset.csv, sentiment_dataset.csv
│   ├── scripts/                  # build_vector_store.py, train_intent_model.ipynb, train_sentiment_model.ipynb
│   ├── .env.example
│   ├── render.yaml
│   ├── requirements.txt
│   ├── README.md                 # Dokumentasi teknis lengkap AE
│   └── INTEGRASI.md
├── ds/
│   ├── data/                     # DS — katalog, intent CSV, transaksi simulasi, notebook EDA
│   │   └── INTEGRASI.md          # (akan memuat menu_catalog.json, dummy_transactions*.csv, eda_dimodali.ipynb, README.md)
│   └── dashboard/                # DS — Dasbor analitik Streamlit 5 tab
│       └── INTEGRASI.md          # (akan memuat app.py, requirements.txt, logo.jpg, .streamlit/config.toml, README.md)
├── docs/
│   └── PENGUJIAN.md              # Catatan hasil uji komponen dan skenario lintas role
├── .gitignore
└── README.md
```

---

## 4. Dokumentasi Komponen per Role

### 4.1 Full-Stack Web & REST API (`frontend/` & `backend/` — Tim FS: Revo & Yezha)

> **Catatan untuk Tim FS:** Bagian ini merangkum fitur dan cara menjalankan komponen web. Saat membuka PR `integrasi/fs`, silakan sesuaikan ringkasan di bawah bila ada pembaruan dan sertakan dokumentasi detail endpoint dari `dimodali-web/README.md` sebagai `backend/README.md` (serta `frontend/README.md`).

- **Fitur Utama:**
  - **Katalog Produk (`/menu`):** Menampilkan 43 produk dari `menu_catalog.json` dengan pencarian, filter kategori, informasi daya simpan, dan mekanisme gambar *dual-source fallback* (aset lokal `.webp` + cadangan Google Drive).
  - **Simulator 3 Mode Snack Box (`/snack-box`):** (1) *Custom Snack Box* (min. 20 box, PO H-3, otomatis + dus `Rp1.000/box`), (2) *Paket Standar Rp10.000* Pilihan A/B/C (min. 20 box, PO H-3), dan (3) *Box Hantaran Roti Manis* (mulai 1 box, maks. 10 pcs/box, PO H-1), lengkap dengan validasi budget, tanggal WIB, dan kalkulasi DP 50% (`>= Rp1.000.000`).
  - **Checkout Order-to-WhatsApp (`/rincian-pesanan`):** Menyimpan catatan item secara *Zero PII* ke PostgreSQL Supabase (`orders` & `order_items`) lalu menghasilkan tautan `wa.me` terformat.
  - **Widget Chat AI (`/chat-ai`), Testimoni Sentimen (`/#testimoni`), & Portal Pemilik (`/dashboardanalitik`):** Proxy aman Express → FastAPI dengan *graceful degradation* saat layanan AI gangguan serta login HMAC khusus pemilik toko.
- **Menjalankan Lokal (setelah kode FS masuk):**
  ```bash
  # Backend Express (http://localhost:5000)
  cd backend && copy .env.example .env && npm ci && npm run dev

  # Frontend React + Vite (http://localhost:5173)
  cd frontend && copy .env.example .env && npm ci && npm run dev
  ```
- **Dokumentasi Detail:** Lihat [`frontend/INTEGRASI.md`](frontend/INTEGRASI.md), [`backend/INTEGRASI.md`](backend/INTEGRASI.md), dan (setelah PR FS) `backend/README.md`.

### 4.2 Next-Gen AI Microservice (`ai/` — Tim AE: Fairuz & Faqih)

Komponen AI sudah terintegrasi penuh di folder [`ai/`](ai/) (sinkron dari `Gahyaka/dimodali-ai-services` commit `a2b9ca1`).

- **Fungsi Utama:**
  1. **Pre-filter Regex 0-Token & Klasifikasi 5 Intent:** `FeatureUnion` TF-IDF Word + Char + `CalibratedClassifierCV(LinearSVC)` memetakan pesan ke `tanya_produk`, `rekomendasi_paket`, `aturan_pemesanan`, `keluhan`, atau `out_of_scope` dengan ambang keyakinan `0.60`.
  2. **Pipeline Conversational RAG:** `ChromaDB` (47 dokumen dari `menu_catalog.json` v1.2) + Google Gen AI SDK (`gemini-3.5-flash-lite`, fallback `gemini-2.5-flash-lite`, embedding `gemini-embedding-001`) dengan 6 lapis *guardrails* dan aksi `wa_redirect`.
  3. **Analisis Sentimen Ulasan:** `FeatureUnion` TF-IDF 1–2 gram + 4 fitur kamus negasi/kontras domain bakery + `LogisticRegression` untuk mengelompokkan ulasan pelanggan (`positif` / `negatif`).
- **Endpoint FastAPI (`/api/v1`):** `GET /health`, `POST /intent/classify`, `POST /chat`, dan `POST /sentiment/classify` (dilindungi header `X-Internal-API-Key`; nilai pada `ai/.env.example` hanya token *dummy* lokal, bukan key produksi).
- **Menjalankan Lokal:**
  ```bash
  cd ai
  python -m venv .venv
  # Aktifkan .venv lalu install dependensi
  python -m pip install -r requirements.txt
  copy .env.example .env
  python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
  ```
- **Dokumentasi Lengkap:** Lihat [`ai/README.md`](ai/README.md) (mencakup tabel perbandingan 6 model intent, 10 uji OOD, evaluasi sentimen + eksperimen `IndoBERT-Lite`, serta daftar sumber data & lisensi).

### 4.3 Data Science & Dasbor Analitik (`ds/data/` & `ds/dashboard/` — Tim DS: Pebri & Elvina)

> **Catatan untuk Tim DS:** Bagian ini merangkum aset data, temuan EDA, dan dasbor Streamlit. Saat membuka PR `integrasi/ds-data` dan `integrasi/ds-dashboard`, silakan sesuaikan ringkasan di bawah bila ada pembaruan dan sertakan `ds/data/README.md` (dari `dimodali-data-analytics/README.md`) serta `ds/dashboard/README.md`.

- **Aset Data & Analisis EDA (`ds/data/`):**
  - Kurasi `menu_catalog.json` (43 produk terverifikasi UMKM) dan `intent_dataset.csv` (450 pesan seimbang 5 kelas bersama AE).
  - Penyusunan dan validasi **3.703 baris transaksi simulasi Zero-PII** (`dummy_transactions.csv` 910 baris + `dummy_transactions_tambahan.csv` 2.793 baris, periode 1 Des 2025–27 Nov 2026; 0 duplikat, 0 nilai kosong, 100% subtotal cocok = `Rp286.395.500`).
  - Jawaban pertanyaan bisnis pada data simulasi: urutan Paket Standar terbanyak dipesan adalah **Pilihan C (`5.585` box)**, **Pilihan A (`5.105` box)**, dan **Pilihan B (`4.605` box)**.
- **Dasbor Analitik Pemilik (`ds/dashboard/`):**
  - Aplikasi Streamlit 5 tab dengan filter periode, kategori, dan jenis keranjang (`order_type`), mendukung dua mode sumber data: koneksi *read-only* Supabase (`ds_reader`) dan unggah file CSV lokal.
  - Pencocokan langsung 14 Desember menunjukkan KPI dasbor cocok **100%** dengan query SQL Supabase (`3.716` pesanan, nilai checkout `Rp290.229.500`; filter `SNACKBOX`: `339` pesanan, `Rp153.150.000`).
- **Menjalankan Lokal (setelah kode DS masuk):**
  ```bash
  cd ds/dashboard
  python -m pip install -r requirements.txt
  python -m streamlit run app.py
  ```
- **Dokumentasi Detail:** Lihat [`ds/data/INTEGRASI.md`](ds/data/INTEGRASI.md), [`ds/dashboard/INTEGRASI.md`](ds/dashboard/INTEGRASI.md), dan (setelah PR DS) `ds/data/README.md` serta `ds/dashboard/README.md`.

---

## 5. Sumber Data, Dataset & Lisensi

| Dataset | Jenis Data | Sumber & Lisensi | Batasan Penggunaan |
| :--- | :--- | :--- | :--- |
| `menu_catalog.json` (43 produk) | Primer UMKM + Pengayaan Atribut | Daftar menu, aturan PO resmi, dan wawancara pemilik **Toko Roti DimoDali (Ibu Prasti)**. | Statis; perlu pembaruan manual bila harga/menu toko berubah. Tidak memuat omzet asli. |
| `intent_dataset.csv` (450 baris) | Sintetis (Tim DS & AE) | Disusun mandiri oleh Tim A26-CS039 (`90` pesan/kelas; `400` train, `25` val, `25` test). | Belum mewakili seluruh variasi bahasa alami pelanggan di lapangan. |
| `sentiment_dataset.csv` (700 baris) | Publik Teradaptasi + Sintetis | Adaptasi sebagian ulasan makanan/minuman dari **[PRDECT-ID](https://data.mendeley.com/datasets/574v66hf2v/1)** (Mendeley Data, lisensi **CC BY 4.0**) + data sintetis merujuk pola ulasan Google Maps (`350` positif / `350` negatif). | Tidak menyalin identitas pengulas; belum mewakili distribusi ulasan nyata Toko Roti DimoDali. |
| `dummy_transactions*.csv` (3.703 baris) | Dummy / Simulasi Terkalibrasi | Disusun mandiri oleh Tim DS (`Zero PII`, tanpa nama/HP/alamat pelanggan). | **Bukan data penjualan asli UMKM**; hanya untuk validasi perhitungan dan demo dasbor. |

---

## 6. Ringkasan Evaluasi & Keterbatasan Sistem

Seluruh metrik model menggunakan format **desimal 4 angka** secara seragam (detail tabel perbandingan lengkap tersedia di [`ai/README.md`](ai/README.md) dan [`docs/PENGUJIAN.md`](docs/PENGUJIAN.md)):

| Komponen / Model | Konfigurasi Terpilih | Hasil Evaluasi Utama | Catatan & Pembanding |
| :--- | :--- | :--- | :--- |
| **Klasifikasi 5 Intent** | `FeatureUnion` (TF-IDF Word + Char) + `Calibrated LinearSVC` | Test Acc **`0.9200`**, Test Macro-F1 **`0.9192`**, 5-Fold CV **`0.8475`** | Uji 10 pertanyaan OOD: **`7` `out_of_scope` + `3` `fallback` (`< 0.60`) = `0/10` salah lolos** (unggul dibanding MNB yang meloloskan 1 salah). |
| **Analisis Sentimen** | `FeatureUnion` (TF-IDF 1–2 gram + 4 Fitur Kamus) + `LogisticRegression` | 5-Fold CV `X_dev` **`0.8748`**, CV 700 data **`0.8756`**, Hold-out **`0.8207`** (Acc `0.8214`) | Naik `+0.0839` dari baseline (`0.7909`). Eksperimen `IndoBERT-Lite` mencapai Macro-F1 `0.9285` (Acc `0.9286`), namun artefak `~45.25 MB` & RAM `~1.8 GB` melebihi batas Render `512 MB`. |
| **Layanan FastAPI & Web E2E** | Express 5 + FastAPI + Supabase + Streamlit | **`49/50`** uji komponen FastAPI lulus; simulator 3 mode, checkout `wa.me`, *graceful degradation*, & login owner lulus; KPI dasbor cocok **100%** (`3.716` pesanan). | Detail skenario dan commit uji tercatat di [`docs/PENGUJIAN.md`](docs/PENGUJIAN.md). |

**Keterbatasan yang Perlu Diketahui:**
1. Dataset intent, sentimen, dan transaksi dasbor didominasi data sintetis/simulasi sehingga penghematan waktu layanan dan dampak bisnis nyata baru dapat diukur setelah demonstrasi serta pemakaian bersama Ibu Prasti.
2. Pada chat web, dokumen sumber aturan toko masih perlu disaring agar tidak ikut tampil sebagai kartu produk `Rp0`.
3. Performa *free-tier* Render memiliki *cold start* bila layanan tidak aktif >15 menit (dimitigasi dengan *timeout* Axios 30 detik, *graceful degradation* ke tombol WhatsApp, dan *keep-alive ping* ke `/api/v1/health`).

---

## 7. Status & Panduan Integrasi PR Tim

Setiap *learning path* menggabungkan versi kode teruji ke repositori utama ini melalui *pull request* (PR). Selama konsolidasi berjalan, demo tetap memakai deployment yang sudah terhubung.

| Role | Penanggung Jawab | Folder Tujuan | Status | Sumber Acuan |
| :--- | :--- | :--- | :---: | :--- |
| **AE** | Fairuz & Faqih | [`ai/`](ai/README.md) | **Terintegrasi** (`a2b9ca1`) | [dimodali-ai-services](https://github.com/Gahyaka/dimodali-ai-services/tree/a2b9ca1) |
| **FS** | Revo & Yezha | [`frontend/`](frontend/INTEGRASI.md) | Menunggu PR `integrasi/fs` | [dimodali-web/frontend](https://github.com/Gahyaka/dimodali-web/tree/main/frontend) |
| **FS** | Revo & Yezha | [`backend/`](backend/INTEGRASI.md) | Menunggu PR `integrasi/fs` | [dimodali-web/backend](https://github.com/Gahyaka/dimodali-web/tree/main/backend) |
| **DS** | Pebri & Elvina | [`ds/data/`](ds/data/INTEGRASI.md) | Menunggu PR `integrasi/ds-data` | [dimodali-data-analytics](https://github.com/Gahyaka/dimodali-data-analytics) |
| **DS** | Elvina & Pebri | [`ds/dashboard/`](ds/dashboard/INTEGRASI.md) | Menunggu PR `integrasi/ds-dashboard` | [dimodali-sales-dashboard](https://github.com/elvinaa12/dimodali-sales-dashboard) |

### Alur Singkat Membuka PR Integrasi (FS & DS)

```bash
git clone https://github.com/Gahyaka/dimodali-smart-bakery.git
cd dimodali-smart-bakery
git switch -c integrasi/fs   # atau integrasi/ds-data / integrasi/ds-dashboard
# Salin isi folder komponen (tanpa .git, .env, node_modules, .venv, secrets.toml)
git status
git diff --cached --stat
git commit -m "Integrasikan komponen <role> dan README subfolder"
git push -u origin HEAD
```

### Checklist Sebelum Pengumpulan Akhir (20 Desember 2026)

- [x] Komponen AI (`ai/`) beserta artefak `.pkl`, notebook, dan `ai/README.md` terintegrasi tanpa kredensial rahasia.
- [ ] Komponen Web (`frontend/`, `backend/`) dan Data Science (`ds/data/`, `ds/dashboard/`) tergabung lewat PR.
- [ ] Uji ulang alur pelanggan dan pemilik pada versi gabungan dan perbarui [`docs/PENGUJIAN.md`](docs/PENGUJIAN.md).
- [ ] Verifikasi seluruh tautan repositori, panduan PDF, slide presentasi, dan video *pitching* dapat dibuka asesor (*Anyone with the link → Viewer*).
