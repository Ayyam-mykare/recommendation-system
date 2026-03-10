"""
Study Resource Recommendation Engine
-------------------------------------
Techniques used:
  1. Content-Based Filtering  → TF-IDF on tags + topic text
  2. Collaborative Filtering  → User interaction history (simulated)
  3. Hybrid                   → Weighted blend of both scores
"""

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler
from typing import List, Dict, Optional
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from data.resources import resources


class StudyRecommender:
    def __init__(self):
        self.df = pd.DataFrame(resources)
        self._build_content_matrix()
        self._build_collab_matrix()

    # ─────────────────────────────────────────────
    # 1. CONTENT-BASED FILTERING
    # ─────────────────────────────────────────────
    def _build_content_matrix(self):
        """
        Combine topic + tags into a single text blob, then
        compute TF-IDF vectors for every resource.
        Cosine similarity between these vectors = content score.
        """
        self.df["content_soup"] = (
            self.df["topic"] + " "
            + self.df["tags"].apply(lambda t: " ".join(t)) + " "
            + self.df["type"] + " "
            + self.df["difficulty"]
        )

        self.tfidf = TfidfVectorizer(stop_words="english")
        tfidf_matrix = self.tfidf.fit_transform(self.df["content_soup"])
        # Shape: (n_resources, n_vocab)
        self.content_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
        # content_sim[i][j] = how similar resource i and j are

    # ─────────────────────────────────────────────
    # 2. COLLABORATIVE FILTERING (user-item matrix)
    # ─────────────────────────────────────────────
    def _build_collab_matrix(self):
        """
        Simulated user-item interaction matrix.
        Rows = users, Cols = resource IDs.
        Values = rating (1–5) or 0 if not seen.

        In production: replace with real user click/rating data.
        """
        np.random.seed(42)
        n_users = 50
        n_items = len(self.df)

        # Sparse ratings: most users rated ~20% of resources
        mask = np.random.rand(n_users, n_items) < 0.2
        ratings = np.where(mask, np.random.randint(1, 6, (n_users, n_items)), 0)
        self.user_item = pd.DataFrame(
            ratings,
            columns=self.df["id"].tolist()
        )

        # Item-item similarity from user-item matrix
        # (which resources get rated similarly by the same users?)
        item_matrix = self.user_item.T.values.astype(float)
        self.collab_sim = cosine_similarity(item_matrix)

    # ─────────────────────────────────────────────
    # 3. HYBRID RECOMMENDATIONS
    # ─────────────────────────────────────────────
    def recommend(
        self,
        topic: str,
        preferred_types: Optional[List[str]] = None,   # ["blog","youtube","docs"]
        difficulty: Optional[str] = None,               # "beginner" | "intermediate"
        max_duration: Optional[int] = None,             # minutes
        top_n: int = 5,
        content_weight: float = 0.6,                    # hybrid knob
        collab_weight: float = 0.4,
    ) -> List[Dict]:
        """
        Hybrid recommender:
          final_score = content_weight * content_score
                      + collab_weight  * collab_score

        Steps:
          1. Encode the query topic with TF-IDF
          2. Score all resources by content similarity
          3. Score all resources by collaborative similarity
          4. Blend → filter → sort → return top_n
        """
        # ── Step 1: encode query ──────────────────
        query_vec = self.tfidf.transform([topic])
        tfidf_matrix = self.tfidf.transform(self.df["content_soup"])
        content_scores = cosine_similarity(query_vec, tfidf_matrix).flatten()

        # ── Step 2: collaborative scores ──────────
        # find most similar resources to highly content-matched one
        best_content_idx = int(np.argmax(content_scores))
        collab_scores = self.collab_sim[best_content_idx]

        # ── Step 3: normalize both to [0,1] ───────
        scaler = MinMaxScaler()
        c_norm = scaler.fit_transform(content_scores.reshape(-1, 1)).flatten()
        cf_norm = scaler.fit_transform(collab_scores.reshape(-1, 1)).flatten()

        # ── Step 4: hybrid blend ──────────────────
        hybrid = content_weight * c_norm + collab_weight * cf_norm

        df = self.df.copy()
        df["score"] = hybrid
        df["content_score"] = c_norm
        df["collab_score"] = cf_norm

        # ── Step 5: apply filters ─────────────────
        if preferred_types:
            df = df[df["type"].isin(preferred_types)]
        if difficulty:
            df = df[df["difficulty"] == difficulty]
        if max_duration:
            df = df[df["duration_min"] <= max_duration]

        # ── Step 6: sort & return ─────────────────
        results = df.sort_values("score", ascending=False).head(top_n)
        return results[[
            "id", "title", "type", "topic", "tags",
            "difficulty", "duration_min", "url",
            "score", "content_score", "collab_score"
        ]].to_dict(orient="records")

    def get_topics(self) -> List[str]:
        return sorted(self.df["topic"].unique().tolist())

    def get_resource_by_id(self, resource_id: int) -> Optional[Dict]:
        row = self.df[self.df["id"] == resource_id]
        return row.to_dict(orient="records")[0] if not row.empty else None
