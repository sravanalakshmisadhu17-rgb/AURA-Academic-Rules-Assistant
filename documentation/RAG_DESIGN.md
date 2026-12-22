# AURA — One-page RAG design note

## Chunking
The PDF is extracted page by page. Extracted text and table rows are combined while retaining the physical PDF page number and source filename. Text is divided into overlapping chunks (default 1,150 characters with 180-character overlap). A short heading-like line is retained as the section label. This keeps nearby conditions together while preserving page-level traceability. Tables are converted to pipe-separated rows so values and column relationships remain searchable.

## Retrieval
Each chunk is embedded with `sentence-transformers/all-MiniLM-L6-v2` and stored in persistent ChromaDB using cosine distance. At question time, the question is embedded with the same model and the five nearest chunks are retrieved. The API returns section/page metadata with the response. A conservative distance gate returns an unavailable response when the retrieved material is clearly unrelated; it must be validated against the official 10-query set and adjusted only with evidence.

## Prompt design
The retrieved passages are labelled with source, PDF page and section. The prompt explicitly restricts the model to those passages, prohibits outside knowledge and assumptions, and requires an unavailable response if the evidence does not contain the answer. It also asks the model to identify cited sections and pages. No pre-written answers or test-query-specific answer mappings are used.

## Evaluation plan
Run all ten supplied questions and record: factual correctness, completeness of conditions/exceptions, citation accuracy, and refusal quality for unsupported questions. Also test unseen in-scope questions and out-of-scope questions. Review false positives and false negatives before changing chunk size, top-k or the distance threshold.
