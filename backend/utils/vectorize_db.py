import os
import psycopg2
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Conexão PostgreSQL
conn = psycopg2.connect(
    dbname="meubanco",
    user="postgres",
    password="postgres",
    host="localhost",
    port=5432
)
cursor = conn.cursor()

# Seleciona os textos da tabela
cursor.execute("SELECT id, nome, aniversario, idade FROM pessoas")
rows = cursor.fetchall()
cursor.close()
conn.close()

# Prepara os textos
texts = [f"Nome: {row[1]}, Aniversário: {row[2]}, Idade: {row[3]}" for row in rows]

# Cria chunks (opcional, mas recomendado)
splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=50)
documents = splitter.create_documents(texts)

# Inicializa embeddings
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Cria e persiste o banco vetorial
persist_dir = os.path.join(os.path.dirname(__file__), "..", "models", "chroma_db")
os.makedirs(persist_dir, exist_ok=True)

db = Chroma.from_documents(
    documents,
    embedding=embeddings,
    persist_directory=persist_dir
)
db.persist()

print("✅ Banco vetorial criado com sucesso!")
