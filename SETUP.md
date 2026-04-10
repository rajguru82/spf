# Surplus Food Platform — Setup Guide

## Prerequisites
- Python 3.10+ 
- Node.js 18+

---

## Backend Setup

### Step 1 — Create virtual environment
```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```

### Step 2 — Install dependencies (ORDER MATTERS)
```bash
pip install --upgrade pip

# Install torch FIRST (prevents resolution-too-deep error)
pip install torch==2.3.0

# Install everything else
pip install fastapi==0.111.0 uvicorn[standard]==0.29.0 python-multipart==0.0.9
pip install sqlalchemy==2.0.30 pydantic==2.7.1 email-validator==2.1.1
pip install python-dotenv==1.0.1 httpx==0.27.0
pip install transformers==4.41.1 sentence-transformers==3.0.0
pip install "spacy==3.7.4" numpy==1.26.4

# Uninstall fastapi-cli (conflicts with spacy's typer version)
pip uninstall fastapi-cli -y
```

### Step 3 — Download spaCy model
```bash
python -m spacy download en_core_web_md
```

### Step 4 — Run the backend
```bash
python -m uvicorn app.main:app --reload --port 8000
```

**Note:** The app runs in "regex-only mode" if NLP models aren't downloaded yet.
All endpoints work normally — NLP features are just less accurate.

---

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

---

## Deploy to Production

### Backend (Render / Railway / Fly.io)
1. Push to GitHub
2. Set environment variables:
   - `DATABASE_URL` = your PostgreSQL URL
   - `ALLOWED_ORIGINS` = your frontend URL
3. Build command: `pip install -r requirements.txt`
4. Start command: `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`

> ⚠️ NLP models (torch, transformers) require ~4GB RAM. Use at least a 2GB RAM instance,
> or disable NLP and use regex-only mode by not installing torch/transformers.

### Frontend (Vercel / Netlify)
1. Set `VITE_API_URL` = your backend URL
2. Build command: `npm run build`
3. Publish directory: `dist`

---

## Troubleshooting

| Error | Fix |
|---|---|
| `resolution-too-deep` | Install torch first, then other packages separately |
| `typer` conflict | Run `pip uninstall fastapi-cli -y` |
| spaCy ForwardRef error | Run in a fresh venv — pydantic v1/v2 conflict |
| `uvicorn not found` | Use `python -m uvicorn` instead of just `uvicorn` |
| App starts but NLP fails | NLP falls back to regex — app still works |
