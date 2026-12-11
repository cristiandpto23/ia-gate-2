"""Mide latencia por etapa y consumo real de tokens sobre vectorstore/ (Bloque 28)."""
import json
import time
from contextlib import contextmanager
from datetime import datetime, timezone

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

load_dotenv()

PERSIST_DIR = "vectorstore"
MODELO_EMBEDDINGS = "models/gemini-embedding-001"
MODELO_LLM = "gemini-3.5-flash-lite"
SALIDA_JSONL = "registros_latencia_costo.jsonl"

TARIFA_ENTRADA_1M = 0.30 
TARIFA_SALIDA_1M = 2.50

PROMPT_TEMPLATE = (
    "Responde usando SOLO el contexto de abajo y cita el archivo fuente.\n\n"
    "[CONTEXTO]\n{contexto}\n[/CONTEXTO]\n\n"
    "Pregunta: {pregunta}\nRespuesta:"
)

embeddings = GoogleGenerativeAIEmbeddings(model=MODELO_EMBEDDINGS)
chat_model = ChatGoogleGenerativeAI(model=MODELO_LLM)

@contextmanager
def medir(tiempos, etapa):
    inicio = time.perf_counter()
    yield
    tiempos[etapa] = time.perf_counter() - inicio

def formatear_contexto(chunks):
    bloques = []
    for i, doc in enumerate(chunks, start=1):
        fuente = doc.metadata.get("fuente", "desconocida")
        bloques.append(f"[{i}] (fuente: {fuente})\n{doc.page_content}")
    return "\n\n".join(bloques)

def registrar_consulta(pregunta, k=3):
    tiempos = {}
    with medir(tiempos, "embed_y_busqueda"):
        vectorstore = Chroma(
            persist_directory=PERSIST_DIR,
            embedding_function=embeddings,
        )
        chunks = vectorstore.as_retriever(search_kwargs={"k": k}).invoke(pregunta)

    prompt = PROMPT_TEMPLATE.format(
        contexto=formatear_contexto(chunks),
        pregunta=pregunta,
    )
    with medir(tiempos, "generacion"):
        respuesta = chat_model.invoke(prompt)

    uso = getattr(respuesta, "usage_metadata", None)
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pregunta": pregunta,
        "k": k,
        "tiempos_ms": {e: round(s * 1000, 2) for e, s in tiempos.items()},
        "tiempo_total_ms": round(sum(tiempos.values()) * 1000, 2),
        "tokens": dict(uso) if uso else None,
        "costo_estimado_usd": calcular_costo_usd(uso),
    }

def calcular_costo_usd(uso):
    if not uso:
        return None
    entrada = uso.get("input_tokens", 0) * TARIFA_ENTRADA_1M / 1_000_000
    salida = uso.get("output_tokens", 0) * TARIFA_SALIDA_1M / 1_000_000
    return round(entrada + salida, 8)


def main():
    consultas = [
        ("¿Cuál es el horario de atención regular de la clínica?", 3),
        ("¿Cómo atienden las urgencias dentales y qué costo tienen?", 3),
        ("¿Qué medios de pago y convenios aceptan en la clínica?", 3),
        ("¿Cuál es el horario de atención regular de la clínica?", 6),
    ]

    with open(SALIDA_JSONL, "w", encoding="utf-8") as f:
        for pregunta, k in consultas:
            registro = registrar_consulta(pregunta, k=k)
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
            tokens_in = registro["tokens"]["input_tokens"] if registro["tokens"] else None
            print(
                f"k={k} | input_tokens={tokens_in} | "
                f"embed_y_busqueda={registro['tiempos_ms']['embed_y_busqueda']} ms | "
                f"generacion={registro['tiempos_ms']['generacion']} ms | "
                f"total={registro['tiempo_total_ms']} ms"
            )

    print(f"Registros guardados en {SALIDA_JSONL}")

if __name__ == "__main__":
    main()
