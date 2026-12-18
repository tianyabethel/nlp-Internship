import json
import re
import time
from pathlib import Path

import requests
import streamlit as st


# --------------------------------------------------
# Configuration
# --------------------------------------------------

API_URL = "http://127.0.0.1:8000"
DATA_PATH = Path(__file__).parent / "Week-5" / "artifacts" / "properties.json"

st.set_page_config(
    page_title="Real Estate Intelligent Search",
    page_icon=None,
    layout="wide"
)


# --------------------------------------------------
# Load listing corpus for keyword comparison
# --------------------------------------------------

@st.cache_data
def load_listings():
    if not DATA_PATH.exists():
        return []

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# Keyword-only baseline
# --------------------------------------------------

def keyword_search(query, listings, top_k=5):
    terms = set(re.findall(r"\b[a-zA-Z0-9]+\b", query.lower()))

    # Ignore common words that do not describe property features
    stop_words = {
        "a", "an", "the", "in", "on", "at", "with", "and",
        "or", "for", "to", "of", "under", "over", "between",
        "bed", "bedroom", "bath", "bathroom", "home", "house"
    }

    terms -= stop_words

    if not terms:
        return []

    scored = []

    for listing in listings:
        remarks = listing.get("remarks", "").lower()

        if not remarks:
            continue

        score = sum(
            len(re.findall(r"\b" + re.escape(term) + r"\b", remarks))
            for term in terms
        )

        if score > 0:
            scored.append({
                "listing_id": listing.get("listing_id"),
                "remarks": listing.get("remarks", ""),
                "keyword_score": score
            })

    scored.sort(key=lambda item: item["keyword_score"], reverse=True)

    return scored[:top_k]


# --------------------------------------------------
# Session metrics
# --------------------------------------------------

if "query_history" not in st.session_state:
    st.session_state.query_history = []

if "feedback" not in st.session_state:
    st.session_state.feedback = []


# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("Real Estate Intelligent Search")

st.write(
    "Search property listings using natural language, "
    "semantic retrieval, and NLP-powered property analysis."
)

with st.sidebar:
    st.header("System status")

    try:
        health = requests.get(f"{API_URL}/health", timeout=5)
        health.raise_for_status()
        health_data = health.json()

        if health_data.get("model_loaded") and health_data.get("index_loaded"):
            st.success("API and search model connected")
        else:
            st.warning("API is running, but resources are not fully loaded.")

    except requests.RequestException:
        st.error("Cannot connect to FastAPI.")
        st.caption("Start the API using: uvicorn api.main:app --reload")

    st.divider()

    st.subheader("Session metrics")
    st.metric("Searches performed", len(st.session_state.query_history))
    st.metric("Feedback received", len(st.session_state.feedback))

    if st.session_state.feedback:
        positive = sum(
            1 for item in st.session_state.feedback
            if item["rating"] == "Positive"
        )
        satisfaction = positive / len(st.session_state.feedback) * 100
        st.metric("Positive feedback", f"{satisfaction:.0f}%")


# --------------------------------------------------
# Search input
# --------------------------------------------------

st.subheader("Find your property")

query = st.text_input(
    "Describe the property you are looking for",
    value="3 bedroom 2 bathroom home under $700k in Irvine with a pool",
    placeholder="Example: modern 3 bedroom home in Irvine with a pool"
)

top_k = st.slider("Number of results", min_value=1, max_value=10, value=5)

search_clicked = st.button("Search properties", type="primary")

if search_clicked:

    if not query.strip():
        st.warning("Please enter a search query.")

    else:
        try:
            # Query parsing
            parse_response = requests.post(
                f"{API_URL}/parse-query",
                json={"text": query},
                timeout=30
            )
            parse_response.raise_for_status()
            parsed_data = parse_response.json()

            # Semantic search
            start_time = time.perf_counter()

            search_response = requests.post(
                f"{API_URL}/search",
                json={"query": query, "top_k": top_k},
                timeout=120
            )
            search_response.raise_for_status()

            elapsed = (time.perf_counter() - start_time) * 1000
            search_data = search_response.json()

            # Keyword baseline
            listings = load_listings()
            keyword_results = keyword_search(query, listings, top_k)

            st.session_state.search_data = search_data
            st.session_state.parsed_data = parsed_data
            st.session_state.keyword_results = keyword_results
            st.session_state.search_latency = elapsed
            st.session_state.current_query = query

            st.session_state.query_history.append({
                "query": query,
                "latency_ms": elapsed,
                "results": search_data.get("count", 0)
            })

        except requests.RequestException as error:
            st.error(f"API request failed: {error}")


