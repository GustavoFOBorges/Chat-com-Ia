import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
import requests

app = FastAPI()

# Permitir requisições do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ou coloque seu domínio específico
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializa embeddings e banco vetorial existente
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
db_path = os.path.join(os.path.dirname(__file__), "models", "chroma_db")
db = Chroma(persist_directory=db_path, embedding_function=embeddings)

def ask_rag(query: str):
    retriever = db.as_retriever(search_kwargs={"k": 3})
    docs = retriever.get_relevant_documents(query)
    context = "\n".join([d.page_content for d in docs])

    prompt = f"""
Você é um assistente especializado nos dados do banco PostgreSQL.
Use o contexto abaixo para responder à pergunta:

Contexto:
{context}

Pergunta: {query}
"""

    response = requests.post(
        "http://localhost:1234/v1/chat/completions",
        headers={"Content-Type": "application/json", "Authorization": "Bearer lm-studio"},
        json={
            "model": "deepseek/deepseek-r1-0528-qwen3-8b",
            "messages": [
                {"role": "system", "content": "Você é um assistente RAG."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
    )

    data = response.json()
    try:
        return data["choices"][0]["message"]["content"]
    except Exception:
        return "Sem resposta válida do LLM"

@app.post("/ask")
async def ask(request: Request):
    data = await request.json()
    question = data.get("question")
    answer = ask_rag(question)
    return JSONResponse({"answer": answer})
