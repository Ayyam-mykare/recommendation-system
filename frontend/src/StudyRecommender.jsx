import { useState, useEffect } from "react";

// ── API Configuration ──────────────────────────────────────────────────────────
const API_BASE = "http://localhost:8000";

// ── Color Palette (Greenish Theme) ─────────────────────────────────────────────
const COLORS = {
  primary: "#10b981", // Emerald green
  primaryDark: "#059669", // Darker emerald
  primaryLight: "#34d399", // Light emerald
  secondary: "#0d9488", // Teal
  accent: "#84cc16", // Lime green
  background: "#022c22", // Very dark green
  surface: "#064e3b", // Dark green surface
  surfaceLight: "#065f46", // Lighter green
  card: "#0f2922", // Card background
  cardBorder: "#1e3a2e", // Card border
  text: "#ecfdf5", // Very light green/white
  textMuted: "#6ee7b7", // Muted green text
  textDim: "#4ade80", // Dim green
  success: "#22c55e", // Success green
  warning: "#eab308", // Yellow
  error: "#ef4444", // Red
};

// ── Type Metadata ──────────────────────────────────────────────────────────────
const TYPE_META = {
  blog: { label: "Article", emoji: "📝", color: COLORS.primary },
  youtube: { label: "Video", emoji: "🎬", color: "#f97316" },
  docs: { label: "Documentation", emoji: "📚", color: "#3b82f6" },
  web: { label: "Web Resource", emoji: "🌐", color: COLORS.secondary },
  course: { label: "Course", emoji: "🎓", color: COLORS.accent },
};

const DIFF_COLOR = {
  beginner: COLORS.success,
  intermediate: COLORS.warning,
  advanced: COLORS.error,
};

