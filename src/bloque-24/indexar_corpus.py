import os
import shutil
from dotenv import load_dotenv
from pathlib import Path
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = Path(__file__).resolve().parent

load_dotenv()

# validar clave de API
if not os.environ.get("GEMINI_API_KEY"):
    raise SystemExit("Error: falta GEMINI_API_KEY en tu entorno o archivo .env")

# 1. definir un corpus de al menos 5 documentos técnicos sobre tu proyecto
documentos_corpus = [
    Document(
        page_content=(
            "Mecanismo de reintentos: El cliente de API implementa una"
            " política de reintentos exponencial ante fallas temporales como"
            " errores 429 y 503, duplicando el tiempo de espera hasta un"
            " límite de 60 segundos."
        ),
        metadata={
            "fuente": "manual y resiliencia.md",
            "categoria": "red_y_errores",
        }
    ),
    Document(
        page_content=(
            "Gestión de credenciales: Los fallos de autenticación 401 y 403"
            " cancelan la ejecución inmediatamente sin realizar reintentos,"
            " previniendo bloqueos de seguridad y consumo innecesario de"
            " recursos."
        ),
        metadata={
            "fuente": "politica_seguridad.md",
            "categoria": "autenticacion",
        }
    ),
    Document(
        page_content=(
            "Control y acumulación de costos: Cada invocación al LLM registra"
            " el número exacto de tokens de entrada y salida, calculando el"
            " costo acumulado por sesión mediante variables de entorno y"
            " métricas en tiempo real."
        ),
        metadata={
            "fuente": "control_costos.md",
            "categoria": "presupuesto"
        }
    ),
    Document(
        page_content=(
            "Supervisión humana y herramientas críticas: La acción de emitir un"
            " reembolso económico requiere confirmación interactiva"
            " obligatoria antes de ejecutarse, evitando transferencias no"
            " deseadas o irreversibles."
        ),
        metadata={
            "fuente": "limites_autonomia.md",
            "categoria": "supervision"
        }
    ),
    Document(
        page_content=(
            "Estrategia de fragmentación recursiva: Para indexar documentos en"
            " la base vectorial se utiliza RecursiveCharacterTextSplitter con"
            " solapamiento, garantizando fragmentos temáticamente coherentes y"
            " sin palabras truncadas."
        ),
        metadata={
            "fuente": "arquitectura_rag.md",
            "categoria": "indexacion"
        }
    ),
]

print(f"Total de documentos en el corpus inicial: {len(documentos_corpus)}")

# 2. fragmentación (chunking) justificada
# usamos RecursiveCharacterTextSplitter con chunk_size=200 y chunk_overlap=30

splitter = RecursiveCharacterTextSplitter(
    chunk_size=200,
    chunk_overlap=30,
) 
chunks = splitter.split_documents(documentos_corpus)
print(f"Total de chunks generados tras el split: {len(chunks)}")

# 3. directorio de persistencia local
# directorio_db = "./src/bloque-24/vectorstore"
directorio_db = BASE_DIR / "vectorstore"

# si hay versión previa, aseguramos indexación desde cero
if os.path.exists(directorio_db):
    shutil.rmtree(directorio_db)
    
# 4. generación de embeddings e indexación con persistencia
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

print("\n--- Generando embeddings y persistiendo en Chroma ---")
vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory=directorio_db,
    collection_name="corpus_proyecto",
)
print(f"Indexación completada exitosamente en '{directorio_db}'.")

# 5. comprobación obligatoria: Reconexión sin recalcular embeddings
print("\n--- Verificando reconexión persistente ---")
vector_store_reconectado = Chroma(
    persist_directory=directorio_db,
    embedding_function=embeddings,
    collection_name="corpus_proyecto"
)

cantidad_items = vector_store_reconectado._collection.count()
print(f"Chunks recuperados desde disco sin regenerar: {cantidad_items}")

# 6. prueba rápida de consulta semántica
pregunta = "¿Qué ocurre si se recibe un error de autenticación?"
resultado = vector_store_reconectado.similarity_search(pregunta, k=1)
print("\n--- Prueba de búsqueda de similitud ---")
print("Pregunta:", pregunta)
print("Fragmento recuperado:", resultado[0].page_content)