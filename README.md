# 🧠 DocMind RAG Chatbot

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red.svg)](https://streamlit.io/)
[![FAISS](https://img.shields.io/badge/Vector%20DB-FAISS-green.svg)](https://github.com/facebookresearch/faiss)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

DocMind is a local-only semantic document search chatbot. It allows you to search and retrieve text segments directly from your files using high-performance semantic embeddings and local indexing. No APIs, internet connections, or paid services are required!

---

## 🚀 Features

- **Local & Offline**: 100% private. Runs entirely on your CPU/GPU without sending data to third-party services.
- **Multi-Format Uploads**: Support for PDF, DOCX, and TXT files, allowing you to upload and process multiple documents concurrently.
- **Local Chunking & Embedding**: Extract text and perform sliding-window chunking (`chunk_size=500`, `overlap=50` words) and local semantic embedding using SentenceTransformers (`all-MiniLM-L6-v2`).
- **High-Performance Vector DB**: Indexes embeddings in a flat L2 FAISS index running in-memory for instant semantic retrieval.
- **Visual Citations**: Retrieved text segments with document source attribution are displayed in expandable sidebar sections and as chat responses.
- **Sleek Custom Dark UI**: Fully customized GitHub-style dark theme CSS, tailored typography (Inter & JetBrains Mono), and responsive layouts.

---

## 🛠️ Prerequisites

- **Python**: Version 3.9 or higher.
- **Internet Connection (First Run Only)**: To download the sentence-transformers model. Subsequent runs are fully offline.

---

## 📦 Installation & Setup

Follow these steps to set up and run the project locally:

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd "project 2"
   ```

2. **Set up a virtual environment (optional but recommended)**:
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

---

## 🖼️ Screenshots

*(Screenshots will be placed here once the app is running)*

---

## 📄 License

Distributed under the MIT License. See `LICENSE` or check the repository details.
