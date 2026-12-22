import uuid
import requests
import chromadb
from sentence_transformers import SentenceTransformer
from backend.config import VECTOR_DIR, COLLECTION_NAME, EMBEDDING_MODEL, OLLAMA_URL, OLLAMA_MODEL, TOP_K
from backend.document_loader import load_pdf, chunk_pages

class RAGEngine:
    def __init__(self):
        VECTOR_DIR.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(VECTOR_DIR))
        self.embedder = SentenceTransformer(EMBEDDING_MODEL)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
        )

    def ingest(self, pdf_path):
        pages = load_pdf(pdf_path)
        chunks = chunk_pages(pages)
        # Replace the collection contents so re-ingestion never leaves stale chunks.
        try:
            self.client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
        )
        texts = [c["text"] for c in chunks]
        vectors = self.embedder.encode(texts, normalize_embeddings=True).tolist()
        self.collection.add(
            ids=[str(uuid.uuid4()) for _ in chunks],
            documents=texts,
            embeddings=vectors,
            metadatas=[{"page": c["page"], "section": c["section"], "source": c["source"]} for c in chunks]
        )
        return {"pages_read": len(pages), "chunks_indexed": len(chunks), "source": pdf_path.name}

    def ask(self, question):
        if self.collection.count() == 0:
            return {
                "answer": "The regulations document has not been indexed yet. Add KLH_Document.pdf to the data folder and run document ingestion.",
                "sources": [], "grounded": False
            }
        query_vector = self.embedder.encode([question], normalize_embeddings=True).tolist()
        result = self.collection.query(
            query_embeddings=query_vector, n_results=min(TOP_K, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )
        docs = result["documents"][0]
        metas = result["metadatas"][0]
        distances = result["distances"][0]
        sources = [
            {"section": m.get("section", "Academic Regulations"),
             "page": m.get("page"), "source": m.get("source"),
             "relevance": round(1 - float(d), 3)}
            for m, d in zip(metas, distances)
        ]
        # A conservative relevance gate avoids asking the LLM to invent an answer
        # when retrieval is clearly unrelated. Tune only after evaluation.
        if not distances or min(distances) > 0.58:
            return {"answer": "This information is not available in the indexed academic regulations document.", "sources": [], "grounded": False}

        context = "\n\n".join(
            f"[Source {i+1} | PDF page {m.get('page')} | Section: {m.get('section')}]\n{doc}"
            for i, (doc, m) in enumerate(zip(docs, metas))
        )
        prompt = f"""You are the KLH Academic Rules Assistant.
Answer the student's question using ONLY the supplied retrieved context.
Do not use outside knowledge, assumptions, or invented policy details.
If the context does not clearly contain the answer, say:
"This information is not available in the academic regulations document."
Be precise. Explain conditions and exceptions when present.
Do not infer a rule from a similar rule.
At the end, cite the section and PDF page(s) used, using the source labels.

RETRIEVED CONTEXT:
{context}

STUDENT QUESTION:
{question}

GROUNDED ANSWER:"""
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=120
        )
        response.raise_for_status()
        answer = response.json().get("response", "").strip()
        return {"answer": answer or "The model returned an empty response. Please try again.",
                "sources": sources, "grounded": bool(answer)}
