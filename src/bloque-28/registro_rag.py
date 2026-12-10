import time 
import json 
from contextlib import contextmanager 
from datetime import datetime, timezone 
from pathlib import Path 
from dotenv import load_dotenv 
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings 
from langchain_chroma import Chroma

BLOQUE_DIR = Path(__file__).resolve().parent 
ROOT = Path(__file__).resolve().parents[2] 

VECTORSTORE_DIR = BLOQUE_DIR / "vectorstore" 
REGISTROS_PATH = BLOQUE_DIR / "registros_latencia_costo.jsonl" 

load_dotenv(ROOT / ".env")

PROMPT_TEMPLATE = """Responde la pregunta usando SOLO el contexto de abajo. 
    Cita la fuente de cada afirmacion con su numero entre corchetes, como [8]. 
    Si el contexto no alcanza para responder, dilo explicitamente en vez de inventar.
   
Contexto: 
{contexto} 

Pregunta: {pregunta} 

Respuesta:"""

def formatear_contexto(chunks_recuperados): 
    lineas = [] 
    for i, doc in enumerate(chunks_recuperados, start=1): 
        lineas.append(f"[{i}] {doc.page_content}") 
    return "\n\n".join(lineas)

@contextmanager 
def medir(tiempos, etapa): 
    inicio = time.perf_counter() 
    yield 
    tiempos[etapa] = time.perf_counter() - inicio
    
def registrar_consulta(pregunta, persist_directory=VECTORSTORE_DIR, k=3): 
    """Corre una consulta RAG real, midiendo tiempo por etapa y tokens reales de la respuesta del modelo.""" 
    tiempos = {} 
    
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001") 
    chat_model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite") 

    with medir(tiempos, "embed_y_busqueda"): 
        vectorstore = Chroma( 
            persist_directory=str(persist_directory), 
            embedding_function=embeddings, 
        ) 
        retriever = vectorstore.as_retriever(search_kwargs={"k": k}) 
        chunks = retriever.invoke(pregunta) 
        
    contexto = formatear_contexto(chunks) 
    prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta) 
    
    with medir(tiempos, "generacion"): 
        respuesta = chat_model.invoke(prompt) 
        
    registro = { 
        "timestamp": datetime.now(timezone.utc).isoformat(), 
        "pregunta": pregunta, "k": k, 
        "tiempos_ms": {etapa: round(s * 1000, 2) for etapa, s in tiempos.items()}, 
        "tiempo_total_ms": round(sum(tiempos.values()) * 1000, 2), 
        "tokens": dict(respuesta.usage_metadata) if respuesta.usage_metadata else None, 
    } 
    return registro
    

if __name__ == "__main__": 
    # 1. al menos 3 preguntas distintas de tu evaluación del Bloque 27 (con k=3) 
    preguntas = [ 
        "¿Cuánto cuesta hacerse unas carillas de resina y qué beneficios tienen?", 
        "¿Con cuánta anticipación debo cancelar o reprogramar una cita?", 
        "Tengo un dolor de muela insoportable y son las 23:00. ¿Cómo puedo conseguir atención?",
    ] 
    
    for p in preguntas: 
        reg = registrar_consulta(p, k=3) 
        print(json.dumps(reg, indent=2, ensure_ascii=False)) 
        with open(REGISTROS_PATH, "a", encoding="utf-8") as f: 
            f.write(json.dumps(reg, ensure_ascii=False) + "\n") 
            
    # 2. comparación k=3 vs k=6 sobre la misma pregunta 
    pregunta_comp = "¿Qué especialidades odontológicas atienden en la clínica?" 
    for k_val in (3, 6): 
        reg = registrar_consulta(pregunta_comp, k=k_val) 
        print(json.dumps(reg, indent=2, ensure_ascii=False)) 
        with open(REGISTROS_PATH, "a", encoding="utf-8") as f: 
            f.write(json.dumps(reg, ensure_ascii=False) + "\n")
