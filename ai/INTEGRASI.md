# AE — layanan AI dan evaluasi model

> **Status:** Terintegrasi dari `Gahyaka/dimodali-ai-services` commit `ba5feb9` pada 15 Desember 2026. Dokumentasi lengkap arsitektur AI, endpoint, sumber dataset/lisensi (`PRDECT-ID` CC BY 4.0), uji 10 OOD, dan evaluasi 2 model tersedia di [`ai/README.md`](README.md).

Salin isi [repo AI](https://github.com/Gahyaka/dimodali-ai-services/tree/ba5feb9) ke folder ini. Sertakan `app/` beserta artefak model, `data/`, `scripts/`, `requirements.txt`, `.python-version`, `.env.example`, konfigurasi Render dan README sumber. Pertahankan jalur relatif di dalam `ai/`.

## Menjalankan setelah kode masuk

Dari folder `ai/`, aktifkan lingkungan virtual Python sesuai versi proyek. Siapkan `.env` dari contoh. Sinkronkan `INTERNAL_API_KEY` dengan backend melalui kanal privat. Layanan membutuhkan konfigurasi Gemini untuk membangun indeks dan menjawab pertanyaan RAG.

```sh
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000 --reload
```

Periksa `/api/v1/health` dan `/docs`. Bedakan kesiapan model intent, sentimen, dan indeks ChromaDB. Uji integrasi melalui Express setelah pemeriksaan lokal.

## Bukti untuk PR

- Faqih melampirkan notebook intent dan sentimen, sumber data, pembagian data dan alasan pemilihan model. Cantumkan rujukan PRDECT-ID di README sumber.
- Fairuz memeriksa routing, guardrail, klarifikasi, fallback, pengalihan WhatsApp dan keakuratan harga yang dijawab asisten.
- Laporkan metrik validasi silang dan holdout secara terpisah. Catat IndoBERT-Lite sebagai eksperimen selama layanan menggunakan Logistic Regression.
- Tinjau kasus SEN-05 dan ulangi uji rekomendasi agar kartu produk hanya memuat produk katalog.

[Skenario bersama](../docs/PENGUJIAN.md)
