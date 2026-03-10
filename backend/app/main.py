"""
FastAPI — Study Resource Recommendation API
-------------------------------------------
Run:  uvicorn app.main:app --reload
Docs: http://localhost:8000/docs
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import sys, os
import json
import hashlib
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from models.recommender import StudyRecommender

# Configure Gemini
import google.generativeai as genai
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Redis configuration
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
CACHE_TTL = 3600  # 1 hour cache

# Try to connect to Redis
redis_client = None
try:
    import redis
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)
    redis_client.ping()
    print("✅ Redis connected for caching")
except Exception as e:
    print(f"⚠️ Redis not available: {e}. Caching disabled.")
    redis_client = None

app = FastAPI(
    title="Study Resource Recommender API",
    description="Hybrid (Content-Based + Collaborative) ML Recommendation System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Singleton model (loaded once at startup) ──
recommender = StudyRecommender()


# ─────────────────────────────────────────────
# Schemas
# ─────────────────────────────────────────────
class ResourceOut(BaseModel):
    id: int
    title: str
    type: str
    topic: str
    tags: List[str]
    difficulty: str
    duration_min: int
    url: str
    score: float = Field(..., description="Hybrid recommendation score (0–1)")
    content_score: float = Field(..., description="Content-based score")
    collab_score: float = Field(..., description="Collaborative filtering score")

class RecommendRequest(BaseModel):
    topic: str = Field(..., example="gradient descent")
    preferred_types: Optional[List[str]] = Field(
        None, example=["blog", "youtube"],
        description="Filter by resource type: blog, youtube, docs"
    )
    difficulty: Optional[str] = Field(
        None, example="beginner",
        description="beginner or intermediate"
    )
    max_duration: Optional[int] = Field(
        None, example=30,
        description="Max resource duration in minutes"
    )
    top_n: int = Field(5, ge=1, le=20)
    content_weight: float = Field(0.6, ge=0.0, le=1.0, description="Weight for content-based score")
    collab_weight: float = Field(0.4, ge=0.0, le=1.0, description="Weight for collaborative score")


class LLMSearchRequest(BaseModel):
    query: str = Field(..., example="machine learning basics for beginners")
    include_web: bool = Field(True, description="Search the web for additional resources")
    top_n: int = Field(10, ge=1, le=20, description="Number of results to return")


# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Study Recommender API is running 🚀"}


@app.get("/topics", tags=["Metadata"])
def list_topics():
    """Return all available study topics in the dataset."""
    return {"topics": recommender.get_topics()}


@app.post("/recommend", response_model=List[ResourceOut], tags=["Recommendations"])
def recommend(req: RecommendRequest):
    """
    Hybrid recommendation endpoint.
    
    - **topic**: What you want to study (e.g. "gradient descent", "fastapi")
    - **preferred_types**: Filter to blog / youtube / docs only
    - **difficulty**: beginner or intermediate
    - **max_duration**: Max reading/watch time in minutes
    - **content_weight + collab_weight**: Tune the hybrid blend (must sum to ≤ 1.0)
    """
    if req.content_weight + req.collab_weight > 1.01:
        raise HTTPException(400, "content_weight + collab_weight must be ≤ 1.0")

    results = recommender.recommend(
        topic=req.topic,
        preferred_types=req.preferred_types,
        difficulty=req.difficulty,
        max_duration=req.max_duration,
        top_n=req.top_n,
        content_weight=req.content_weight,
        collab_weight=req.collab_weight,
    )

    if not results:
        raise HTTPException(404, "No resources found matching your filters.")

    return results


@app.get("/resource/{resource_id}", tags=["Metadata"])
def get_resource(resource_id: int):
    """Fetch a single resource by ID."""
    r = recommender.get_resource_by_id(resource_id)
    if not r:
        raise HTTPException(404, f"Resource {resource_id} not found")
    return r


@app.get("/recommend", response_model=List[ResourceOut], tags=["Recommendations"])
def recommend_get(
    topic: str = Query(..., example="logistic regression"),
    top_n: int = Query(5, ge=1, le=20),
    difficulty: Optional[str] = Query(None),
    max_duration: Optional[int] = Query(None),
):
    """Quick GET version of recommend (no body needed)."""
    results = recommender.recommend(
        topic=topic,
        difficulty=difficulty,
        max_duration=max_duration,
        top_n=top_n,
    )
    if not results:
        raise HTTPException(404, "No resources found.")
    return results


# ─────────────────────────────────────────────
# Helper Functions for Caching and Rate Limiting
# ─────────────────────────────────────────────

def get_cache_key(query: str, top_n: int) -> str:
    """Generate a cache key from query parameters."""
    key_str = f"search:{query.lower().strip()}:{top_n}"
    return hashlib.md5(key_str.encode()).hexdigest()

def check_rate_limit(client_id: str = "default") -> bool:
    """Check if client has exceeded rate limit. Returns True if allowed."""
    if not redis_client:
        return True  # No Redis = no rate limiting
    
    rate_key = f"rate_limit:{client_id}"
    try:
        current = redis_client.get(rate_key)
        if current is None:
            redis_client.setex(rate_key, 60, 1)  # 1 request per minute
            return True
        elif int(current) < 10:  # Max 10 requests per minute
            redis_client.incr(rate_key)
            return True
        else:
            return False
    except:
        return True

def get_cached_response(cache_key: str) -> Optional[dict]:
    """Get cached response from Redis."""
    if not redis_client:
        return None
    try:
        cached = redis_client.get(f"cache:{cache_key}")
        if cached:
            return json.loads(cached)
    except:
        pass
    return None

def set_cached_response(cache_key: str, data: dict, ttl: int = CACHE_TTL):
    """Set cached response in Redis."""
    if not redis_client:
        return
    try:
        redis_client.setex(f"cache:{cache_key}", ttl, json.dumps(data))
    except:
        pass


# ─────────────────────────────────────────────
# LLM-Powered Search Endpoint
# ─────────────────────────────────────────────

@app.post("/llm-search", tags=["LLM Search"])
async def llm_search(req: LLMSearchRequest):
    """
    LLM-powered search endpoint using Gemini 2.5 Flash with Redis caching.
    
    Architecture:
    User → FastAPI → Redis (cache) → Gemini API
                     ↓
               Rate Limiter
    
    - **query**: Natural language search query (e.g., "machine learning basics")
    - **include_web**: Whether to generate dynamic resources
    - **top_n**: Number of results to return
    """
    # Check rate limit
    if not check_rate_limit():
        raise HTTPException(429, "Rate limit exceeded. Please try again later.")
    
    # Check cache first
    cache_key = get_cache_key(req.query, req.top_n)
    cached = get_cached_response(cache_key)
    if cached:
        cached["cached"] = True
        return cached
    
    results = []
    
    # Use Gemini 2.5 Flash to generate dynamic resources for ANY topic
    if GEMINI_API_KEY:
        try:
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            # Generate learning resources dynamically using Gemini
            resource_prompt = f"""Generate {req.top_n} high-quality learning resources for the topic: "{req.query}"

