# 🚀 MultiDoc RAG System

![RAG](https://img.shields.io/badge/Architecture-RAG-purple?style=for-the-badge)
![Hybrid Search](https://img.shields.io/badge/Search-FAISS%20%2B%20BM25-blue?style=for-the-badge)
![Streaming](https://img.shields.io/badge/Response-Streaming-green?style=for-the-badge)

🔗 **Live Demo**: https://multi-doc-rag-system.vercel.app  
🔗 **Backend API**: https://multidoc-rag-system.onrender.com  

---

## 🚀 Tech Stack

![Frontend](https://img.shields.io/badge/Frontend-React%20(Vite)-61DAFB?style=for-the-badge&logo=react)
![Backend](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi)
![VectorDB](https://img.shields.io/badge/Vector%20DB-FAISS-blue?style=for-the-badge)
![Search](https://img.shields.io/badge/Search-BM25-orange?style=for-the-badge)
![AI](https://img.shields.io/badge/AI-Google%20Gemini-4285F4?style=for-the-badge&logo=google)
![Deployment](https://img.shields.io/badge/Frontend-Vercel-black?style=for-the-badge&logo=vercel)
![Deployment](https://img.shields.io/badge/Backend-Render-green?style=for-the-badge)

---

---

## 🧠 Overview

A full-stack **Hybrid Retrieval-Augmented Generation (RAG)** system that enables semantic querying across multiple PDF documents.

Users can:

* 📂 Upload PDFs
* 💬 Ask natural language questions
* 📌 Get context-aware answers with citations

---

## ⚡ Key Features

* 📄 Multi-document PDF ingestion
* 🔍 Hybrid retrieval (**FAISS + BM25**)
* 🧠 Context-grounded answers using Gemini
* 🔄 Query rewriting for conversational context
* ⚡ Real-time streaming responses (SSE)
* 📌 Source attribution (document + page)
* 🌐 Fully deployed (Frontend + Backend)

---





---

## 🔄 End-to-End Flow

1. 📂 **Upload**

   * User uploads PDFs via frontend
   * Files sent to FastAPI backend

2. 📄 **Processing**

   * Extract text using PyMuPDF
   * Split into chunks with overlap

3. 🧠 **Embedding**

   * Convert chunks → vector embeddings (Gemini)

4. 🗂️ **Indexing**

   * Store embeddings in **FAISS**
   * Store tokens in **BM25**

5. 💬 **Query Handling**

   * Rewrite query (if conversational)
   * Perform hybrid retrieval

6. 🔍 **Retrieval**

   * Combine FAISS + BM25 results (RRF)
   * Select top relevant chunks

7. 🤖 **Generation**

   * Inject context into prompt
   * Generate grounded answer

8. ⚡ **Streaming**

   * Send tokens incrementally via SSE

9. 📌 **Output**

   * Display answer + sources (doc + page)

---

## 🛠️ Tech Stack

### Frontend

* ⚛️ React (Vite)
* 🌐 Fetch API (Streaming SSE)

### Backend

* ⚡ FastAPI
* 🚀 Uvicorn

### AI / ML

* 🧠 Google Gemini (LLM + Embeddings)
* 🔎 FAISS (Vector Search)
* 📊 BM25 (Sparse Retrieval)

### Deployment

* 🌍 Frontend → Vercel
* ☁️ Backend → Render

---

## 📂 Project Structure

```
MultiDoc-RAG-System/
│
├── backend/
│   ├── main.py                # FastAPI entry point
│   ├── rag_engine.py          # RAG pipeline + streaming
│   ├── vector_store.py        # FAISS + BM25 hybrid search
│   ├── document_processor.py  # PDF extraction + chunking
│   ├── config.py              # API config
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api.js             # API calls (upload + streaming)
│   │   ├── App.jsx
│   │   └── components/
│   └── package.json
│
└── README.md
```

---

## ⚙️ Local Setup

### Backend

```
cd backend
pip install -r requirements.txt
```

Create `.env`:

```
GOOGLE_API_KEY=your_api_key
```

Run:

```
uvicorn main:app --reload
```

---

### Frontend

```
cd frontend
npm install
npm run dev
```

---

## ⚖️ Design Considerations & Trade-offs

- **In-memory vector store (FAISS)**  
  Optimized for low-latency retrieval during runtime. Data resets on restart; in production, this can be replaced with persistent vector databases like Pinecone or Chroma.

- **API Rate Limits (Gemini Free Tier)**  
  The system includes graceful fallback handling for quota limits. Production systems can scale via paid tiers or request batching.

- **Stateless Deployment**  
  Designed for simplicity and fast deployment. Can be extended with persistent storage and user session management.---


