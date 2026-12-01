# Marketing Research Agent

A lightweight AI agent that performs marketing research tasks using **Graph RAG** and a **Premium Web App UI**.

## Features
- **Graph RAG**: Expands queries using a Knowledge Graph (NetworkX) before searching.
- **Vector Search**: Uses ChromaDB and `sentence-transformers` for semantic retrieval.
- **Real LLM**: Powered by **Hugging Face Inference API** (`HuggingFaceH4/zephyr-7b-beta`).
- **Premium UI**: Full web application with dark mode, interactive chat, and rich results.
- **FastAPI Backend**: Exposes a `/run-agent` endpoint.

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables**:
   Create a `.env` file with your Hugging Face API Key (optional, defaults to mock if missing):
   ```
   HF_API_KEY=hf_...
   # optional, defaults to HuggingFaceH4/zephyr-7b-beta
   HF_MODEL=HuggingFaceH4/zephyr-7b-beta
   ```

3. **Run the Server**:
   ```bash
   uvicorn app.main:app --reload
   ```

4. **Open the App**:
   Navigate to `http://localhost:8000/` in your browser.

## Usage

**Web Interface**:
- Type your question (e.g., "How to improve SEO?") in the chat box.
- View the AI answer, related concepts, and source documents.

**API Endpoint**: `POST /run-agent`

**Request**:
```json
{
  "query": "How to improve SEO?"
}
```

**Response**:
```json
{
  "answer": "...",
  "related_concepts": ["Keyword Research", "Content Marketing", ...],
  "source_docs": ["..."]
}
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest                         # offline unit + API tests
python scripts/smoke_test.py   # end-to-end check against a running server
```

## Documentation
For a detailed explanation of the architecture, Graph RAG implementation, and evaluation strategy, please see the [Technical Write-up](technical_writeup.md).
