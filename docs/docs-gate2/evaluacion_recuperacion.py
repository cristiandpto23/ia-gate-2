"""Evaluacion de recuperacion (precision@k y recall@k) — Perla del Norte (Bloque 27)."""
from datetime import date
from pathlib import Path
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

VECTORSTORE_DIR = Path(__file__).resolve().parents[2] / "vectorstore"

# 10 casos etiquetados sobre los 6 archivos del corpus + 1 caso fuera de corpus
casos_evaluacion = [
    {
        "pregunta": "¿Cuál es el horario de atención regular y el horario de almuerzo de la clínica?",
        "fuentes_relevantes": {"horarios.md"},
    },
    {
        "pregunta": "¿Dónde está ubicada la clínica Centro Odontológico Perla del Norte?",
        "fuentes_relevantes": {"horarios.md"},
    },
    {
        "pregunta": "¿Qué teléfono o WhatsApp debo usar para agendar una cita normal?",
        "fuentes_relevantes": {"citas.md", "horarios.md"},
    },
    {
        "pregunta": "¿Cuánto cuesta la evaluación odontológica inicial y con cuánta anticipación se cancela una cita?",
        "fuentes_relevantes": {"citas.md"},
    },
    {
        "pregunta": "¿Qué número atiende urgencias dentales y cuándo ir al SAMU 131?",
        "fuentes_relevantes": {"urgencias.md", "horarios.md"},
    },
    {
        "pregunta": "¿Qué cuidados debo seguir después de una extracción dental?",
        "fuentes_relevantes": {"cuidados.md"},
    },
    {
        "pregunta": "¿Qué señales de alerta requieren consultar después de una limpieza dental?",
        "fuentes_relevantes": {"cuidados.md"},
    },
    {
        "pregunta": "¿Qué medios de pago aceptan y cómo funciona el convenio Mantos Blancos?",
        "fuentes_relevantes": {"pagos_seguros.md"},
    },
    {
        "pregunta": "¿Qué porcentaje de descuento tiene el beneficio INJUV y qué especialidades ofrecen?",
        "fuentes_relevantes": {"pagos_seguros.md", "servicios.md"},
    },
    {
        "pregunta": "¿Cuál es el menú de almuerzo del casino cercano a la clínica?",
        "fuentes_relevantes": set(),  # fuera de corpus -> recall "n/a"
    },
]

def precision_at_k(fuentes_recuperadas: list[str], fuentes_relevantes: set[str]) -> float:
    if not fuentes_recuperadas:
        return 0.0
    acertados = [f for f in fuentes_recuperadas if f in fuentes_relevantes]
    return len(acertados) / len(fuentes_recuperadas)

def recall_at_k(fuentes_recuperadas: list[str], fuentes_relevantes: set[str]) -> float | None:
    if not fuentes_relevantes:
        return None
    encontradas = set(fuentes_recuperadas) & fuentes_relevantes
    return len(encontradas) / len(fuentes_relevantes)

def promediar(valores) -> float:
    validos = [v for v in valores if v is not None]
    return sum(validos) / len(validos) if validos else 0.0

def evaluar_recuperacion(retriever, casos, k: int):
    resultados = []
    for caso in casos:
        chunks = retriever.invoke(caso["pregunta"])
        fuentes_recuperadas = [c.metadata.get("fuente", "desconocida") for c in chunks][:k]
        p = precision_at_k(fuentes_recuperadas, caso["fuentes_relevantes"])
        r = recall_at_k(fuentes_recuperadas, caso["fuentes_relevantes"])
        resultados.append(
            {
                "pregunta": caso["pregunta"],
                "precision": p,
                "recall": r,
                "recuperadas": fuentes_recuperadas,
            }
        )
    return (
        resultados,
        promediar(x["precision"] for x in resultados),
        promediar(x["recall"] for x in resultados),
    )

def main():
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vectorstore = Chroma(persist_directory=str(VECTORSTORE_DIR), embedding_function=embeddings)

    total_docs = vectorstore._collection.count()
    if total_docs == 0:
        raise RuntimeError(f"El índice en {VECTORSTORE_DIR} está vacío. Verifica la ruta.")
    print(f"Conectado a {VECTORSTORE_DIR} ({total_docs} chunks)")


    lineas = [
        f"Fecha: {date.today()}",
        f"Vectorstore: {VECTORSTORE_DIR.name}",
        "",
    ]

    for k in (3, 5):
        retriever = vectorstore.as_retriever(search_kwargs={"k": k})
        resultados, p_prom, r_prom = evaluar_recuperacion(retriever, casos_evaluacion, k=k)
        encabezado = f"=== CORRIDA CON k={k} ==="
        print(encabezado)
        lineas.append(encabezado)

        for r in resultados:
            recall_txt = "n/a" if r["recall"] is None else f"{r['recall']:.2f}"
            linea = f"{r['precision']:.2f}  {recall_txt:>4}  {r['pregunta']}"
            print(linea)
            lineas.append(linea)

        resumen = f"promedio k={k} -> precision: {p_prom:.3f}  recall: {r_prom:.3f}\n"
        print(resumen)
        lineas.append(resumen)

    salida = Path(__file__).parent / "resultados_evaluacion.txt"
    salida.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Resultados guardados en {salida}")

if __name__ == "__main__":
    main()
