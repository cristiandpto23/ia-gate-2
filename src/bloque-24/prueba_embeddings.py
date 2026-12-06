import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

# validar clave de API
if not os.environ.get("GEMINI_API_KEY"):
    raise SystemExit("Falta GEMINI_API_KEY en tu archivo .env")

# inicializar modelo de embeddings
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

# generar embedding de prueba
vector = embeddings.embed_query("El cliente reintenta ante un error")

print("Dimensión del vector:", len(vector)) # 3072
print("Primeros 5 valores:", vector[:5])