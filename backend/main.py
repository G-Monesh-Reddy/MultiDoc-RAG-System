from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import json
import uvicorn

from document_processor import extract_text_with_pages, structural_chunking
from vector_store import vector_store
from rag_engine import rag_engine

app = FastAPI(title="Chat with PDF API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
        
    total_chunks = 0
    for file in files:
        if not file.filename.endswith('.pdf'):
            continue
            
        file_bytes = await file.read()
        
        # 1. Extract
        pages_data = await extract_text_with_pages(file_bytes, file.filename)
        
        # 2. Chunk
        chunks = structural_chunking(pages_data, max_chunk_size=1000, overlap_size=200)
        
        # 3. Embed and Store
        vector_store.add_chunks(chunks)
        total_chunks += len(chunks)
        
    return {"message": "Files processed successfully", "chunks_added": total_chunks}

@app.post("/chat")
async def chat(data: dict):
    query = data.get("query")
    history = data.get("history", [])
    
    if not query:
        raise HTTPException(status_code=400, detail="Query is required")
        
    return StreamingResponse(
        rag_engine.generate_streaming_response(query, history),
        media_type="text/event-stream"
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
    
