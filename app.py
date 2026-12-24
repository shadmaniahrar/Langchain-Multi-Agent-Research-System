import re
import time
import streamlit as st
from src.agents.agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)

# -----------------------------------------------------------------------------
# Page Config & Custom Styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Multi-Agent AI Research System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-title {
        font-size: 2.3rem;
        font-weight: 800;
        background: linear-gradient(90deg, #4F8BF9 0%, #9B51E0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        color: #9CA3AF;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        text-align: center;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #9CA3AF;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #F3F4F6;
        margin-top: 0.2rem;
    }
    .report-box {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Normalization & Helper Functions
# -----------------------------------------------------------------------------
def to_text(value) -> str:
    """Safely normalize strings, LangChain/Gemini content blocks, dicts, or None to str."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts = [to_text(item) for item in value]
        return "\n".join(p for p in parts if p)
    if isinstance(value, dict):
        for key in ("text", "content", "output", "value"):
            if key in value and value[key] is not None:
                return to_text(value[key])
        return str(value)
    if hasattr(value, "content"):
        return to_text(getattr(value, "content"))
    return str(value)


def extract_message_text(result) -> str:
    """Extract final text safely from an agent/chain invocation result."""
    if isinstance(result, dict) and "messages" in result and result["messages"]:
        last_msg = result["messages"][-1]
        return to_text(getattr(last_msg, "content", last_msg))
    return to_text(result)


def extract_score(feedback: str) -> str:
    """Extract 'X/10' from the critic output."""
    text = to_text(feedback)
    match = re.search(r"Score:\s*(\d+(?:\.\d+)?\s*/\s*10)", text, re.IGNORECASE)
    return match.group(1).replace(" ", "") if match else "N/A"


def extract_urls(text: str) -> list[str]:
    """Extract unique URLs safely from normalized text."""
    clean_text = to_text(text)
    urls = re.findall(r"https?://[^\s\)\]>\"']+", clean_text)
    seen = set()
    unique_urls = []
    for url in urls:
        trimmed = url.rstrip(".,;:")
        if trimmed and trimmed not in seen:
            seen.add(trimmed)
            unique_urls.append(trimmed)
    return unique_urls


# -----------------------------------------------------------------------------
# Session State Defaults
# -----------------------------------------------------------------------------
if "topic_input" not in st.session_state:
    st.session_state["topic_input"] = ""

# -----------------------------------------------------------------------------
# Sidebar (Architecture & Controls)
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Agent Pipeline")
    st.markdown(
        """
        1. **🔍 Search Agent** — Finds recent web sources via Tavily
        2. **🕷️ Reader Agent** — Picks & scrapes top URL with Trafilatura
        3. **✍️ Writer Chain** — Synthesizes structured report
        4. **🧪 Critic Chain** — Evaluates & scores draft strictly
        """
    )
    st.divider()
    st.markdown("### 🛠️ Tech Stack")
    st.caption("LangChain • Google Gemini • Tavily • Trafilatura • Streamlit")
    st.divider()
    if st.button("🗑️ Clear Session", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# -----------------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------------
st.markdown('<div class="main-title">🧠 Multi-Agent AI Research System</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Autonomous Search → Scrape → Write → Critique pipeline powered by LangChain & Gemini</div>',
    unsafe_allow_html=True,
)

# Example topic quick-fill buttons
st.markdown("**Try an example topic:**")
col_ex1, col_ex2, col_ex3 = st.columns(3)
with col_ex1:
    if st.button("AI Impact on Job Market 2026", use_container_width=True):
        st.session_state["topic_input"] = "The impact of AI on the job market in 2026"
        st.rerun()
with col_ex2:
    if st.button("Agentic AI in Healthcare", use_container_width=True):
        st.session_state["topic_input"] = "Applications of Agentic AI in Healthcare Operations"
        st.rerun()
with col_ex3:
    if st.button("RAG vs Fine-Tuning Trends", use_container_width=True):
        st.session_state["topic_input"] = "Enterprise adoption of RAG vs Fine-Tuning for LLMs"
        st.rerun()

# Main Input Form
with st.form("research_form"):
    topic = st.text_input(
        "Enter a research topic",
        key="topic_input",
        placeholder="e.g., The impact of AI on the job market in 2026",
    )
    run_btn = st.form_submit_button(
        "🚀 Run Multi-Agent Research",
        type="primary",
        use_container_width=True,
    )

# -----------------------------------------------------------------------------
# Pipeline Execution (With Live Step-by-Step UI)
# -----------------------------------------------------------------------------
if run_btn:
    clean_topic = to_text(topic).strip()
    if not clean_topic:
        st.warning("Please enter a research topic first.")
    else:
        start_time = time.time()
        state = {}

        with st.status("Initializing Multi-Agent Pipeline...", expanded=True) as status:
            try:
                # Step 1: Search Agent
                st.write("🔍 **Step 1/4:** Search Agent is gathering recent web sources...")
                search_agent = build_search_agent()
                search_result = search_agent.invoke({
                    "messages": [
                        ("user", f"Find recent, reliable and detailed information about: {clean_topic}")
                    ]
                })
                state["search_results"] = extract_message_text(search_result)
                st.write("✅ Search complete.")

                # Step 2: Reader Agent
                st.write("🕷️ **Step 2/4:** Reader Agent is selecting and scraping the top resource...")
                reader_agent = build_reader_agent()
                reader_result = reader_agent.invoke({
                    "messages": [
                        (
                            "user",
                            f"Based on the following search results about '{clean_topic}', "
                            f"pick the most relevant URL and scrape it for deeper content.\n\n"
                            f"Search Results:\n{state['search_results'][:1500]}",
                        )
                    ]
                })
                state["scraped_content"] = extract_message_text(reader_result)
                st.write("✅ Scraping complete.")

                # Step 3: Writer Chain
                st.write("✍️ **Step 3/4:** Writer Chain is drafting the structured report...")
                research_combined = (
                    f"SEARCH RESULTS:\n{state['search_results']}\n\n"
                    f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
                )
                report_result = writer_chain.invoke({
                    "topic": clean_topic,
                    "research": research_combined,
                })
                state["report"] = to_text(report_result)
                st.write("✅ Report drafted.")

                # Step 4: Critic Chain
                st.write("🧪 **Step 4/4:** Critic Chain is reviewing and scoring the report...")
                feedback_result = critic_chain.invoke({
                    "report": state["report"]
                })
                state["feedback"] = to_text(feedback_result)
                st.write("✅ Review complete.")

                elapsed = round(time.time() - start_time, 1)
                state["topic"] = clean_topic
                state["elapsed"] = elapsed
                st.session_state["last_result"] = state

                status.update(
                    label=f"Pipeline finished in {elapsed}s!",
                    state="complete",
                    expanded=False,
                )

            except Exception as e:
                status.update(label="Pipeline encountered an error", state="error", expanded=True)
                st.error(f"**Error:** {to_text(e)}")

                # -----------------------------------------------------------------------------
# Results Dashboard
# -----------------------------------------------------------------------------
if "last_result" in st.session_state:
    res = st.session_state["last_result"]

    report_text = to_text(res.get("report", ""))
    feedback_text = to_text(res.get("feedback", ""))
    search_text = to_text(res.get("search_results", ""))
    scrape_text = to_text(res.get("scraped_content", ""))
    topic_text = to_text(res.get("topic", "research_report"))
    elapsed_val = res.get("elapsed", 0)

    score = extract_score(feedback_text)
    word_count = len(report_text.split())
    urls = extract_urls(f"{search_text}\n{report_text}")

    st.divider()

    # KPI Metric Row
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Critic Score</div>'
            f'<div class="metric-value">{score}</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Execution Time</div>'
            f'<div class="metric-value">{elapsed_val}s</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Report Words</div>'
            f'<div class="metric-value">{word_count}</div></div>',
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">Sources Found</div>'
            f'<div class="metric-value">{len(urls)}</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")

    # Tabbed Output View
    tab_report, tab_critic, tab_search, tab_scrape = st.tabs([
        "📄 Final Report",
        "🧪 Critic Review",
        "🔍 Search Results",
        "🕷️ Scraped Content",
    ])

    with tab_report:
        st.markdown('<div class="report-box">', unsafe_allow_html=True)
        st.markdown(report_text or "_No report generated._")
        st.markdown("</div>", unsafe_allow_html=True)

        st.write("")
        dl_col1, dl_col2 = st.columns([1, 4])
        with dl_col1:
            safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", topic_text)[:40] or "research_report"
            st.download_button(
                label="⬇️ Download Markdown",
                data=report_text,
                file_name=f"{safe_name}_report.md",
                mime="text/markdown",
                use_container_width=True,
            )

    with tab_critic:
        st.info("### Independent Quality Evaluation\n" + (feedback_text or "No feedback generated."))

    with tab_search:
        st.markdown(search_text or "No search results returned.")
        if urls:
            st.markdown("#### Extracted URLs")
            for u in urls:
                st.link_button(u, u)
    with tab_scrape:
        st.markdown(scrape_text or "_No scraped content returned._")