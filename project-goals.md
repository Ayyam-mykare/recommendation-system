# Study Resource Recommender — Project Goals

---

## Backend Project

**Stack:** Python · Scikit-learn · FastAPI · Pandas · NumPy

### Goal
Build a hybrid recommendation engine exposed as a REST API that accepts a study topic and returns ranked resources using Content-Based Filtering + Collaborative Filtering.

### ML Concepts Applied

| Concept | Where Used |
|---|---|
| TF-IDF Vectorization | Convert topic + tags text into numeric feature vectors |
| Cosine Similarity | Score content relevance between query and resources |
| User-Item Matrix | Simulate user ratings for collaborative filtering |
| MinMaxScaler | Normalize content + collab scores to [0, 1] before blending |
| Hybrid Blending | Weighted sum: `α × content_score + β × collab_score` |
| Precision@K | Evaluate recommendation quality |

### Folder Structure

```
study-recommender/
├── app/
│   └── main.py              # FastAPI routes
├── models/
│   └── recommender.py       # Core ML engine
├── data/
│   └── resources.py         # Dataset (31 resources, 12 topics)
├── notebook_walkthrough.py  # Learn each ML step with printed output
└── requirements.txt
```

### API Endpoints

| Method | Route | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `GET` | `/topics` | List all available study topics |
| `POST` | `/recommend` | Full recommendation with filters + hybrid weights |
| `GET` | `/recommend?topic=...` | Quick query version |
| `GET` | `/resource/{id}` | Fetch a single resource by ID |

### Key Request Parameters (`POST /recommend`)

```json
{
  "topic": "gradient descent",
  "preferred_types": ["blog", "youtube"],
  "difficulty": "beginner",
  "max_duration": 30,
  "top_n": 5,
  "content_weight": 0.6,
  "collab_weight": 0.4
}
```

### Milestones

- [ ] Run `notebook_walkthrough.py` — understand TF-IDF, cosine, collab, hybrid step by step
- [ ] Call `POST /recommend` from Postman or curl
- [ ] Swap simulated user-item matrix with real click/rating data
- [ ] Add more resources to `data/resources.py`
- [ ] Write unit tests for `recommender.py`
- [ ] Deploy API to Railway / Render / AWS

### How to Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# Swagger docs → http://localhost:8000/docs
```

---

## Frontend Project

**Stack:** React · TailwindCSS · JavaScript (TF-IDF implemented in-browser)

### Goal
Build an interactive search UI that lets users explore study resources, tune the hybrid recommendation weights, and visualize content vs collaborative scores — all in real time.

### Features

| Feature | Description |
|---|---|
| Topic search | Free-text query or click a topic pill |
| Type filter | Toggle Blog / Video / Docs |
| Difficulty filter | Beginner or Intermediate |
| Duration filter | Max minutes slider |
| Hybrid slider | Drag to shift weight between Content ↔ Collab |
| Score bars | Visual breakdown of hybrid / content / collab per result |
| How It Works panel | Explains TF-IDF → Cosine → Collab → Hybrid inline |

### Component Structure

```
StudyRecommender.jsx
├── <App />                  # State management, filter logic
│   ├── Header               # Title + technique badges
│   ├── Controls Panel
│   │   ├── Query input + topic pills
│   │   ├── Type / Difficulty / Duration filters
│   │   └── Hybrid weight slider
│   ├── <ResourceCard />     # Per-result card with score bars
│   └── How It Works panel   # ML concepts explainer
```

### In-Browser ML Pipeline

```
User query
   ↓
TF-IDF vectorize (JS implementation)
   ↓
Cosine similarity → content scores[]
   ↓
Pre-computed item-item collab matrix → collab scores[]
   ↓
MinMax normalize both arrays
   ↓
Hybrid blend → sort → filter → render top N
```

### Milestones

- [ ] Load and run `StudyRecommender.jsx` in Claude artifact / CodeSandbox
- [ ] Connect to live FastAPI backend (replace in-browser JS engine with `fetch`)
- [ ] Add a "Saved Resources" list using localStorage
- [ ] Add a learning progress tracker (mark resources as done)
- [ ] Add charts (Recharts) to visualize score distributions
- [ ] Deploy to Vercel / Netlify

### Connect Frontend → Backend

Replace the in-browser `recommend()` function with a real API call:

```js
const res = await fetch("http://localhost:8000/recommend", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ topic, preferred_types: types, difficulty, top_n: topN, content_weight: cw, collab_weight: 1 - cw })
});
const data = await res.json();
setResults(data);
```

---

## Shared Learning Goals

These concepts are exercised across both projects:

- **Feature Engineering** — text → TF-IDF vectors (backend) + in-browser JS (frontend)
- **Model Evaluation** — Precision@K in `notebook_walkthrough.py`
- **Overfitting awareness** — why hybrid > pure content-based (cold start problem)
- **API design** — Pydantic schemas, validation, error handling
- **Cross-validation mindset** — understanding train/test split before extending the dataset

---

*Part of the ML Foundations Roadmap — Month 1–2 Build Projects*
