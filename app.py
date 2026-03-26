import os
import time
import streamlit as st
from dotenv import load_dotenv

from rag.ingestor import load_documents, chunk_documents
from rag.embedder import build_vectorstore, load_vectorstore, vectorstore_exists
from rag.chain import build_chain, get_llm
from langchain.prompts import PromptTemplate

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Context AI",
    page_icon="📄",
    layout="wide"
)

# ── Custom CSS — makes it look less "default Streamlit" ──────────────────────
st.markdown("""
<style>
    /* Tighten up the header */
    .block-container { padding-top: 2rem; }

    /* Source citation pills */
    .source-pill {
        display: inline-block;
        background: #f0f2f6;
        border-radius: 12px;
        padding: 2px 10px;
        font-size: 0.75rem;
        color: #555;
        margin: 2px;
    }

    /* Welcome card */
    .welcome-card {
        background: #f8f9fa;
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
        margin: 2rem auto;
        max-width: 600px;
    }
</style>
""", unsafe_allow_html=True)


# ── Sidebar — document ingestion ──────────────────────────────────────────────
with st.sidebar:
    st.header("📁 Your Documents")
    st.divider()

    uploaded_files = st.file_uploader(
        "Upload PDFs or Word docs",
        accept_multiple_files=True,
        type=["pdf", "docx"],
        help="You can upload multiple files at once"
    )

    url_input = st.text_area(
        "Or paste website URLs",
        placeholder="https://example.com\nhttps://another-site.com",
        help="One URL per line"
    )

    if st.button("⚡ Ingest Documents", use_container_width=True, type="primary"):
        sources = []

        for f in uploaded_files:
            save_path = os.path.join("data", f.name)
            with open(save_path, "wb") as out:
                out.write(f.read())
            sources.append(save_path)

        if url_input.strip():
            urls = [u.strip() for u in url_input.splitlines() if u.strip()]
            sources.extend(urls)

        if not sources:
            st.warning("Please upload a file or enter a URL first.")
        else:
            with st.spinner("Reading and indexing..."):
                try:
                    docs = load_documents(sources)
                    chunks = chunk_documents(docs)
                    build_vectorstore(chunks)
                    time.sleep(1)
                    st.success(f"✅ Indexed {len(chunks)} chunks from {len(sources)} source(s).")
                    if "chain" in st.session_state:
                        del st.session_state["chain"]
                except Exception as e:
                    st.error(f"Error: {e}")

    st.divider()

    if vectorstore_exists():
        st.success(" Documents ready")
    else:
        st.info(" No documents indexed yet")

    if st.button(" Clear All Documents", use_container_width=True):
        import shutil
        if os.path.exists("./vectorstore"):
            shutil.rmtree("./vectorstore")
        for key in ["chain", "messages"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()


# ── Load chain ────────────────────────────────────────────────────────────────
if "chain" not in st.session_state:
    if vectorstore_exists():
        with st.spinner("Loading documents..."):
            db = load_vectorstore()
            st.session_state["chain"] = build_chain(db)
        st.rerun()

if "messages" not in st.session_state:
    st.session_state["messages"] = []


# ── Welcome screen (shown when no documents are loaded yet) ───────────────────
def show_welcome():
    st.markdown("""
    <div class="welcome-card">
        <h2> Welcome to Context AI</h2>
        <p style="color: #666; font-size: 1.05rem;">
            Your private AI assistant for documents and websites.<br>
            Upload a file or paste a URL to get started.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Three example use-case cards side by side
    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("📑 **Contracts & Legal**\n\nAsk about clauses, terms, and obligations without reading every page.")

    with col2:
        st.info("🔬 **Research Papers**\n\nSummarise findings across multiple papers and ask follow-up questions.")

    with col3:
        st.info("🏢 **Company Docs**\n\nQuery your SOPs, handbooks, or website content instantly.")

    st.markdown("---")
    st.markdown(
        "<p style='text-align:center; color:#999;'>← Upload a document in the sidebar to begin</p>",
        unsafe_allow_html=True
    )


# ── Helper: format source citations ──────────────────────────────────────────
def format_sources(source_docs: list) -> list[dict]:
    """
    Extract unique sources with their relevant snippet.
    Returns a list of dicts with 'label' and 'snippet'.
    """
    seen = set()
    sources = []

    for doc in source_docs:
        src = doc.metadata.get("source", "Unknown source")
        page = doc.metadata.get("page")
        label = os.path.basename(src) if not src.startswith("http") else src
        if page is not None:
            label += f"  •  page {page + 1}"

        if label not in seen:
            seen.add(label)
            # Take the first 300 chars of the chunk as the preview snippet
            snippet = doc.page_content[:300].strip().replace("\n", " ")
            if len(doc.page_content) > 300:
                snippet += "..."
            sources.append({"label": label, "snippet": snippet})

    return sources


# ── Helper: stream the answer ─────────────────────────────────────────────────
PROMPT_TEMPLATE = """You are a helpful assistant that answers questions
based strictly on the provided context. Do not use any outside knowledge.

If the answer is not contained in the context, respond with:
"I couldn't find that information in the provided documents."

Context:
{context}

Question: {question}

Answer:"""


def stream_answer(query: str, chain) -> tuple[str, list]:
    """
    Runs the retrieval step to get relevant chunks, then streams
    the LLM response word by word using Streamlit's st.write_stream.

    Returns the full answer string and the source documents.
    """
    # Step 1: retrieve the relevant chunks (no LLM yet)
    retriever = chain.retriever
    source_docs = retriever.invoke(query)

    # Step 2: build the context string from the chunks
    context = "\n\n".join([doc.page_content for doc in source_docs])

    # Step 3: format the prompt
    prompt = PROMPT_TEMPLATE.format(context=context, question=query)

    # Step 4: stream the LLM response
    # get_llm() returns the configured LLM (openai/anthropic/ollama)
    from rag.chain import get_llm
    llm = get_llm()

    # This is a generator — it yields chunks of text as they arrive
    def token_generator():
        full_response = ""
        for chunk in llm.stream(prompt):
            # chunk.content is the new token(s) from the LLM
            token = chunk.content
            full_response += token
            yield token
        # Store the full response so we can save it to history
        st.session_state["_last_response"] = full_response

    # st.write_stream renders each yielded token live in the UI
    st.write_stream(token_generator())

    full_answer = st.session_state.pop("_last_response", "")
    return full_answer, source_docs


# ── Main chat interface ───────────────────────────────────────────────────────
st.title("📄 Context AI")
st.caption("Ask questions about your documents and websites. Answers are sourced directly from your files.")

# Show welcome screen if nothing is loaded
if not vectorstore_exists():
    show_welcome()
else:
    # Render chat history
    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

            # Re-render sources for previous assistant messages
            if msg["role"] == "assistant" and msg.get("sources"):
                with st.expander(f"📎 {len(msg['sources'])} source(s) used"):
                    for src in msg["sources"]:
                        st.markdown(
                            f'<span class="source-pill">📄 {src["label"]}</span>',
                            unsafe_allow_html=True
                        )
                        st.caption(f'*"{src["snippet"]}"*')
                        st.divider()

    # New message input
    if query := st.chat_input("Ask a question about your documents..."):

        # Show user message
        st.session_state["messages"].append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)

        # Stream assistant response
        with st.chat_message("assistant"):
            try:
                answer, source_docs = stream_answer(query, st.session_state["chain"])
                sources = format_sources(source_docs)

                # Show sources below the streamed answer
                if sources:
                    with st.expander(f"📎 {len(sources)} source(s) used"):
                        for src in sources:
                            st.markdown(
                                f'<span class="source-pill">📄 {src["label"]}</span>',
                                unsafe_allow_html=True
                            )
                            st.caption(f'*"{src["snippet"]}"*')
                            st.divider()

                # Save to history
                st.session_state["messages"].append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as e:
                st.error(f"Something went wrong: {str(e)}")