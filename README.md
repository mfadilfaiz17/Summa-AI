# SummaAI

SummaAI adalah aplikasi web untuk merangkum dokumen secara otomatis dengan AI. Proyek ini terdiri dari backend **FastAPI** dan frontend **React + Vite**.

## Stack yang Digunakan

- **Backend:** Python, FastAPI, Uvicorn
- **AI / NLP:** Hugging Face Transformers, PyTorch, SentencePiece
- **Dokumentasi & File:** python-docx, PyMuPDF, python-multipart
- **Frontend:** React, Vite
- **Tooling:** ESLint

## Fitur Utama

- Upload dokumen untuk diproses menjadi ringkasan.
- Hasil ringkasan bisa disimpan dan diunduh dalam format **DOCX**.
- Riwayat proses disimpan di browser pengguna.
- Mendukung tema **light/dark**.
- Menyediakan endpoint health check untuk monitoring.

## Struktur Proyek

- `runtime_uploads/` - folder sementara untuk file unggahan.
- `summaai-backend/` - API FastAPI untuk proses ringkasan dan export dokumen.
- `summaai-frontend/` - UI React untuk upload, melihat hasil, dan riwayat.

```text
.
├─ runtime_uploads/
├─ summaai-backend/
│  ├─ Procfile
│  ├─ requirements.txt
│  └─ app/
│     ├─ main.py
│     ├─ api/
│     │  └─ routes/
│     │     ├─ health.py
│     │     └─ summaries.py
│     ├─ data/
│     ├─ schemas/
│     ├─ services/
│     └─ utils/
└─ summaai-frontend/
	├─ package.json
	├─ vite.config.js
	└─ src/
		├─ App.jsx
		├─ main.jsx
		├─ index.css
		└─ components/
			├─ ParticleBg.jsx
			└─ Workspace.jsx
```

## Menjalankan Backend

```bash
cd summaai-backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend akan berjalan di `http://127.0.0.1:8000`.

## Menjalankan Frontend

```bash
cd summaai-frontend
npm install
npm run dev
```

Frontend akan berjalan di `http://127.0.0.1:5173`.

## Endpoint Utama

- `GET /api/health/` - mengecek status backend.
- `POST /api/pipeline/batch` - upload dan proses satu atau banyak dokumen.
- `GET /api/download/docs/{filename}` - mengunduh file DOCX hasil ringkasan.

## Catatan

- Backend menggunakan model Hugging Face untuk proses ringkasan.
- Pastikan koneksi internet tersedia saat backend mengakses layanan model.