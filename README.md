# 🧠 DocMind RAG Chatbot

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red.svg)](https://streamlit.io/)
[![Anthropic Claude](https://img.shields.io/badge/LLM-Claude%203%20Haiku-orange.svg)](https://www.anthropic.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

DocMind is a local Retrieval-Augmented Generation (RAG) chatbot that lets you chat with your documents using semantic search and Claude AI.

---

## 🚀 Features

- **Multi-Format Uploads**: Support for PDF, DOCX, and TXT files, allowing you to upload and process multiple documents concurrently.
- **Local Chunking & Embedding**: Extract text and perform sliding-window chunking (`chunk_size=500`, `overlap=50` words) and local semantic embedding using SentenceTransformers (`all-MiniLM-L6-v2`).
- **High-Performance Vector DB**: Offload embeddings to a flat L2 FAISS index running in-memory for instant semantic retrieval.
- **Claude AI Integration**: High-quality conversational answers utilizing Anthropic's `claude-3-haiku-20240307` model.
- **Visual Citations**: Retrieved text segments with document source attribution are displayed in expandable sidebar sections.
- **Sleek Custom Dark UI**: Fully customized GitHub-style dark theme CSS, tailored typography (Inter & JetBrains Mono), responsive layouts, and distinct user vs. assistant chat bubbles.
- **Conversational Memory**: Retains the last 6 messages of chat history to provide contextual follow-up capabilities.

---

## 🛠️ Prerequisites

- **Python**: Version 3.9 or higher.
- **Anthropic API Key**: An active API key from Anthropic to query Claude.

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

4. **Configure your Anthropic API Key**:
   Create a `.env` file or export the environment variable:
   ```bash
   # Linux/macOS
   export ANTHROPIC_API_KEY="your-api-key-here"

   # Windows (Command Prompt)
   set ANTHROPIC_API_KEY="your-api-key-here"

   # Windows (PowerShell)
   $env:ANTHROPIC_API_KEY="your-api-key-here"
   ```

5. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

---

## 🔧 Configuration

The application automatically reads the `ANTHROPIC_API_KEY` from the environment:
```python
import os
api_key = os.environ.get("ANTHROPIC_API_KEY")
```

---

## 🖼️ Screenshots

*(Screenshots will be placed here once the app is running)*

---

## 📄 License

Distributed under the MIT License. See `LICENSE` or check the repository details.
