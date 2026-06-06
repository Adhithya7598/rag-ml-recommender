# ⚡ ML Recommender — RAG + Gemini AI

A real-time ML model recommendation system powered by **TF-IDF RAG** and **Google Gemini AI**.

## ✨ Features

- 📚 **RAG-based Recommendation** — TF-IDF retriever finds the best matching ML model from a knowledge base
- 🤖 **Gemini Deep Dive** — After RAG picks a model, Gemini auto-generates a comprehensive explanation with code
- 💬 **Live Chat** — Ask follow-up questions to Gemini (hyperparameters, tips, comparisons)
- 📁 **File Upload** — Upload CSV, Excel, PDF, or DOCX and get recommendations based on your dataset
- ⚡ **Streaming** — All responses stream in real-time using Server-Sent Events (SSE)

## 🖼️ How It Works

1. User types an ML problem query (or uploads a dataset file)
2. **RAG engine** retrieves relevant context from `knowledge.txt` and streams a model recommendation
3. **Gemini AI** automatically deep-dives into the recommended model — algorithm explanation, hyperparameters, Python code, performance expectations
4. **Chat** unlocks so the user can ask any follow-up questions

## 🗂️ Project Structure

```
rag_ml_recommender/
├── main.py              # FastAPI backend (SSE endpoints)
├── rag_engine.py        # TF-IDF retriever + Gemini streaming functions
├── knowledge.txt        # ML knowledge base for RAG
├── requirements.txt     # Python dependencies
├── .env.example         # Example environment file
└── frontend/
    └── app.html         # Standalone frontend (no build step needed)
```

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/rag_ml_recommender.git
cd rag_ml_recommender
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
pip install pypdf python-docx
```

### 3. Set up your API key
```bash
cp .env.example .env
# Edit .env and add your Google Gemini API key
```

Get a free API key at: https://aistudio.google.com/app/apikey

### 4. Run the backend
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 5. Serve the frontend
```bash
cd frontend
python -m http.server 3000
```

### 6. Open the app
Go to **http://localhost:3000/app.html**

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI + Uvicorn |
| RAG | LangChain TFIDFRetriever |
| AI | Google Gemini 2.5 Flash |
| Streaming | Server-Sent Events (SSE) |
| Frontend | Vanilla HTML/CSS/JS (no framework) |

## 📋 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/recommend/rag` | RAG-based model recommendation (streaming) |
| POST | `/deepdive` | Gemini deep dive on a specific model (streaming) |
| POST | `/chat` | Follow-up chat with Gemini (streaming) |
| POST | `/upload/rag` | Upload file → RAG recommendation (streaming) |

## 🔑 Environment Variables

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```
