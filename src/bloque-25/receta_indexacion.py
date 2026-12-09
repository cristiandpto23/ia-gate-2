from pathlib import Path
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

# ruta local dentro de la carpeta del script
DIRECTORIO_DB = str(Path(__file__).resolve().parent / "vectorstore")

def indexar_corpus(corpus, persist_directory, chunk_size=200, chunk_overlap=30):
    """Parte, calcula embeddings y persiste un corpus. Devuelve el vector store."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )
    chunks = splitter.create_documents(corpus)
    
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory,
    )
    print(f"Indexados {len(chunks)} chunks en {persist_directory}")
    return vectorstore

def cargar_vectorstore(persist_directory):
    """Reconecta a un vector store ya indexado, sin recalcular nada."""
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    return Chroma(
        persist_directory=persist_directory, embedding_function=embeddings
    )
    
    
if __name__ == "__main__":
    # 1. corpus inicial de ejemplo
    corpus = [
        (
            "El cliente reintenta hasta 3 veces ante un TimeoutError, con espera"
            " creciente."
        ),
        (
            "El costo de cada llamada se calcula a partir de totalTokenCount."
        ),
        (
            "Las pruebas unitarias del cliente usan mocks y corren en menos de"
            " un segundo."
        ),
    ]
    
    # indexar desde cero
    indexar_corpus(corpus, DIRECTORIO_DB)
    
    # 2. reconectar sin recalcular embeddings
    vectorstore = cargar_vectorstore(DIRECTORIO_DB)
    print(f"Total inicial en disco: {vectorstore._collection.count()}")
    
    # 3. actualización incremental con IDs explícitos (sin reindexar todo)
    splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=30)
    nuevos_chunks = splitter.create_documents([
        "Los errores 401 y 403 cancelan la ejecución de inmediato sin reintentos."
    ])
    ids_nuevos = [f"doc_nuevo_{i}" for i in range(len(nuevos_chunks))]
    
    vectorstore.add_documents(nuevos_chunks, ids=ids_nuevos)
    print(
        f"Agregados {len(nuevos_chunks)} chunks nuevos, sin recalcular los"
        " existentes"
    )
    print(
        f"Total tras actualización incremental: {vectorstore._collection.count()}"
    )
    
    # 4. borrado puntual por ID (sin tocar el resto del índice)
    vectorstore.delete(ids=["doc_nuevo_0"])
    print(
        "Total tras borrar 'doc_nuevo_0' por ID:"
        f"{vectorstore._collection.count()}"
    )