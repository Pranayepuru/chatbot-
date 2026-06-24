import streamlit as st
import anthropic
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import fitz  # PyMuPDF
import docx  # python-docx
import os
import io
import datetime
import re

# 1. Page Configuration & Theme
st.set_page_config(page_title="DocMind RAG", layout="wide", page_icon="🧠")

# Inject Custom CSS for GitHub Dark style UI
custom_css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* Main Page View Overrides */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #0D1117 !important;
    color: #E6EDF3 !important;
    font-family: 'Inter', sans-serif !important;
}

/* Header View */
[data-testid="stHeader"] {
    background-color: transparent !important;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background-color: #161B22 !important;
    border-right: 1px solid #30363D !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #E6EDF3 !important;
}

/* Custom Scrollbars */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}
::-webkit-scrollbar-track {
    background: #0D1117;
}
::-webkit-scrollbar-thumb {
    background: #30363D;
    border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
    background: #8B949E;
}

/* Header Banner */
.header-banner {
    background-color: #161B22;
    border: 1px solid #30363D;
    border-radius: 8px;
    padding: 1.5rem;
    margin-bottom: 2rem;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
}

.header-title {
    color: #58A6FF;
    font-family: 'Inter', sans-serif;
    font-weight: 700;
    margin: 0;
    font-size: 2.2rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}

.header-subtitle {
    color: #8B949E;
    font-family: 'Inter', sans-serif;
    font-size: 1rem;
    margin-top: 0.5rem;
    margin-bottom: 0;
}

/* Drag-and-drop File Uploader custom styling */
[data-testid="stFileUploader"] {
    border: 2px dashed #58A6FF !important;
    border-radius: 8px !important;
    background-color: #161B22 !important;
    padding: 1rem !important;
    transition: border-color 0.2s ease-in-out;
}

[data-testid="stFileUploader"]:hover {
    border-color: #3FB950 !important;
}

/* Document Upload Items */
.doc-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background-color: #161B22;
    border: 1px solid #30363D;
    padding: 0.6rem 0.8rem;
    border-radius: 6px;
    margin-bottom: 0.5rem;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.15);
}

.doc-name {
    font-size: 0.85rem;
    color: #E6EDF3;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    max-width: 80%;
}

.doc-status {
    color: #3FB950;
    font-size: 1rem;
    font-weight: bold;
}

/* Monospace format for chunk display */
.context-text {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.85rem !important;
    color: #E6EDF3 !important;
    background-color: #0D1117 !important;
    padding: 0.8rem;
    border-radius: 6px;
    border: 1px solid #30363D;
    line-height: 1.4;
    white-space: pre-wrap;
}

/* Chat container and custom speech bubbles */
.chat-container {
    display: flex;
    flex-direction: column;
    gap: 1.2rem;
    padding-bottom: 2rem;
}

.chat-bubble {
    padding: 1.2rem;
    border-radius: 12px;
    width: 100%;
    margin-bottom: 0.8rem;
    box-sizing: border-box;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.15);
}

.user-bubble {
    background-color: #1C2128 !important;
    border-left: 4px solid #58A6FF !important;
    border-top: 1px solid #30363D !important;
    border-right: 1px solid #30363D !important;
    border-bottom: 1px solid #30363D !important;
}

.assistant-bubble {
    background-color: #161B22 !important;
    border-left: 4px solid #3FB950 !important;
    border-top: 1px solid #30363D !important;
    border-right: 1px solid #30363D !important;
    border-bottom: 1px solid #30363D !important;
}

.bubble-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.8rem;
    font-weight: 600;
    color: #8B949E;
    margin-bottom: 0.6rem;
    border-bottom: 1px solid #30363D;
    padding-bottom: 0.4rem;
}

.bubble-body {
    font-size: 0.95rem;
    color: #E6EDF3;
    line-height: 1.6;
}

.timestamp {
    font-size: 0.75rem;
    color: #8B949E;
    font-weight: 400;
}

/* Custom buttons styling */
.stButton>button {
    background-color: #161B22 !important;
    color: #E6EDF3 !important;
    border: 1px solid #30363D !important;
    border-radius: 6px !important;
    font-weight: 500 !important;
    padding: 0.5rem 1rem !important;
    width: 100%;
    transition: all 0.2s ease-in-out !important;
}

.stButton>button:hover {
    background-color: #21262D !important;
    border-color: #58A6FF !important;
    color: #58A6FF !important;
    box-shadow: 0 0 8px rgba(88, 166, 255, 0.2);
}

/* Fix main block layout */
.block-container {
    padding-top: 2rem !important;
    padding-bottom: 6rem !important;
}

