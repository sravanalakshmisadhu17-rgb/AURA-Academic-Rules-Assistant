# AURA — Academic Understanding & Rules Assistant
**GENesis AI 1.0 Hackathon | RAG Academic Rules Assistant**

AURA is a page-aware Retrieval-Augmented Generation web application for answering questions about KLH Y25 B.Tech. AI & DS academic regulations. It extracts PDF text and tables, chunks content with page metadata, indexes embeddings in ChromaDB, retrieves relevant passages, and asks a local Ollama model to answer strictly from those passages.

## Important source-document requirement
The hackathon handout says the **only knowledge source** must be `KLH_Document.pdf`. The handout PDF is not the regulations PDF. Place the official `KLH_Document.pdf` inside the `data/` folder before indexing. This project intentionally contains no fabricated policy answers.

## Requirements
- Windows 10/11
- Python 3.10 or newer
- Ollama installed and running
- Internet access on first run to download Python packages and the embedding model

## Run on Windows
1. Extract the ZIP.
2. Put the official `KLH_Document.pdf` in `data/`.
3. Install/start Ollama and run `ollama pull gemma4:latest` in PowerShell.
4. Double-click `run_project.bat`.
5. Wait for dependency installation and open `http://127.0.0.1:8000`.
6. Open **Knowledge Base** and click **Index regulations PDF** once.
7. Return to **AI Assistant** and ask a question.

For manual setup:
```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
ollama pull gemma4:latest
python -m uvicorn backend.main:app --reload
```

## API
- `GET /api/status` — runtime, PDF and index status
- `POST /api/ingest` — extracts and indexes the configured regulations PDF
- `POST /api/ask` — retrieves evidence and generates a grounded answer

Example:
```json
{"question":"What is the minimum attendance required?"}
```

## Architecture
PDF + tables → page-aware chunks → Sentence Transformers embeddings → ChromaDB → top-k retrieval → grounded prompt → Ollama → answer + source evidence.

## Evaluation
Use the 10 required questions in `evaluation/test_queries.json`. Check each answer against the official PDF, especially its conditions, exceptions, section name and page number. Do not tune retrieval thresholds to force an answer unsupported by the document.

## Limitations and responsible use
- Scanned/image-only PDFs may require OCR; this build reports when no selectable text is found.
- PDF page numbers are physical PDF page numbers (starting at 1).
- Retrieval thresholds should be evaluated against the official document and test questions.
- The LLM can make mistakes. Always verify the displayed source page.
- No hard-coded answers are used.
