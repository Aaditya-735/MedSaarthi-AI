# MedSaarthi AI

MedSaarthi AI is an AI-powered healthcare assistant that helps users understand medical information, analyze medical reports, ask health-related questions, search medical topics, and receive emergency health guidance.

## Live Demo

Frontend:
https://medsaarthi-ai-frontend.onrender.com

Backend:
https://medsaarthi-ai-backend.onrender.com

## Features

- Medical Report Analysis
  - Upload a medical report
  - AI analyzes the report
  - Generates an easy-to-understand summary

- AI Health Assistant
  - Ask health-related questions
  - Receive AI-powered explanations

- Medical Search
  - Search for medical topics
  - Get AI-generated medical information

- Emergency Health Guidance
  - Describe symptoms
  - Detect potentially serious symptoms
  - Provides immediate safety guidance

## Tech Stack

### Frontend
- React.js
- Vite
- JavaScript
- Axios
- CSS

### Backend
- Python
- FastAPI
- Uvicorn
- Pydantic

### AI
- Google Gemini API

### Deployment
- Render
- GitHub

## Architecture

```text
User
  |
  v
React + Vite Frontend
  |
  | HTTP / REST API
  v
FastAPI Backend
  |
  +---- Report Analysis
  |
  +---- AI Chat
  |
  +---- Medical Search
  |
  +---- Emergency Guidance
  |
  v
Google Gemini API
```

## How the RAG pipeline works

1. The user message is tokenized and scored against a curated knowledge base
   (`backend/data/medical_knowledge.json`, WHO and CDC sources) with a
   **BM25 retriever implemented from scratch** (`app/rag/retriever.py`).
2. The top 4 passages are inserted into the prompt as grounding context, with
   rules telling the model not to go beyond them.
3. After generation, the **backend appends the source list itself** from the
   retrieved metadata, so the model can never invent a citation or URL.

BM25 was chosen over a vector database to keep deployment on Render's free
tier simple. On the 15-query evaluation set it reaches **93.3% top-1 accuracy
and 100% top-4 recall**.

## Safety design

- A rule-based detector (`app/ai/safety.py`) flags emergency phrases before the
  model is called. It matches broadly on purpose: a false alarm only shows an
  extra banner, while a missed emergency is far worse.
- When a message is flagged, the backend **prepends a fixed emergency banner**
  to the reply instead of relying on the model to include it.
- The assistant never diagnoses or prescribes, and every reply ends with a
  disclaimer.

## Testing and evaluation

```bash
cd backend
pip install -r requirements.txt pytest
python -m pytest          # 38 tests, Gemini is mocked, no API key needed
```

- `tests/` covers the safety detector, the BM25 retriever (including a
  retrieval-quality regression test), request validation, chat, follow-ups,
  session isolation, and report upload (bad type, oversize, scanned PDF).
- `evaluation/` contains 80 labelled cases across chat, RAG, emergency, report
  and search. Run for example `python -m evaluation.evaluate_rag`.

## Known limitations and next steps

- Conversation and report memory live in process memory, so they reset on
  restart and do not scale across multiple workers. Next step: Redis.
- The knowledge base has 7 documents and no chunking. Next steps: a larger
  corpus, chunking, and hybrid BM25 + embedding retrieval.
- Scanned PDFs are rejected with a clear message; OCR for them is not added yet.
- There is no authentication or rate limiting on the API.