/* Style for Chat Input field */
div[data-testid="stChatInput"] {
    background-color: #161B22 !important;
    border: 1px solid #30363D !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3) !important;
}

div[data-testid="stChatInput"]:focus-within {
    border-color: #58A6FF !important;
    box-shadow: 0 0 10px rgba(88, 166, 255, 0.25) !important;
}

div[data-testid="stChatInput"] textarea {
    color: #E6EDF3 !important;
    caret-color: #58A6FF !important;
}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)


# 2. Helper Markdown Parser (for custom HTML bubbles)
def markdown_to_html(text: str) -> str:
    """Converts basic markdown syntaxes into safe, clean HTML representation."""
    # Escape HTML special characters
    html = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    
    # Fenced code blocks: ```lang ... ```
    def replace_code_block(match):
        lang = match.group(1) or ""
        code = match.group(2)
        return (
            f'<pre style="background-color: #0D1117; border: 1px solid #30363D; '
            f'padding: 0.8rem; border-radius: 6px; font-family: \'JetBrains Mono\', monospace; '
            f'overflow-x: auto; color: #E6EDF3; margin-top: 0.5rem; margin-bottom: 0.5rem;">'
            f'<code class="{lang}">{code}</code></pre>'
        )
    html = re.sub(r'```(\w*)\n([\s\S]*?)\n```', replace_code_block, html)
    
    # Inline code: `code`
    html = re.sub(
        r'`([^`\n]+)`',
        r'<code style="font-family: \'JetBrains Mono\', monospace; background-color: #0D1117; '
        r'padding: 0.2rem 0.4rem; border-radius: 3px; color: #E6EDF3; border: 1px solid #30363D;">\1</code>',
        html
    )
    
    # Bold text: **text**
    html = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', html)
    
    # Italic text: *text*
    html = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', html)
    
    # Bullet lists: ^- item or ^* item
    lines = html.split("\n")
    in_list = False
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("- ") or stripped.startswith("* "):
            if not in_list:
                new_lines.append('<ul style="margin-top: 0.3rem; margin-bottom: 0.3rem; padding-left: 1.5rem; color: #E6EDF3;">')
                in_list = True
            content = stripped[2:]
            new_lines.append(f'<li>{content}</li>')
        else:
            if in_list:
                new_lines.append('</ul>')
                in_list = False
            new_lines.append(line)
    if in_list:
        new_lines.append('</ul>')
    
    html = "\n".join(new_lines)
    
    # Retain layout newlines
    html = html.replace("\n", "<br>")
    
    return html


