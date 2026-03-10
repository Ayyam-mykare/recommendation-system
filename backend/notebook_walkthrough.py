"""
study_recommender_notebook.py
──────────────────────────────────────────────────────────────
A walkthrough of every ML concept powering this recommender.
Run each section independently to learn as you go.
"""

# ══════════════════════════════════════════════════════════════
# SECTION 1 — FEATURE ENGINEERING (text → numbers)
# ══════════════════════════════════════════════════════════════
"""
CONCEPT: Computers can't understand raw text.
We convert text into numbers using TF-IDF:
  TF  = how often a word appears in THIS document
  IDF = how rare the word is across ALL documents
  TF-IDF = TF × IDF  →  rare but frequent words score highest
"""
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

docs = [
    "gradient descent optimization math",
    "logistic regression classification sigmoid",
    "gradient descent learning rate"
]

tfidf = TfidfVectorizer()
matrix = tfidf.fit_transform(docs)

print("Vocabulary:", tfidf.get_feature_names_out())
print("TF-IDF matrix shape:", matrix.shape)  # (3 docs, n_words)
print("Dense matrix:\n", matrix.toarray().round(2))
# Notice: 'gradient' and 'descent' appear in doc 0 & 2, so IDF is lower
# 'sigmoid' only appears once → high IDF score


# ══════════════════════════════════════════════════════════════
# SECTION 2 — CONTENT-BASED SIMILARITY (cosine similarity)
# ══════════════════════════════════════════════════════════════
"""
CONCEPT: Cosine similarity measures the ANGLE between two vectors.
  - Score = 1.0 → identical direction (very similar)
  - Score = 0.0 → perpendicular (nothing in common)

Used here: find resources most similar to a user's query.
"""
from sklearn.metrics.pairwise import cosine_similarity

query = tfidf.transform(["gradient descent"])
scores = cosine_similarity(query, matrix).flatten()

print("\nQuery: 'gradient descent'")
for i, (doc, score) in enumerate(zip(docs, scores)):
    print(f"  Doc {i}: score={score:.3f}  → '{doc}'")
# Doc 0 and Doc 2 should score highest (they mention gradient descent)


# ══════════════════════════════════════════════════════════════
# SECTION 3 — COLLABORATIVE FILTERING (user-item matrix)
# ══════════════════════════════════════════════════════════════
"""
CONCEPT: "Users who liked X also liked Y"
We build a matrix:  rows = users, cols = items, values = ratings.
Then compute item-item similarity from this matrix.
"""
import pandas as pd

# Simulated: 5 users rated 4 resources (0 = not rated)
user_item = pd.DataFrame({
    "GradDesc_blog":  [5, 4, 0, 0, 3],
    "GradDesc_video": [4, 5, 0, 0, 4],
    "LogReg_blog":    [0, 0, 5, 4, 0],
    "LogReg_video":   [0, 0, 4, 5, 0],
})

print("\nUser-Item Matrix:")
print(user_item)

item_sim = cosine_similarity(user_item.T)
item_sim_df = pd.DataFrame(item_sim, index=user_item.columns, columns=user_item.columns)

print("\nItem-Item Similarity:")
print(item_sim_df.round(2))
# Notice: GradDesc resources are similar to each other (not to LogReg)
# This is collaborative filtering — no content knowledge needed!


# ══════════════════════════════════════════════════════════════
# SECTION 4 — HYBRID BLENDING
# ══════════════════════════════════════════════════════════════
"""
CONCEPT: Combine content + collaborative scores with weights.
  final_score = α × content_score + β × collab_score

Feature Scaling (MinMaxScaler): normalize both scores to [0,1]
before blending — otherwise one might dominate due to scale.
"""
from sklearn.preprocessing import MinMaxScaler

content_scores = np.array([0.9, 0.7, 0.1, 0.05])
collab_scores  = np.array([0.3, 0.8, 0.2, 0.6])

scaler = MinMaxScaler()
c_norm  = scaler.fit_transform(content_scores.reshape(-1,1)).flatten()
cf_norm = scaler.fit_transform(collab_scores.reshape(-1,1)).flatten()

alpha, beta = 0.6, 0.4
hybrid = alpha * c_norm + beta * cf_norm

print("\nHybrid scores (content=0.6, collab=0.4):")
for i, (c, cf, h) in enumerate(zip(c_norm, cf_norm, hybrid)):
    print(f"  Resource {i}: content={c:.2f}, collab={cf:.2f}, HYBRID={h:.2f}")


# ══════════════════════════════════════════════════════════════
# SECTION 5 — MODEL EVALUATION
# ══════════════════════════════════════════════════════════════
"""
CONCEPT: How do we know the recommender is good?
Use Precision@K: "Of the top-K recommendations, how many are relevant?"
"""
def precision_at_k(recommended: list, relevant: list, k: int) -> float:
    top_k = recommended[:k]
    hits = len(set(top_k) & set(relevant))
    return hits / k

recommended = [1, 7, 8, 3, 12]   # IDs we recommended
relevant     = [7, 8, 15, 3]       # IDs user actually liked

for k in [1, 3, 5]:
    p = precision_at_k(recommended, relevant, k)
    print(f"  Precision@{k} = {p:.2f}")
# Precision@3 = 2/3 = 0.67 (2 of our top 3 were relevant)


# ══════════════════════════════════════════════════════════════
# SECTION 6 — FULL PIPELINE (using our recommender)
# ══════════════════════════════════════════════════════════════
import sys, os
sys.path.append(os.path.dirname(__file__))
from models.recommender import StudyRecommender

rec = StudyRecommender()

print("\n=== Full Hybrid Recommender — 'gradient descent' ===")
results = rec.recommend(
    topic="gradient descent",
    preferred_types=["youtube", "blog"],
    difficulty="beginner",
    top_n=5
)
for r in results:
    print(f"  [{r['type']:8}] {r['title']}")
    print(f"             score={r['score']:.3f} | content={r['content_score']:.3f} | collab={r['collab_score']:.3f}")
