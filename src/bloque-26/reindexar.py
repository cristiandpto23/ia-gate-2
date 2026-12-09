from pathlib import Path
import shutil
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

DIRECTORIO_VECTORSTORE = Path(__file__).resolve().parent / "vectorstore"

# borrar el índice previo para partir de cero y no duplicar chunks
if DIRECTORIO_VECTORSTORE.exists():
    shutil.rmtree(DIRECTORIO_VECTORSTORE)
    
corpus = [
    ( 
        "El cliente reintenta hasta 3 veces ante un TimeoutError, con espera"
        " creciente." 
    ), 
    ( 
        "Los errores de autenticacion nunca se reintentan: fallan de inmediato"
        " con un ValueError."
    ),
    ( 
        "El costo de cada llamada se calcula a partir de totalTokenCount y la"
        " tarifa vigente por cada 1000 tokens."
    ),
    ( 
        "El agente de la Unidad 2.4 decide por si mismo que herramienta usar,"
        " segun la descripcion de cada una."
    ),
    ( 
        "Las pruebas unitarias del cliente usan mocks, de forma que la suite"
        " completa corre en menos de un segundo."
    ),
]
metadatas = [{"fuente": f"doc{i}.md"} for i in range(len(corpus))]
ids = [f"doc{i}" for i in range(len(corpus))]

splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=30)
chunks = splitter.create_documents(corpus, metadatas=metadatas)

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    ids=ids,
    persist_directory=str(DIRECTORIO_VECTORSTORE)
)
print(
    f"Reindexados {len(chunks)} en chunks en {DIRECTORIO_VECTORSTORE}, ahora con"
    " metadata e ids"
)