# 3. Document Parsing Core Functions
def extract_text_from_pdf(file_bytes) -> str:
    """Extracts text page by page from raw PDF bytes."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text_list = []
    for page in doc:
        page_text = page.get_text()
        if page_text:
            text_list.append(page_text)
    return "\n".join(text_list)


def extract_text_from_docx(file_bytes) -> str:
    """Extracts text from paragraphs inside DOCX file bytes."""
    doc = docx.Document(io.BytesIO(file_bytes))
    paragraphs = []
    for p in doc.paragraphs:
        if p.text:
            paragraphs.append(p.text)
    return "\n".join(paragraphs)


def extract_text_from_txt(file_bytes) -> str:
    """Decodes plain TXT file bytes into UTF-8 text."""
    return file_bytes.decode("utf-8", errors="ignore")


def chunk_text(text, source_name, chunk_size=500, overlap=50) -> list[dict]:
    """Chunks text into word-based segments using a manual sliding window approach."""
    if not text:
        return []
    words = text.split()
    if not words:
        return []
    
    step = chunk_size - overlap
    if step <= 0:
        step = 1  # Guard against infinite loop if overlap >= chunk_size
        
    chunks = []
    i = 0
    while i < len(words):
        chunk_words = words[i:i + chunk_size]
        chunk_str = " ".join(chunk_words)
        chunks.append({
            "text": chunk_str,
            "source": source_name
        })
        if i + chunk_size >= len(words):
            break
        i += step
        
    return chunks


# 4. Embeddings & FAISS Search Functions
def build_faiss_index(chunks, embedder) -> faiss.IndexFlatL2:
    """Generates L2-normalized SentenceTransformer embeddings and indexes them using a FAISS FlatL2 index."""
    if not chunks:
        return None
    
    texts = [c["text"] for c in chunks]
    # Generate embeddings as float32 numpy arrays
    embeddings = embedder.encode(texts, convert_to_numpy=True).astype('float32')
    
    # L2 normalization to compute cosine similarity using FlatL2
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1e-10, norms)  # Avoid division by zero
    embeddings = embeddings / norms
    
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    return index


def retrieve_chunks(query, embedder, index, chunks, top_k=3) -> list[dict]:
    """Embeds the query, normalizes it, and retrieves the top_k most similar chunks from the FAISS index."""
    if index is None or not chunks or not query.strip():
        return []
    
    query_vector = embedder.encode([query], convert_to_numpy=True).astype('float32')
    
    # L2 normalize query vector
    norm = np.linalg.norm(query_vector, axis=1, keepdims=True)
    norm = np.where(norm == 0, 1e-10, norm)
    query_vector = query_vector / norm
    
    # Perform retrieval
    k = min(top_k, len(chunks))
    if k <= 0:
        return []
        
    distances, indices = index.search(query_vector, k)
    
    retrieved = []
    for idx in indices[0]:
        if 0 <= idx < len(chunks):
            retrieved.append(chunks[idx])
            
    return retrieved


# 5. Answer Generation Function (Claude Integration)
def generate_answer(query, context_chunks, chat_history) -> str:
    """Asks Claude using the prompt template augmented with context and chat history."""
    # Build context string
    context_items = []
    for idx, c in enumerate(context_chunks):
        context_items.append(f"Document Source: {c['source']}\nContent: {c['text']}")
    context_str = "\n\n---\n\n".join(context_items)
    
    system_prompt = "You are a helpful assistant. Answer based only on the provided context."
    
    # Filter and format conversation memory (last 6 messages)
    history_slice = chat_history[-6:]
    api_messages = []
    for msg in history_slice:
        if msg["role"] in ["user", "assistant"]:
            api_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
            
    # Ensure alternating message roles starting with user
    cleaned_messages = []
    expected_role = "user"
    for msg in api_messages:
        if msg["role"] == expected_role:
            cleaned_messages.append(msg)
            expected_role = "assistant" if expected_role == "user" else "user"
            
    # If the first message in the cleaned history is an assistant response, discard it
    if cleaned_messages and cleaned_messages[0]["role"] == "assistant":
        cleaned_messages = cleaned_messages[1:]
        
    # Append the current prompt containing the retrieved context
    current_prompt = (
        f"Using the provided document context, answer the question. "
        f"Answer based only on this context. If the answer cannot be determined "
        f"from the context, explain that you do not have sufficient information.\n\n"
        f"Context:\n{context_str}\n\n"
        f"Question: {query}"
    )
    cleaned_messages.append({
        "role": "user",
        "content": current_prompt
    })
    
    # Initialize Anthropic SDK and send message
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    client = anthropic.Anthropic(api_key=api_key)
    
    response = client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=1024,
        system=system_prompt,
        messages=cleaned_messages
    )
    
    return response.content[0].text


# 6. Session State Initialization
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "faiss_index" not in st.session_state:
    st.session_state.faiss_index = None
if "chunks" not in st.session_state:
    st.session_state.chunks = []
if "retrieved_context" not in st.session_state:
    st.session_state.retrieved_context = []

# Cached Sentence Transformer load to avoid multiple reload overheads
if "embedder" not in st.session_state:
    with st.spinner("Initializing Local Embedding Model... (this may take a moment)"):
        st.session_state.embedder = SentenceTransformer("all-MiniLM-L6-v2")


# 7. Render Sidebar Panel (30% Layout)
st.sidebar.markdown(
    """
    <div style="text-align: center; margin-bottom: 1.5rem;">
        <span style="font-size: 3rem;">🧠</span>
        <h2 style="margin: 0; color: #58A6FF; font-family: 'Inter', sans-serif;">DocMind RAG</h2>
        <p style="margin: 0.2rem 0 0 0; color: #8B949E; font-size: 0.9rem;">Document Knowledge Retrieval</p>
    </div>
    <hr style="border-color: #30363D; margin-bottom: 1.5rem;">
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown("### 📤 Upload Documents")
uploaded_files = st.sidebar.file_uploader(
    "Upload PDF, DOCX, or TXT",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True,
    label_visibility="collapsed"
)

process_btn = st.sidebar.button("Process & Index Documents", use_container_width=True)

