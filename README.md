# Study Resource Recommender

A hybrid recommendation system that suggests study resources based on topics using Content-Based Filtering and Collaborative Filtering.

---

## Tech Stack

### Backend

- Python
- FastAPI
- Scikit-learn
- Pandas
- NumPy
- Google Generative AI (Gemini)

### Frontend

- React
- Vite
- Tailwind CSS

---

## Features

- **Content-Based Filtering**: Uses TF-IDF vectorization and cosine similarity to find relevant resources
- **Collaborative Filtering**: Simulates user ratings for personalized recommendations
- **Hybrid Blending**: Combines both approaches with weighted scoring
- **AI-Powered**: Uses Gemini API for enhanced recommendations

---

## Setup

### Prerequisites

- Python 3.12+
- Node.js 18+
- Redis (optional, for caching)

### Backend Setup

1. Navigate to the backend directory:

   ```bash
   cd backend
   ```

2. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - macOS/Linux: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate`

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Configure environment variables:

   ```bash
   cp .env.example .env
   ```

   Then edit `.env` and add your Gemini API key from https://aistudio.google.com/app/apikey

6. Run the backend server:

   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at http://localhost:8000

### Frontend Setup

1. Navigate to the frontend directory:

   ```bash
   cd frontend
   ```

2. Install dependencies:

   ```bash
   npm install
   ```

3. Run the development server:

   ```bash
   npm run dev
   ```

   The frontend will be available at http://localhost:5173

---

## API Endpoints

| Endpoint         | Method | Description                        |
| ---------------- | ------ | ---------------------------------- |
| `/api/recommend` | POST   | Get study resource recommendations |
| `/api/resources` | GET    | Get all available resources        |
| `/api/health`    | GET    | Health check endpoint              |

---

## ML Concepts Applied

| Concept              | Where Used                                                  |
| -------------------- | ----------------------------------------------------------- |
| TF-IDF Vectorization | Convert topic + tags text into numeric feature vectors      |
| Cosine Similarity    | Score content relevance between query and resources         |
| User-Item Matrix     | Simulate user ratings for collaborative filtering           |
| MinMaxScaler         | Normalize content + collab scores to [0, 1] before blending |
| Hybrid Blending      | Weighted sum: α × content_score + β × collab_score          |
| Precision@K          | Evaluate recommendation quality                             |

---

## Project Structure

```
recommendation-system/
├── backend/
│   ├── app/
│   │   └── main.py              # FastAPI routes
│   ├── models/
│   │   └── recommender.py       # Core ML engine
│   ├── data/
│   │   └── resources.py         # Sample resource data
│   ├── requirements.txt         # Python dependencies
│   ├── .env                     # Environment variables (not committed)
│   └── .env.example             # Example environment variables
├── frontend/
│   ├── src/
│   │   ├── main.jsx             # React entry point
│   │   ├── StudyRecommender.jsx # Main component
│   │   └── index.css            # Tailwind CSS
│   ├── package.json             # Node dependencies
│   └── vite.config.js           # Vite configuration
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

---

## License

MIT
