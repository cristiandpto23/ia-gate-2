"""Indexa y actualiza incrementalmente el corpus Markdown en Chroma."""
import os
import shutil
import sys
from collections import defaultdict
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

PERSIST_DIR = os.path.abspath("vectorstore")
MODELO_EMBEDDINGS = "models/gemini-embedding-001"
ARCHIVOS_CORPUS = [
    "citas.md",
    "cuidados.md",
    "horarios.md",
    "pagos_seguros.md",
    "servicios.md",
    "urgencias.md",
]
CORPUS_DIR = Path("data/knowledge_base")

def generar_ids_por_fuente(chunks) -> list[str]:
    """Genera IDs explícitos y predecibles por archivo (ej. horarios.md_0)."""
    contadores = defaultdict(int)
    ids = []
    for chunk in chunks:
        fuente = chunk.metadata["fuente"]
        ids.append(f"{fuente}_{contadores[fuente]}")
        contadores[fuente] += 1
    return ids

def encontrar_corpus() -> list[tuple[str, str]]:
    """Localiza los archivos Markdown de la clínica y lee su contenido."""
    faltantes = [n for n in ARCHIVOS_CORPUS if not (CORPUS_DIR / n).is_file()]
    if faltantes:
        sys.exit(f"Faltan archivos en '{CORPUS_DIR}': {', '.join(faltantes)}")

    return [
        (nombre, (CORPUS_DIR / nombre).read_text(encoding="utf-8"))
        for nombre in ARCHIVOS_CORPUS
    ]

def indexar_corpus(chunk_size: int = 400, chunk_overlap: int = 60) -> None:
    """Reconstruye el índice vectorial en disco desde cero."""
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("Falta GEMINI_API_KEY en tu archivo .env.")

    documentos = encontrar_corpus()
    textos = [contenido for _, contenido in documentos]
    metadatas = [{"fuente": nombre} for nombre, _ in documentos]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunks = splitter.create_documents(textos, metadatas=metadatas)
    ids = generar_ids_por_fuente(chunks)

    if os.path.isdir(PERSIST_DIR):
        shutil.rmtree(PERSIST_DIR)

    embeddings = GoogleGenerativeAIEmbeddings(model=MODELO_EMBEDDINGS)
    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        ids=ids,
        persist_directory=PERSIST_DIR,
    )

    recargado = Chroma(
        persist_directory=PERSIST_DIR,
        embedding_function=embeddings,
    )
    print(f"Indexados {recargado._collection.count()} chunks en {PERSIST_DIR}")

def actualizar_documento(
    nombre_archivo: str, chunk_size: int = 400, chunk_overlap: int = 60
) -> None:
    """Actualiza un único archivo en vectorstore/ sin reconstruir todo el índice."""
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("Falta GEMINI_API_KEY en tu archivo .env.")

    ruta = CORPUS_DIR / nombre_archivo
    if not ruta.is_file():
        sys.exit(f"No existe '{ruta}' para actualizar.")
    if not os.path.isdir(PERSIST_DIR):
        sys.exit("Primero ejecuta 'python indexar_corpus.py' para crear el índice.")

    contenido = ruta.read_text(encoding="utf-8")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    nuevos_chunks = splitter.create_documents(
        [contenido], metadatas=[{"fuente": nombre_archivo}]
    )
    ids_nuevos = generar_ids_por_fuente(nuevos_chunks)

    embeddings = GoogleGenerativeAIEmbeddings(model=MODELO_EMBEDDINGS)
    vectorstore = Chroma(
        persist_directory=PERSIST_DIR,
        embedding_function=embeddings,
    )

    # Elimina los chunks anteriores de ese archivo y agrega solo los nuevos
    vectorstore.delete(where={"fuente": nombre_archivo})
    vectorstore.add_documents(nuevos_chunks, ids=ids_nuevos)

    print(
        f"Actualizado '{nombre_archivo}' ({len(nuevos_chunks)} chunks). "
        f"Total en índice: {vectorstore._collection.count()} chunks."
    )

if __name__ == "__main__":
    if len(sys.argv) > 1:
        actualizar_documento(sys.argv[1])
    else:
        indexar_corpus()