if process_btn:
    if not uploaded_files:
        st.sidebar.error("⚠️ Please select at least one document.")
    else:
        all_chunks = []
        with st.spinner("Indexing documents..."):
            for file in uploaded_files:
                file_bytes = file.read()
                file_name = file.name
                
                # Dynamic PDF, DOCX, or TXT extraction
                try:
                    if file_name.endswith(".pdf"):
                        extracted_text = extract_text_from_pdf(file_bytes)
                    elif file_name.endswith(".docx"):
                        extracted_text = extract_text_from_docx(file_bytes)
                    elif file_name.endswith(".txt"):
                        extracted_text = extract_text_from_txt(file_bytes)
                    else:
                        extracted_text = ""
                        
                    if extracted_text.strip():
                        chunks = chunk_text(extracted_text, file_name)
                        all_chunks.extend(chunks)
                except Exception as e:
                    st.sidebar.error(f"Error parsing {file_name}: {str(e)}")
            
            if all_chunks:
                st.session_state.chunks = all_chunks
                # FAISS Index Construction
                index = build_faiss_index(all_chunks, st.session_state.embedder)
                st.session_state.faiss_index = index
                st.toast("Documents successfully indexed!", icon="✅")
            else:
                st.sidebar.error("⚠️ Could not extract text from the selected document(s).")

# Display indexed document list in sidebar
st.sidebar.markdown("### 📁 Documents")
if st.session_state.chunks:
    unique_sources = sorted(list(set(chunk["source"] for chunk in st.session_state.chunks)))
    for src in unique_sources:
        st.sidebar.markdown(
            f'<div class="doc-item">'
            f'<span class="doc-name" title="{src}">{src}</span>'
            f'<span class="doc-status">✓</span>'
            f'</div>',
            unsafe_allow_html=True
        )
else:
    st.sidebar.info("Upload documents above to populate the knowledge base.")

# Display Retrieved Context in sidebar collapsible expanders
st.sidebar.markdown("### 🔍 Retrieved Context")
if st.session_state.retrieved_context:
    for idx, chunk in enumerate(st.session_state.retrieved_context):
        # We display each retrieved chunk as an expander
        with st.sidebar.expander(f"Chunk {idx+1}: {chunk['source']}", expanded=True):
            st.markdown(
                f'<div class="context-text">{chunk["text"]}</div>',
                unsafe_allow_html=True
            )
else:
    st.sidebar.info("Retrieval context snippets will be shown here when a chat message is submitted.")


# 8. Render Main Area (70% Layout)
st.markdown(
    """
    <div class="header-banner">
        <h1 class="header-title">🧠 DocMind RAG</h1>
        <p class="header-subtitle">Chat with your documents using semantic search and Claude AI</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Display Chat History Messages
st.markdown('<div class="chat-container">', unsafe_allow_html=True)
for msg in st.session_state.chat_history:
    role_icon = "👤" if msg["role"] == "user" else "🤖"
    bubble_class = "user-bubble" if msg["role"] == "user" else "assistant-bubble"
    formatted_body = markdown_to_html(msg["content"])
    
    bubble_html = f"""
    <div class="chat-bubble {bubble_class}">
        <div class="bubble-header">
            <span>{role_icon} {msg["role"].capitalize()}</span>
            <span class="timestamp">{msg["time"]}</span>
        </div>
        <div class="bubble-body">{formatted_body}</div>
    </div>
    """
    st.markdown(bubble_html, unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)


# 9. Handle User Chat Submissions
query = st.chat_input("Ask a question about your documents...")

if query:
    if st.session_state.faiss_index is None:
        st.error("⚠️ The knowledge base is empty. Please upload and process documents first.")
    else:
        # Append user message to history
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        st.session_state.chat_history.append({
            "role": "user",
            "content": query,
            "time": current_time
        })
        st.rerun()

# Process new query and generate answer if the last message in history is from 'user'
if st.session_state.chat_history and st.session_state.chat_history[-1]["role"] == "user":
    last_query = st.session_state.chat_history[-1]["content"]
    
    # Retrieve top-3 chunks
    with st.spinner("Searching knowledge base..."):
        retrieved_chunks = retrieve_chunks(
            last_query,
            st.session_state.embedder,
            st.session_state.faiss_index,
            st.session_state.chunks,
            top_k=3
        )
        st.session_state.retrieved_context = retrieved_chunks
        
    # Generate assistant answer via Anthropic SDK
    with st.spinner("Thinking..."):
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            answer = (
                "⚠️ **Error**: Anthropic API Key is not configured. "
                "Please set the `ANTHROPIC_API_KEY` environment variable in your terminal "
                "before running the app."
            )
        else:
            try:
                # Exclude the user's latest query message from the history block when building message payload
                # because we already append it with retrieval context inside generate_answer
                answer = generate_answer(
                    last_query,
                    retrieved_chunks,
                    st.session_state.chat_history[:-1]
                )
            except Exception as e:
                answer = f"⚠️ **Error generating answer**: {str(e)}"
                
    # Append assistant message to history
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": answer,
        "time": current_time
    })
    st.rerun()