# --------------------------------------------------
# Display search results
# --------------------------------------------------

if "search_data" in st.session_state:

    search_data = st.session_state.search_data
    parsed_data = st.session_state.parsed_data
    keyword_results = st.session_state.keyword_results

    st.divider()
    st.subheader("Search overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Semantic results", search_data.get("count", 0))
    col2.metric("Search latency", f"{st.session_state.search_latency:.1f} ms")
    col3.metric("Keyword results", len(keyword_results))

    # Parsed filters
    st.subheader("Natural-language query interpretation")

    filters = parsed_data.get("filters", {})

    if filters:
        filter_cols = st.columns(4)

        for i, (name, value) in enumerate(filters.items()):
            with filter_cols[i % 4]:
                st.info(f"**{name.replace('_', ' ').title()}**\n\n{value}")
    else:
        st.write("No structured filters were identified.")

    st.caption(
        "These are parsed filters. They are not currently applied "
        "to the FAISS semantic search results."
    )

    # Comparison
    st.divider()
    st.subheader("Semantic search vs. keyword search")

    semantic_tab, keyword_tab = st.tabs([
        "NLP semantic results",
        "Keyword-only baseline"
    ])

    with semantic_tab:

        st.write(
            "Results retrieved using Sentence Transformers and the FAISS index."
        )

        for i, listing in enumerate(search_data.get("results", [])):

            with st.expander(
                f"Listing {listing.get('listing_id')} | "
                f"Similarity: {listing.get('similarity_score', 0):.4f}"
            ):

                st.write(listing.get("remarks", ""))

                if st.button(
                    "Generate listing summary",
                    key=f"summary_{listing.get('listing_id')}"
                ):

                    try:
                        summary_response = requests.post(
                            f"{API_URL}/summarize",
                            json={"text": listing.get("remarks", "")},
                            timeout=30
                        )
                        summary_response.raise_for_status()

                        summary = summary_response.json()

                        st.write("**Generated summary**")
                        st.write(summary.get("summary", "No summary returned."))

                        st.write("**Extracted entities**")
                        st.json(summary.get("entities", {}))

                    except requests.RequestException as error:
                        st.error(f"Summary request failed: {error}")

    with keyword_tab:

        st.write(
            "Baseline results ranked by the number of matching query terms "
            "in the listing remarks."
        )

        if not keyword_results:
            st.info("No keyword matches found.")

        for listing in keyword_results:

            with st.expander(
                f"Listing {listing.get('listing_id')} | "
                f"Keyword matches: {listing.get('keyword_score')}"
            ):
                st.write(listing.get("remarks", ""))

    # Feedback
    st.divider()
    st.subheader("Search feedback")

    rating = st.radio(
        "Were these results useful?",
        ["Positive", "Negative"],
        horizontal=True,
        key="feedback_rating"
    )

    if st.button("Submit feedback"):
        st.session_state.feedback.append({
            "query": st.session_state.current_query,
            "rating": rating
        })
        st.success("Feedback recorded for this session.")


# --------------------------------------------------
# Metrics dashboard
# --------------------------------------------------

if st.session_state.query_history:

    st.divider()
    st.subheader("Session analytics")

    history = st.session_state.query_history

    average_latency = sum(
        item["latency_ms"] for item in history
    ) / len(history)

    total_results = sum(
        item["results"] for item in history
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total queries", len(history))
    c2.metric("Average latency", f"{average_latency:.1f} ms")
    c3.metric("Total results returned", total_results)

    st.dataframe(history, use_container_width=True)

    st.caption(
        "Metrics are session-level measurements and reset when the "
        "Streamlit session is restarted."
    )