For each resource, provide:
- title: A clear, descriptive title for a learning resource
- url: A valid, real URL to a free learning resource (like documentation, tutorials, courses, videos)
- type: one of [blog, youtube, docs, course]
- description: Brief description of what this resource covers
- difficulty: beginner, intermediate, or advanced
- duration_min: Estimated time to complete (in minutes)
- tags: Related keywords

Return as a JSON array with this exact structure:
[
  {{"title": "...", "url": "...", "type": "...", "description": "...", "difficulty": "...", "duration_min": 30, "tags": ["..."]}}
]

IMPORTANT: Only include REAL, VALID URLs that actually exist. Prefer well-known resources like:
- Official documentation (MDN, Python docs, React docs, etc.)
- Free courses (Coursera, edX, freeCodeCamp, etc.)
- Quality YouTube channels
- Trusted tutorial sites

Do NOT make up URLs. If you cannot find real URLs for a topic, use placeholder URLs from the actual domain."""

            response = model.generate_content(resource_prompt)
            response_text = response.text.strip()
            
            # Parse the JSON response
            import re
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                try:
                    resources_data = json.loads(json_match.group())
                    
                    # Convert to our result format
                    for i, r in enumerate(resources_data):
                        results.append({
                            "id": 1000 + i,
                            "title": r.get("title", ""),
                            "type": r.get("type", "blog"),
                            "topic": req.query,
                            "tags": r.get("tags", [req.query]),
                            "difficulty": r.get("difficulty", "beginner"),
                            "duration_min": r.get("duration_min", 30),
                            "url": r.get("url", ""),
                            "score": 1.0 - (i * 0.1),
                            "source": "ai_generated"
                        })
                except json.JSONDecodeError as e:
                    print(f"JSON parse error: {e}")
            
            # Generate learning insight
            insight_prompt = f"""Explain how to learn "{req.query}" effectively. Provide:
