import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from langchain_community.retrievers import TFIDFRetriever

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
api_key = os.environ.get("GOOGLE_API_KEY")

# Configure GenAI SDK
genai.configure(api_key=api_key)
model = genai.GenerativeModel(
    "gemini-2.5-flash",
    generation_config={"temperature": 0.2}
)

# Load knowledge from knowledge.txt
knowledge_path = os.path.join(os.path.dirname(__file__), "knowledge.txt")
if os.path.exists(knowledge_path):
    with open(knowledge_path, "r", encoding="utf-8") as f:
        knowledge_text = f.read()
else:
    knowledge_text = "Classification → Logistic Regression, Random Forest, XGBoost\nRegression → Linear Regression, Ridge, XGBoost\nText → BERT, GPT\nTime Series → ARIMA, LSTM, Prophet"

docs = [doc.strip() for doc in knowledge_text.split("\n\n") if doc.strip()]
retriever = TFIDFRetriever.from_texts(docs)


def stream_rag_response(query: str):
    """RAG-based model recommendation streaming."""
    try:
        retrieved = retriever.invoke(query)
        context = "\n".join([d.page_content for d in retrieved])
        prompt = (
            f"You are an expert ML engineer. Use the RAG context below to recommend the single best ML model.\n\n"
            f"RAG Context:\n{context}\n\n"
            f"User Query: {query}\n\n"
            f"Respond in clean Markdown with these sections:\n"
            f"### Recommended Model\n"
            f"State the model name clearly.\n\n"
            f"### Problem Type\n"
            f"Classification / Regression / NLP / Time Series / etc.\n\n"
            f"### Why This Model\n"
            f"2-3 sentences explaining why, grounded in the RAG context.\n\n"
            f"### Alternatives\n"
            f"2-3 bullet points of alternative models."
        )
        response = model.generate_content(prompt, stream=True)
        for chunk in response:
            if chunk.text:
                yield f"data: {json.dumps({'text': chunk.text})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"


def stream_deep_dive(model_name: str, query: str):
    """After RAG picks a model, Gemini gives deep extra info about it."""
    try:
        prompt = (
            f"The user asked: \"{query}\"\n"
            f"An ML recommendation system recommended: **{model_name}**\n\n"
            f"Now give a comprehensive deep-dive on {model_name} specifically for this use case. Include:\n\n"
            f"### How It Works\n"
            f"Explain the algorithm intuitively in 3-4 sentences.\n\n"
            f"### Key Hyperparameters to Tune\n"
            f"List and briefly explain the most important ones.\n\n"
            f"### Implementation Tips\n"
            f"Practical tips for implementing this model for the user's specific problem.\n\n"
            f"### Sample Python Code\n"
            f"Provide a short, working Python code snippet using scikit-learn or the native library.\n\n"
            f"### Performance Expectations\n"
            f"What accuracy/metric ranges can the user realistically expect?"
        )
        response = model.generate_content(prompt, stream=True)
        for chunk in response:
            if chunk.text:
                yield f"data: {json.dumps({'text': chunk.text})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"


def stream_chat_response(user_message: str, context: str):
    """Gemini chat with context of what model was recommended."""
    try:
        prompt = (
            f"You are an ML assistant. The user was recommended '{context}' as the best model for their problem.\n"
            f"Answer the following follow-up question clearly and concisely. Use Markdown formatting.\n\n"
            f"User: {user_message}"
        )
        response = model.generate_content(prompt, stream=True)
        for chunk in response:
            if chunk.text:
                yield f"data: {json.dumps({'text': chunk.text})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"


def stream_rag_file_response(metadata_str: str):
    """RAG recommendation for uploaded file."""
    query = f"Recommend ML model for this dataset: {metadata_str}"
    yield from stream_rag_response(query)


def get_rag_response(query: str) -> str:
    retrieved = retriever.invoke(query)
    context = "\n".join([d.page_content for d in retrieved])
    prompt = f"RAG Context:\n{context}\n\nQuery: {query}\nRecommend the best ML model."
    response = model.generate_content(prompt)
    return response.text


def get_dataset_recommendation(metadata_str: str) -> str:
    query = f"Recommend ML model for this dataset: {metadata_str}"
    return get_rag_response(query)
