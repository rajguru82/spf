# 🥗 Surplus Food Redistribution Platform

> AI + NLP powered platform to connect food donors (restaurants, individuals, stores) with NGOs, volunteers, and buyers — reducing food waste and fighting hunger.

---

## 🏗️ Architecture Overview

```
surplus-food-platform/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, WebSocket endpoint
│   │   ├── database.py          # SQLAlchemy engine + session factory
│   │   ├── models.py            # ORM models: FoodListing, User, Reservation
│   │   ├── schemas.py           # Pydantic request/response schemas
│   │   ├── routes/
│   │   │   ├── listings.py      # CRUD + nearby + reserve endpoints
│   │   │   └── users.py         # User registration + management
│   │   ├── services/
│   │   │   ├── nlp_service.py   # Full NLP pipeline (ner→classify→sentiment→semantic)
│   │   │   └── matching.py      # Ranking engine (distance + urgency + expiry)
│   │   ├── websocket/
│   │   │   └── manager.py       # WebSocket connection manager + broadcast
│   │   └── utils/
│   │       └── geo.py           # Haversine, coord validation, city lookup
│   ├── nlp_core/                # NLP engine (from master-weapon)
│   └── requirements.txt
└── frontend/
    └── src/
        ├── pages/
        │   ├── Home.jsx         # Feed + WebSocket + filter + radius
        │   ├── CreateListing.jsx # Text + Voice input + NLP preview
        │   └── MapView.jsx      # Google Maps / Mock SVG map
        ├── components/
        │   ├── ListingCard.jsx  # Card with reserve modal
        │   └── VoiceInput.jsx   # Web Speech API component
        ├── services/
        │   └── api.js           # Axios service layer
        ├── App.jsx
        └── main.jsx
```

---

## ⚙️ Tech Stack

| Layer      | Technology |
|------------|-----------|
| Backend    | FastAPI, SQLAlchemy, Pydantic, Uvicorn |
| Database   | SQLite (dev) / PostgreSQL (prod) |
| NLP        | spaCy, HuggingFace Transformers, Sentence Transformers |
| Real-time  | WebSockets (FastAPI native) |
| Frontend   | React 18, Vite, Tailwind CSS, Axios |
| Maps       | Google Maps JS API (or mock SVG fallback) |
| Voice      | Web Speech API (browser native) |

---

## 🚀 Setup & Run

### Prerequisites
- Python 3.10+
- Node.js 18+
- pip, npm

---

### 1. Clone / extract the project

```bash
cd surplus-food-platform
```

---

### 2. Backend setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Download spaCy model (required for NER)
python -m spacy download en_core_web_md

# Copy env config
cp .env.example .env
# Edit .env if needed (database URL, CORS origins)

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

Backend runs at: **http://localhost:8000**
API docs (Swagger): **http://localhost:8000/docs**

---

### 3. Frontend setup

```bash
cd frontend

# Install Node dependencies
npm install

# Copy env config
cp .env.example .env
# Set VITE_API_URL=http://localhost:8000
# Set VITE_MAPS_KEY=your_google_maps_key  (optional)

# Start Vite dev server
npm run dev
```

Frontend runs at: **http://localhost:5173**

---

## 🔌 API Reference

### Listings

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/listings/create` | Create listing from raw text (NLP processed) |
| GET | `/listings/nearby?latitude=&longitude=&radius_km=` | Get ranked nearby listings |
| GET | `/listings/all` | Get all listings |
| GET | `/listings/{id}` | Get single listing |
| POST | `/listings/reserve` | Reserve a listing |
| PATCH | `/listings/{id}/status` | Update listing status |

### Users

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/users/register` | Register user |
| GET | `/users/` | List users |
| GET | `/users/{id}` | Get user |
| PATCH | `/users/{id}/location` | Update GPS location |

### WebSocket

```
ws://localhost:8000/ws
```

**Events received by client:**
```json
{ "event": "connected",        "data": { "message": "..." } }
{ "event": "new_listing",      "data": { "id": 1, "food_type": "...", "priority": "..." } }
{ "event": "listing_reserved", "data": { "listing_id": 1, "reserved_by": "..." } }
```

---

## 🧠 NLP Pipeline

When a listing is created, the raw text flows through:

```
raw_text
   │
   ├─► ner(text)              → Named entities (location, date, product)
   ├─► classify(text, intents) → donation / selling / exchange
   ├─► classify(text, foods)   → cooked meal / vegetables / etc.
   ├─► classify(text, urgency) → critical / high / medium / low
   ├─► sentiment(text)         → POSITIVE / NEGATIVE (boosts priority)
   └─► match(intent, anchors)  → semantic normalization
         │
         ▼
   {
     "food_type":   "cooked meal",
     "quantity":    "10 kg",
     "expiry_time": "tonight",
     "location":    "Bandra West, Mumbai",
     "intent":      "donation",
     "priority":    "high"
   }
```

---

## 📊 Matching Score Formula

```python
score = (0.45 × distance_score) + (0.35 × urgency_score) + (0.20 × expiry_score)
```

- **distance_score**: 1.0 at 0 km → 0.0 at radius limit
- **urgency_score**: critical=1.0, high=0.75, medium=0.45, low=0.15
- **expiry_score**: "1 hour"=1.0, "today"=0.8, "tomorrow"=0.5, etc.

Critical/high priority items always surface first regardless of distance.

---

## 🌍 Production Deployment

### Switch to PostgreSQL

```bash
# .env
DATABASE_URL=postgresql://user:password@host:5432/surplus_food
pip install psycopg2-binary
```

### Docker (optional)

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
RUN python -m spacy download en_core_web_md
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 📱 Features Summary

| Feature | Status |
|---------|--------|
| Text input listing | ✅ |
| Voice input (Web Speech API) | ✅ |
| NLP entity extraction (spaCy) | ✅ |
| Intent classification (BART) | ✅ |
| Urgency detection (DistilBERT) | ✅ |
| Semantic normalization (MiniLM) | ✅ |
| Nearby listing ranking | ✅ |
| Real-time WebSocket updates | ✅ |
| Reserve food items | ✅ |
| Google Maps integration | ✅ (mock fallback) |
| Dark-mode UI | ✅ |
| GPS auto-detection | ✅ |
| Priority-based filtering | ✅ |
| Radius slider | ✅ |

---

## 🤝 Built with

- [`master-weapon` nlp_core](./backend/nlp_core) — custom NLP engine
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/) + [Vite](https://vitejs.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [HuggingFace Transformers](https://huggingface.co/)
- [spaCy](https://spacy.io/)
"# spf" 