1. A brief overview (1-2 sentences)
2. Suggested learning order (3-4 steps)
3. 3 related topics to explore next

Format as JSON:
{{"insight": "...", "suggested_topics": ["topic1", "topic2", "topic3"]}}"""

            insight_response = model.generate_content(insight_prompt)
            insight_text = insight_response.text.strip()
            
            try:
                insight_match = re.search(r'\{.*\}', insight_text, re.DOTALL)
                if insight_match:
                    insight_data = json.loads(insight_match.group())
                else:
                    insight_data = {"insight": insight_text, "suggested_topics": []}
            except:
                insight_data = {"insight": insight_text, "suggested_topics": []}
            
            response_data = {}
            if results:
                response_data = {
                    "results": results[:req.top_n],
                    "insight": insight_data.get("insight", ""),
                    "suggested_topics": insight_data.get("suggested_topics", [])
                }
            else:
                response_data = {
                    "results": [],
                    "insight": "No resources found. Try a different search term.",
                    "suggested_topics": [],
                    "error": "Could not generate resources for this topic"
                }
            
            # Cache the response
            set_cached_response(cache_key, response_data)
            
            return response_data
            
        except Exception as e:
            print(f"Gemini API error: {e}")
            return {
                "results": [],
                "insight": "",
                "suggested_topics": [],
                "error": str(e)
            }
    else:
        # No Gemini API key - return helpful message
        return {
            "results": [],
            "insight": "Please configure GEMINI_API_KEY in backend/.env to enable AI-powered search.",
            "suggested_topics": [],
            "error": "No Gemini API key configured"
        }


async def search_web(query: str, top_n: int):
    """Search the web for relevant learning resources."""
    try:
        # Use a simple web search approach via Gemini
        if not GEMINI_API_KEY:
            return []
        
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""Find {top_n} high-quality online learning resources for: "{query}"

For each resource, provide:
- title: A descriptive title
- url: A valid URL  
- type: one of [blog, youtube, docs, course]
- description: Brief description

Return as JSON array with fields: title, url, type, description
Only include real, accessible URLs."""

        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Extract JSON from response
        import re
        web_resources = []
        json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
        if json_match:
            try:
                web_resources = json.loads(json_match.group())
            except:
                pass
        
        results = []
        for i, r in enumerate(web_resources[:top_n]):
            results.append({
                "id": 1000 + i,
                "title": r.get("title", ""),
                "type": r.get("type", "web"),
                "topic": query,
                "tags": ["web search", "external"],
                "difficulty": "beginner",
                "duration_min": 30,
                "url": r.get("url", ""),
                "score": 0.9,
                "source": "web"
            })
        
        return results
        
    except Exception as e:
        print(f"Web search error: {e}")
        return []


@app.get("/llm-search", tags=["LLM Search"])
def llm_search_get(
    query: str = Query(..., example="machine learning basics"),
    include_web: bool = Query(True),
    top_n: int = Query(10, ge=1, le=20),
):
    """Quick GET version of LLM search."""
    req = LLMSearchRequest(query=query, include_web=include_web, top_n=top_n)
    return llm_search(req)