// ── API Functions ──────────────────────────────────────────────────────────────
async function fetchFromAPI(endpoint) {
  try {
    const res = await fetch(`${API_BASE}${endpoint}`);
    if (!res.ok) throw new Error(`API error: ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("API fetch error:", err);
    return null;
  }
}

async function llmSearch(query, includeWeb = true, topN = 10) {
  try {
    const res = await fetch(`${API_BASE}/llm-search`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query,
        include_web: includeWeb,
        top_n: topN,
      }),
    });
    if (!res.ok) throw new Error(`API error: ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("LLM Search error:", err);
    return null;
  }
}

async function fetchTopics() {
  try {
    const res = await fetch(`${API_BASE}/topics`);
    if (!res.ok) throw new Error(`API error: ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("Topics fetch error:", err);
    return null;
  }
}

// ── Components ─────────────────────────────────────────────────────────────────

function LoadingSpinner() {
  return (
    <div
      style={{
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        padding: "40px",
      }}
    >
      <div
        style={{
          width: "40px",
          height: "40px",
          border: "3px solid " + COLORS.surfaceLight,
          borderTopColor: COLORS.primary,
          borderRadius: "50%",
          animation: "spin 1s linear infinite",
        }}
      />
      <style>{`
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}

function ResourceCard({ r, rank, onOpen }) {
  const tm = TYPE_META[r.type] || TYPE_META.web;

  return (
    <div
      style={{
        background: COLORS.card,
        border: "1px solid " + COLORS.cardBorder,
        borderRadius: 12,
        padding: "18px 20px",
        marginBottom: 12,
        position: "relative",
        overflow: "hidden",
        transition: "transform 0.2s, border-color 0.2s, box-shadow 0.2s",
      }}
      onMouseEnter={(e) => {
        e.currentTarget.style.borderColor = COLORS.primary;
        e.currentTarget.style.transform = "translateX(4px)";
        e.currentTarget.style.boxShadow = "0 4px 20px rgba(16, 185, 129, 0.15)";
      }}
      onMouseLeave={(e) => {
        e.currentTarget.style.borderColor = COLORS.cardBorder;
        e.currentTarget.style.transform = "translateX(0)";
        e.currentTarget.style.boxShadow = "none";
      }}
    >
      {/* Rank badge */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: 4,
          height: "100%",
          background: `linear-gradient(180deg, ${COLORS.primary}, ${COLORS.secondary})`,
        }}
      />
      <div style={{ display: "flex", alignItems: "flex-start", gap: 14 }}>
        <div
          style={{
            fontSize: 22,
            width: 44,
            height: 44,
            borderRadius: 10,
            background: COLORS.surface,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            flexShrink: 0,
          }}
        >
          {tm.emoji}
        </div>
        <div style={{ flex: 1, minWidth: 0 }}>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              flexWrap: "wrap",
              marginBottom: 4,
            }}
          >
            <span
              style={{
                fontSize: 11,
                fontWeight: 700,
                letterSpacing: 1,
                color: tm.color,
                textTransform: "uppercase",
              }}
            >
              {tm.label}
            </span>
            {r.difficulty && (
              <span
                style={{
                  fontSize: 11,
                  color: DIFF_COLOR[r.difficulty] || COLORS.textMuted,
                  background:
                    (DIFF_COLOR[r.difficulty] || COLORS.textMuted) + "22",
                  padding: "2px 8px",
                  borderRadius: 20,
                  fontWeight: 600,
                }}
              >
                {r.difficulty}
              </span>
            )}
            {r.duration_min && (
              <span style={{ fontSize: 11, color: COLORS.textDim }}>
                ⏱ {r.duration_min} min
              </span>
            )}
            {r.source && (
              <span
                style={{
                  fontSize: 10,
                  color: COLORS.secondary,
                  background: COLORS.secondary + "22",
                  padding: "2px 8px",
                  borderRadius: 20,
                  fontWeight: 600,
                }}
              >
                {r.source === "web"
                  ? "🌐 Web"
                  : r.source === "llm_matched"
                    ? "✨ AI Matched"
                    : "📚 Local"}
              </span>
            )}
          </div>
          <div
            style={{
              fontSize: 15,
              fontWeight: 700,
              color: COLORS.text,
              marginBottom: 6,
              lineHeight: 1.3,
            }}
          >
            #{rank} {r.title}
          </div>
          {r.topic && (
            <div
              style={{ fontSize: 12, color: COLORS.textMuted, marginBottom: 6 }}
            >
              Topic: {r.topic}
            </div>
          )}
          {r.tags && r.tags.length > 0 && (
            <div
              style={{
                display: "flex",
                flexWrap: "wrap",
                gap: 4,
                marginBottom: 10,
              }}
            >
              {r.tags.map((t) => (
                <span
                  key={t}
                  style={{
                    fontSize: 10,
                    color: COLORS.textMuted,
                    background: COLORS.surface,
                    border: "1px solid " + COLORS.cardBorder,
                    padding: "2px 7px",
                    borderRadius: 20,
                  }}
                >
                  {t}
                </span>
              ))}
            </div>
          )}
          {/* Action buttons */}
          <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
            <a
              href={r.url || "#"}
              target="_blank"
              rel="noopener noreferrer"
              onClick={(e) => !r.url && e.preventDefault()}
              style={{
                fontSize: 11,
                padding: "6px 14px",
                borderRadius: 20,
                cursor: r.url ? "pointer" : "not-allowed",
                background: r.url ? COLORS.primary + "22" : "transparent",
                border: `1px solid ${r.url ? COLORS.primary : COLORS.cardBorder}`,
                color: r.url ? COLORS.primary : COLORS.textDim,
                fontFamily: "inherit",
                textDecoration: "none",
                display: "inline-flex",
                alignItems: "center",
                gap: 4,
                fontWeight: 600,
              }}
            >
              ↗ Open Resource
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}

// ── Main App ──────────────────────────────────────────────────────────────────
export default function App() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [insight, setInsight] = useState("");
  const [suggestedTopics, setSuggestedTopics] = useState([]);
  const [loading, setLoading] = useState(false);
  const [apiAvailable, setApiAvailable] = useState(null);
  const [includeWeb, setIncludeWeb] = useState(true);
  const [topN, setTopN] = useState(10);
  const [error, setError] = useState("");

  // Check API availability on mount
  useEffect(() => {
    fetchFromAPI("/").then((data) => {
      setApiAvailable(data !== null);
    });
  }, []);

  async function handleSearch() {
    if (!query.trim()) return;

    setLoading(true);
    setError("");
    setResults([]);
    setInsight("");
    setSuggestedTopics([]);

    const data = await llmSearch(query, includeWeb, topN);

    if (data) {
      setResults(data.results || []);
      setInsight(data.insight || "");
      setSuggestedTopics(data.suggested_topics || []);
      if (data.error) {
        setError(data.error);
      }
    } else {
      setError(
        "Failed to fetch results. Please check if the backend is running.",
      );
    }

    setLoading(false);
  }

  function handleKeyPress(e) {
    if (e.key === "Enter") {
      handleSearch();
    }
  }

  function handleSuggestedTopic(topic) {
    setQuery(topic);
    handleSearch();
  }

  return (
    <div
      style={{
        minHeight: "100vh",
        background: `linear-gradient(135deg, ${COLORS.background} 0%, #0a1f1a 100%)`,
        color: COLORS.text,
        fontFamily:
          "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
        padding: "20px",
      }}
    >
      <div style={{ maxWidth: 900, margin: "0 auto" }}>
        {/* Header */}
        <header
          style={{
            textAlign: "center",
            marginBottom: 40,
            padding: "40px 20px",
          }}
        >
          <div
            style={{
              fontSize: 48,
              marginBottom: 16,
              filter: "drop-shadow(0 0 20px rgba(16, 185, 129, 0.5))",
            }}
          >
            🔍
          </div>
          <h1
            style={{
              fontSize: 36,
              fontWeight: 800,
              marginBottom: 8,
              background: `linear-gradient(135deg, ${COLORS.primary} 0%, ${COLORS.accent} 100%)`,
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              backgroundClip: "text",
            }}
          >
            Smart Study Finder
          </h1>
          <p
            style={{
              color: COLORS.textMuted,
              fontSize: 16,
              maxWidth: 500,
              margin: "0 auto",
            }}
          >
            AI-powered search to find the best learning resources on any topic
          </p>
        </header>

        {/* API Status */}
        {apiAvailable === false && (
          <div
            style={{
              background: COLORS.error + "22",
              border: "1px solid " + COLORS.error,
              borderRadius: 8,
              padding: "12px 16px",
              marginBottom: 24,
              color: COLORS.error,
            }}
          >
            ⚠️ Backend API is not available. Please start the backend server.
          </div>
        )}

        {/* Search Form */}
        <div
          style={{
            background: COLORS.card,
            border: "1px solid " + COLORS.cardBorder,
            borderRadius: 16,
            padding: 24,
            marginBottom: 24,
          }}
        >
          <div style={{ marginBottom: 16 }}>
            <label
              style={{
                display: "block",
                marginBottom: 8,
                color: COLORS.textMuted,
                fontSize: 14,
                fontWeight: 600,
              }}
            >
              What do you want to learn?
            </label>
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="e.g., machine learning basics, python programming, web development..."
              style={{
                width: "100%",
                padding: "14px 18px",
                fontSize: 16,
                borderRadius: 10,
                border: "2px solid " + COLORS.cardBorder,
                background: COLORS.surface,
                color: COLORS.text,
                outline: "none",
                transition: "border-color 0.2s",
                boxSizing: "border-box",
              }}
              onFocus={(e) => {
                e.target.style.borderColor = COLORS.primary;
              }}
              onBlur={(e) => {
                e.target.style.borderColor = COLORS.cardBorder;
              }}
            />
          </div>

          <div
            style={{
              display: "flex",
              gap: 16,
              flexWrap: "wrap",
              alignItems: "flex-end",
            }}
          >
            <div style={{ flex: 1, minWidth: 150 }}>
              <label
                style={{
                  display: "block",
                  marginBottom: 8,
                  color: COLORS.textMuted,
                  fontSize: 14,
                  fontWeight: 600,
                }}
              >
                Include Web Results
              </label>
              <div style={{ display: "flex", gap: 12 }}>
                <button
                  onClick={() => setIncludeWeb(true)}
                  style={{
                    flex: 1,
                    padding: "10px 16px",
                    fontSize: 14,
                    borderRadius: 8,
                    border: "2px solid",
                    cursor: "pointer",
                    background: includeWeb
                      ? COLORS.primary + "22"
                      : "transparent",
                    borderColor: includeWeb
                      ? COLORS.primary
                      : COLORS.cardBorder,
                    color: includeWeb ? COLORS.primary : COLORS.textMuted,
                    fontWeight: 600,
                    transition: "all 0.2s",
                  }}
                >
                  🌐 Yes
                </button>
                <button
                  onClick={() => setIncludeWeb(false)}
                  style={{
                    flex: 1,
                    padding: "10px 16px",
                    fontSize: 14,
                    borderRadius: 8,
                    border: "2px solid",
                    cursor: "pointer",
                    background: !includeWeb
                      ? COLORS.primary + "22"
                      : "transparent",
                    borderColor: !includeWeb
                      ? COLORS.primary
                      : COLORS.cardBorder,
                    color: !includeWeb ? COLORS.primary : COLORS.textMuted,
                    fontWeight: 600,
                    transition: "all 0.2s",
                  }}
                >
                  📚 Local Only
                </button>
              </div>
            </div>

            <div style={{ width: 120 }}>
              <label
                style={{
                  display: "block",
                  marginBottom: 8,
                  color: COLORS.textMuted,
                  fontSize: 14,
                  fontWeight: 600,
                }}
              >
                Max Results
              </label>
              <select
                value={topN}
                onChange={(e) => setTopN(Number(e.target.value))}
                style={{
                  width: "100%",
                  padding: "10px 14px",
                  fontSize: 14,
                  borderRadius: 8,
                  border: "2px solid " + COLORS.cardBorder,
                  background: COLORS.surface,
                  color: COLORS.text,
                  cursor: "pointer",
                }}
              >
                <option value={5}>5 results</option>
                <option value={10}>10 results</option>
                <option value={15}>15 results</option>
                <option value={20}>20 results</option>
              </select>
            </div>

            <button
              onClick={handleSearch}
              disabled={loading || !query.trim()}
              style={{
                padding: "12px 28px",
                fontSize: 16,
                fontWeight: 700,
                borderRadius: 10,
                border: "none",
                background: query.trim()
                  ? `linear-gradient(135deg, ${COLORS.primary} 0%, ${COLORS.secondary} 100%)`
                  : COLORS.surface,
                color: query.trim() ? COLORS.background : COLORS.textDim,
                cursor: query.trim() ? "pointer" : "not-allowed",
                transition: "all 0.2s",
                boxShadow: query.trim()
                  ? "0 4px 15px rgba(16, 185, 129, 0.4)"
                  : "none",
              }}
            >
              {loading ? "Searching..." : "🔍 Search"}
            </button>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div
            style={{
              background: COLORS.error + "22",
              border: "1px solid " + COLORS.error,
              borderRadius: 8,
              padding: "12px 16px",
              marginBottom: 24,
              color: COLORS.error,
            }}
          >
            {error}
          </div>
        )}

        {/* Loading */}
        {loading && <LoadingSpinner />}

        {/* AI Insight */}
        {insight && !loading && (
          <div
            style={{
              background: `linear-gradient(135deg, ${COLORS.surface} 0%, ${COLORS.surfaceLight} 100%)`,
              border: "1px solid " + COLORS.primary,
              borderRadius: 12,
              padding: 20,
              marginBottom: 24,
            }}
          >
            <div
              style={{
                fontSize: 14,
                color: COLORS.primary,
                fontWeight: 700,
                marginBottom: 8,
                display: "flex",
                alignItems: "center",
                gap: 8,
              }}
            >
              ✨ AI Insight
            </div>
            <p
              style={{
                color: COLORS.text,
                fontSize: 15,
                lineHeight: 1.6,
                margin: 0,
              }}
            >
              {insight}
            </p>
          </div>
        )}

        {/* Suggested Topics */}
        {suggestedTopics.length > 0 && !loading && (
          <div style={{ marginBottom: 24 }}>
            <div
              style={{
                fontSize: 14,
                color: COLORS.textMuted,
                fontWeight: 600,
                marginBottom: 12,
              }}
            >
              Related Topics:
            </div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
              {suggestedTopics.map((topic, i) => (
                <button
                  key={i}
                  onClick={() => handleSuggestedTopic(topic)}
                  style={{
                    padding: "6px 14px",
                    fontSize: 13,
                    borderRadius: 20,
                    border: "1px solid " + COLORS.primary,
                    background: COLORS.primary + "15",
                    color: COLORS.primary,
                    cursor: "pointer",
                    fontWeight: 600,
                    transition: "all 0.2s",
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.background = COLORS.primary + "30";
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.background = COLORS.primary + "15";
                  }}
                >
                  {topic}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Results */}
        {!loading && results.length > 0 && (
          <div>
            <div
              style={{
                fontSize: 18,
                fontWeight: 700,
                marginBottom: 16,
                color: COLORS.text,
                display: "flex",
                alignItems: "center",
                gap: 8,
              }}
            >
              📋 Found {results.length} Resources
            </div>
            {results.map((r, i) => (
              <ResourceCard key={r.id || i} r={r} rank={i + 1} />
            ))}
          </div>
        )}

        {/* Empty State */}
        {!loading && results.length === 0 && query && !error && (
          <div
            style={{
              textAlign: "center",
              padding: "60px 20px",
              color: COLORS.textMuted,
            }}
          >
            <div style={{ fontSize: 48, marginBottom: 16 }}>🔎</div>
            <p style={{ fontSize: 16 }}>
              No results found. Try a different search term or check your
              backend connection.
            </p>
          </div>
        )}

        {/* Initial State */}
        {!loading && results.length === 0 && !query && (
          <div
            style={{
              textAlign: "center",
              padding: "60px 20px",
              color: COLORS.textMuted,
            }}
          >
            <div style={{ fontSize: 48, marginBottom: 16 }}>💡</div>
            <p style={{ fontSize: 16 }}>
              Enter any topic above to find learning resources powered by AI
            </p>
          </div>
        )}

        {/* Footer */}
        <footer
          style={{
            textAlign: "center",
            marginTop: 60,
            padding: "20px 0",
            borderTop: "1px solid " + COLORS.cardBorder,
            color: COLORS.textDim,
            fontSize: 13,
          }}
        >
          <p>
            Powered by <span style={{ color: COLORS.primary }}>Gemini LLM</span>{" "}
            + Local Knowledge Base
          </p>
        </footer>
      </div>
    </div>
  );
}
