from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

ROOT = Path(__file__).resolve().parents[2]

load_dotenv(ROOT / ".env")

CORPUS_DIR = ROOT / "data" / "knowledge_base"
VECTORSTORE_DIR = ROOT / "vectorstore"

archivos = sorted(CORPUS_DIR.glob("*.md"))
if not archivos: 
    raise SystemExit(f"No se encontraron archivos .md en {CORPUS_DIR}")

documentos = [
    Document(
        page_content=archivo.read_text(encoding="utf-8"),
        metadata={"source": archivo.name},
    )
    for archivo in archivos
]
ids = [archivo.stem for archivo in archivos]

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
vectorstore = Chroma.from_documents(
    documents=documentos,
    ids=ids,
    embedding=embeddings,
    persist_directory=str(VECTORSTORE_DIR),
)

print("Cantidad indexada:", vectorstore._collection.count())
print("IDs en el índice:", vectorstore.get()["ids"])