"""Admin Dashboard - lightweight observability view.

Shows: total queries, average latency, not-found queries (knowledge base gaps),
estimated daily API cost, and feedback summary.
"""

import requests
import streamlit as st

API_BASE_URL = "http://localhost:8000/api/v1"


def get_api_headers() -> dict:
    headers = {"Content-Type": "application/json"}
    api_key = st.session_state.get("api_key", "")
    if api_key:
        headers["X-API-Key"] = api_key
    return headers


def get_stats() -> dict:
    try:
        resp = requests.get(
            f"{API_BASE_URL}/stats", headers=get_api_headers(), timeout=5
        )
        if resp.status_code == 200:
            return resp.json()
    except requests.RequestException:
        pass
    return {}


st.set_page_config(page_title="Groundwork Admin", page_icon="📊", layout="wide")

st.title("📊 Admin Dashboard")
st.caption("Monitoring and observability for Groundwork RAG Assistant")

# API key input
st.sidebar.text_input("API Key", type="password", key="api_key")

stats = get_stats()

if not stats:
    st.error("❌ Cannot reach API. Is the server running?")
    st.stop()

# Metrics row
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Queries Today", stats.get("total_queries_today", 0))
with col2:
    st.metric("Avg Latency", f"{stats.get('average_latency_ms', 0):.0f}ms")
with col3:
    st.metric("P95 Latency", f"{stats.get('p95_latency_ms', 0):.0f}ms")
with col4:
    st.metric("Est. Cost Today", f"${stats.get('estimated_cost_today_usd', 0):.4f}")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 System Status")
    st.metric("Documents in KB", stats.get("document_count", 0))
    st.metric("Active Sessions", stats.get("active_sessions", 0))
    st.metric("Total Tokens Today", stats.get("total_tokens_today", 0))

with col2:
    st.subheader("❓ Knowledge Base Gaps")
    st.caption("Queries that returned 'not found' — these reveal missing content.")
    not_found = stats.get("not_found_queries", [])
    if not_found:
        for q in not_found:
            st.text(f"• {q}")
    else:
        st.success("No unanswered queries today!")

st.divider()
st.caption("Dashboard auto-refreshes on page load. Stats cover the last 24 hours.")
