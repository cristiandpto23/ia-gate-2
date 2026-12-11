"""Indexa el corpus Markdown del Centro Odontológico Perla del Norte en Chroma."""
import os
import shutil
import sys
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
    ids = [
        f"{chunk.metadata['fuente']}_{i}"
        for i, chunk in enumerate(chunks)
    ]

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
    total = recargado._collection.count()
    print(f"Indexados {total} chunks en {PERSIST_DIR}")

if __name__ == "__main__":
    indexar_corpus()
