import os 
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv

# 1. instanciar el modelo de embeddings
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

# 2. instanciar chroma persistiendo en una carpeta local
vector_store = Chroma(
    collection_name="ejemplo_rag",
    embedding_function=embeddings,
    persist_directory="./chroma_db",
)

# 3. guardar un fragmento de texto (chunk) en el vector store
vector_store.add_texts([
    "El cliente realiza hasta tres reintentos en caso de error de red."
])
print("Chunk guardado exitosamente en Chroma.")

# 4. probar una búsqueda por similitud semántica
consulta = "¿Cuántas veces reintenta la app si falla la conexión?"
resultados = vector_store.similarity_search(consulta, k=1)

print("\n--- Resultado de la búsqueda semántica ---")
print("Pregunta:", consulta)
print("Fragmento recuperado:", resultados[0].page_content)