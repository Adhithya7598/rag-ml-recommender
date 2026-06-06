from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import pandas as pd
import io
import asyncio

from pypdf import PdfReader
from docx import Document

from rag_engine import (
    stream_rag_response,
    stream_deep_dive,
    stream_chat_response,
    stream_rag_file_response,
    get_dataset_recommendation
)

app = FastAPI(title="RAG ML Recommender")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Query(BaseModel):
    query: str

class ChatRequest(BaseModel):
    message: str
    context: str = ""

class DeepDiveRequest(BaseModel):
    model_config = {"protected_namespaces": ()}
    model_name: str
    query: str

# ── RAG Recommendation ──────────────────────────────────────────────────────
@app.post("/recommend/rag")
async def recommend_rag(q: Query):
    return StreamingResponse(
        stream_rag_response(q.query),
        media_type="text/event-stream"
    )

# ── Deep Dive (Gemini extra info after RAG picks model) ──────────────────────
@app.post("/deepdive")
async def deep_dive(req: DeepDiveRequest):
    return StreamingResponse(
        stream_deep_dive(req.model_name, req.query),
        media_type="text/event-stream"
    )

# ── Chat endpoint ────────────────────────────────────────────────────────────
@app.post("/chat")
async def chat(req: ChatRequest):
    return StreamingResponse(
        stream_chat_response(req.message, req.context),
        media_type="text/event-stream"
    )

# ── File Upload → RAG Recommendation ────────────────────────────────────────
async def extract_metadata(file: UploadFile) -> str:
    filename = file.filename.lower()
    content = await file.read()
    file_io = io.BytesIO(content)
    metadata_str = ""
    if filename.endswith(('.csv', '.parquet', '.xlsx', '.xls')):
        try:
            if filename.endswith('.csv'):
                df = pd.read_csv(file_io)
            elif filename.endswith('.parquet'):
                df = pd.read_parquet(file_io)
            else:
                df = pd.read_excel(file_io)
            metadata_str = (
                f"Tabular Data | Rows: {len(df)} | Cols: {len(df.columns)} | "
                f"Columns: {list(df.columns)[:10]} | "
                f"Types: {df.dtypes.astype(str).to_dict()}"
            )
        except Exception as e:
            metadata_str = f"Tabular File: {file.filename}. Error: {str(e)}"
    elif filename.endswith('.pdf'):
        try:
            reader = PdfReader(file_io)
            text = "".join([p.extract_text() or "" for p in reader.pages[:3]])
            metadata_str = f"PDF Document | Content: {text[:500]}"
        except Exception as e:
            metadata_str = f"PDF: {file.filename}. Error: {str(e)}"
    elif filename.endswith('.docx'):
        try:
            doc = Document(file_io)
            text = "\n".join([p.text for p in doc.paragraphs[:10]])
            metadata_str = f"Word Document | Content: {text[:500]}"
        except Exception as e:
            metadata_str = f"Word Document: {file.filename}. Error: {str(e)}"
    else:
        try:
            text = content.decode('utf-8')[:500]
            metadata_str = f"Text File | Content: {text}"
        except Exception:
            metadata_str = f"Binary File | Name: {file.filename} | Size: {len(content)} bytes"
    return metadata_str

@app.post("/upload/rag")
async def upload_rag(file: UploadFile = File(...)):
    metadata_str = await extract_metadata(file)
    return StreamingResponse(
        stream_rag_file_response(metadata_str),
        media_type="text/event-stream"
    )

# ── Legacy fallback ──────────────────────────────────────────────────────────
@app.post("/recommend")
async def recommend(q: Query):
    result = await asyncio.to_thread(get_dataset_recommendation, q.query)
    return {"result": result}
