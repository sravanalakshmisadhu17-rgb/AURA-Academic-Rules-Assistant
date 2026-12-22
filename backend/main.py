from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from backend.config import ROOT, PDF_PATH, OLLAMA_URL, OLLAMA_MODEL
from backend.rag_engine import RAGEngine
import requests

app = FastAPI(title="AURA | Academic Understanding & Rules Assistant", version="1.0.0")
engine = None

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1200)

@app.on_event("startup")
def startup():
    global engine
    engine = RAGEngine()

@app.get("/api/status")
def status():
    indexed = engine.collection.count() if engine else 0
    return {"status": "online", "indexed_chunks": indexed,
            "pdf_present": PDF_PATH.exists(), "model": OLLAMA_MODEL}

@app.post("/api/ingest")
def ingest():
    try:
        result = engine.ingest(PDF_PATH)
        return {"ok": True, **result}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/api/ask")
def ask(payload: AskRequest):
    try:
        return engine.ask(payload.question.strip())
    except requests.RequestException:
        raise HTTPException(status_code=503, detail=f"Cannot reach Ollama at {OLLAMA_URL}. Start Ollama and pull {OLLAMA_MODEL}.")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

app.mount("/", StaticFiles(directory=str(ROOT / "frontend"), html=True), name="frontend")
