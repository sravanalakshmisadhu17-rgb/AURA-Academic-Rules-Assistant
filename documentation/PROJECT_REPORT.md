# AURA — Project report

## Problem
Students may struggle to locate precise attendance, grading, registration and examination rules in a lengthy academic regulations document.

## Proposed solution
AURA is a web-based RAG assistant. It retrieves relevant passages from the official KLH Y25 B.Tech. AI & DS regulations and generates an answer constrained to that evidence. Each answer is accompanied by source section and PDF page metadata.

## Modules
1. PDF ingestion and table extraction
2. Page-aware chunking
3. Semantic embedding generation
4. Persistent ChromaDB indexing
5. Top-k semantic retrieval
6. Evidence-constrained Ollama generation
7. Web chat interface and knowledge-base status page

## Demonstration flow
Place the official PDF in `data/`, launch the application, index the PDF from Knowledge Base, then ask one of the ten test questions. Show the retrieved evidence and page citations. Finally, ask an unsupported question to demonstrate the unavailable response.

## Evaluation alignment
The solution is designed around the handout's evaluation categories: answers to ten test queries, source citations, unseen/out-of-scope questions, portal usability, and code quality/documentation.

## Current dependency
The official `KLH_Document.pdf` must be supplied by the team. The uploaded problem statement identifies it as the exclusive knowledge source but does not contain its regulations. No policy answer has been fabricated in this project.
