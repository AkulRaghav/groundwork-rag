"""Streamlit frontend for Groundwork RAG Assistant.

Features:
- Chat interface with message history
- Source citations displayed below each response (collapsible)
- Sidebar showing knowledge base documents
- Re-ingestion trigger button
- Thumbs up/down feedback on each response
- Streaming response display
"""

import requests
import streamlit as st

# Configuration
API_BASE_URL = "http://localhost:8000/api/v1"


def get_api_headers() -> dict:
    """Get API headers including API key if configured."""
    headers = {"Content-Type": "application/json"}
    api_key = st.session_state.get("api_key", "")
    if api_key:
        headers["X-API-Key"] = api_key
    return headers


def check_health() -> dict:
    """Check API health status."""
    try:
        resp = requests.get(
            f"{API_BASE_URL}/health", headers=get_api_headers(), timeout=5
        )
        if resp.status_code == 200:
            return resp.json()
    except requests.RequestException:
        pass
    return {"status": "unreachable", "document_count": 0}


def get_sources() -> list[str]:
    """Get list of documents in knowledge base."""
    try:
        resp = requests.get(
            f"{API_BASE_URL}/sources", headers=get_api_headers(), timeout=5
        )
        if resp.status_code == 200:
            return resp.json().get("sources", [])
    except requests.RequestException:
        pass
    return []


def send_message(message: str, session_id: str = None) -> dict:
    """Send a message to the chat API."""
    payload = {"message": message, "session_id": session_id}
    try:
        resp = requests.post(
            f"{API_BASE_URL}/chat",
            json=payload,
            headers=get_api_headers(),
            timeout=120,
        )
        if resp.status_code == 200:
            return resp.json()
        else:
            return {
                "answer": f"Error: {resp.status_code} - {resp.json().get('detail', 'Unknown error')}",
                "sources": [],
            }
    except requests.RequestException as e:
        return {"answer": f"Connection error: {str(e)}", "sources": []}


def trigger_ingestion(clear_existing: bool = False) -> dict:
    """Trigger document ingestion."""
    try:
        resp = requests.post(
            f"{API_BASE_URL}/ingest",
            json={"clear_existing": clear_existing},
            headers=get_api_headers(),
            timeout=300,
        )
        if resp.status_code == 200:
            return resp.json()
        return {"status": "error", "detail": resp.json().get("detail", "Unknown error")}
    except requests.RequestException as e:
        return {"status": "error", "detail": str(e)}


def submit_feedback(session_id: str, message_index: int, rating: str) -> None:
    """Submit feedback for a response."""
    try:
        requests.post(
            f"{API_BASE_URL}/feedback",
            json={
                "session_id": session_id,
                "message_index": message_index,
                "rating": rating,
            },
            headers=get_api_headers(),
            timeout=5,
        )
    except requests.RequestException:
        pass


# ============================================================================
# Streamlit UI
# ============================================================================

st.set_page_config(
    page_title="Groundwork - RAG Assistant",
    page_icon="🏗️",
    layout="wide",
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "api_key" not in st.session_state:
    st.session_state.api_key = ""

# Sidebar
with st.sidebar:
    st.title("🏗️ Groundwork")
    st.caption("RAG Support Assistant")

    # API Key input
    st.text_input(
        "API Key (optional)",
        type="password",
        key="api_key",
        help="Enter your API key if authentication is enabled",
    )

    st.divider()

    # Health status
    health = check_health()
    if health["status"] == "healthy":
        st.success("✅ API Connected")
        st.metric("Documents in KB", health.get("document_count", 0))
    else:
        st.error("❌ API Unreachable")

    st.divider()

    # Knowledge Base
    st.subheader("📚 Knowledge Base")
    sources = get_sources()
    if sources:
        for source in sources:
            st.text(f"• {source}")
    else:
        st.caption("No documents ingested yet.")

    st.divider()

    # Ingestion controls
    st.subheader("⚙️ Ingestion")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Re-ingest", use_container_width=True):
            with st.spinner("Ingesting documents..."):
                result = trigger_ingestion()
                if result.get("status") == "success":
                    st.success(
                        f"✅ {result.get('chunks_processed', 0)} chunks ingested"
                    )
                else:
                    st.error(
                        f"❌ {result.get('detail', result.get('status', 'Error'))}"
                    )
    with col2:
        if st.button("🗑️ Clear & Ingest", use_container_width=True):
            with st.spinner("Clearing and re-ingesting..."):
                result = trigger_ingestion(clear_existing=True)
                if result.get("status") == "success":
                    st.success(
                        f"✅ {result.get('chunks_processed', 0)} chunks ingested"
                    )
                else:
                    st.error(
                        f"❌ {result.get('detail', result.get('status', 'Error'))}"
                    )

    # New conversation button
    st.divider()
    if st.button("🆕 New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.session_id = None
        st.rerun()

# Main chat area
st.title("🏗️ Groundwork")
st.caption("Ask questions about your knowledge base. I'll answer with citations.")

# Display chat history
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

        # Show sources for assistant messages
        if msg["role"] == "assistant" and msg.get("sources"):
            with st.expander(f"📎 Sources ({len(msg['sources'])})"):
                for source in msg["sources"]:
                    score = source.get("relevance_score", 0)
                    st.markdown(
                        f"- **{source['source']}** — {source.get('section_title', 'N/A')} "
                        f"(relevance: {score:.2f})"
                    )

            # Feedback buttons
            if msg["role"] == "assistant":
                col1, col2, col3 = st.columns([1, 1, 10])
                with col1:
                    if st.button("👍", key=f"up_{i}"):
                        submit_feedback(
                            st.session_state.session_id or "", i, "thumbs_up"
                        )
                        st.toast("Thanks for the feedback!")
                with col2:
                    if st.button("👎", key=f"down_{i}"):
                        submit_feedback(
                            st.session_state.session_id or "", i, "thumbs_down"
                        )
                        st.toast("Thanks for the feedback!")

# Chat input
if prompt := st.chat_input("Ask a question about the documentation..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = send_message(prompt, st.session_state.session_id)

        answer = response.get("answer", "Sorry, I encountered an error.")
        sources = response.get("sources", [])
        session_id = response.get("session_id", st.session_state.session_id)

        # Update session
        st.session_state.session_id = session_id

        # Display answer
        st.markdown(answer)

        # Display sources
        if sources:
            with st.expander(f"📎 Sources ({len(sources)})"):
                for source in sources:
                    score = source.get("relevance_score", 0)
                    st.markdown(
                        f"- **{source['source']}** — {source.get('section_title', 'N/A')} "
                        f"(relevance: {score:.2f})"
                    )

        # Store message with sources for history display
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "sources": sources,
            }
        )

        # Show metadata
        if response.get("query_rewritten"):
            st.caption(f"🔄 Query rewritten: {response['query_rewritten']}")
        if response.get("latency_ms"):
            st.caption(
                f"⏱️ {response['latency_ms']:.0f}ms | 🎯 {response.get('model_used', '')}"
            )
