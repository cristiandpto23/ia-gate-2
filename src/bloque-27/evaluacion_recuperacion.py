from datetime import date
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

BLOQUE_DIR = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[2]

VECTORSTORE_DIR = BLOQUE_DIR / "vectorstore"
RESULTADOS_PATH = BLOQUE_DIR / "resultados_evaluacion.txt"

load_dotenv(ROOT / ".env")

K = 3 # cuantos chunks recupera el retriever y cuantos evalua la funcion

# Paso 1. completa con tus 8 a 15 preguntas reales sobre los .md de tu corpus (clínica)
casos_evaluacion = [
    {
        "pregunta": "¿Cón cuánta anticipación debo cancelar o reprogramar una cita?",
        "ids_relevantes": {"citas"},
    },
    {
        "pregunta": "¿Cuánto cuesta hacerse unas carillas de resina y qué beneficios tienen?",
        "ids_relevantes": {"servicios", "pagos_seguros"},
    },
    {
        "pregunta": "Se me rompió un diente, ¿ustedes peuden repararlo con resina?",
        "ids_relevantes": {"servicios"},
    },
    {
        "pregunta": "¿Qué especialidades odontológicas atienden en la clínica?",
        "ids_relevantes": {"servicios"},
    },
    {
        "pregunta": "¿Atienden los sábados o domingos?",
        "ids_relevantes": {"horarios"},
    },
    {
        "pregunta": "¿Dónde queda la clínica y cuál es el horario de atención?",
        "ids_relevantes": {"horarios"},
    },
    {
        "pregunta": "Necesito una hora a las 14:00, ¿puedo agendar?",
        "ids_relevantes": {"horarios"},
    },
    {
        "pregunta": "Soy paciente nuevo, ¿cuánto cuesta la evaluación y cómo puedo reservar?",
        "ids_relevantes": {"citas"},
    },
    {
        "pregunta": "Necesito cambiar mi hora de mañana. ¿Con cuánta anticipación debo avisar?",
        "ids_relevantes": {"citas"},
    },
    {
        "pregunta": "Ya me atendí anteriormente y me derivaron a ortodoncia. ¿Tengo que pagar otra evaluación?",
        "ids_relevantes": {"citas"},
    },
    {
        "pregunta": "¿Puedo pagar con tarjeta de crédito y en cuántas cuotas?",
        "ids_relevantes": {"pagos_seguros"},
    },
    {
        "pregunta": "Trabajo en Mantos Blancos, ¿tengo algún beneficio para atenderme?",
        "ids_relevantes": {"pagos_seguros"},
    },
    {
        "pregunta": "Soy beneficiario de INJUV, ¿tengo descuento en los tratamientos dentales?",
        "ids_relevantes": {"pagos_seguros"},
    },
    {
        "pregunta": "Tengo un dolor de muela insoportable y son las 23:00. ¿Cómo puedo conseguir atención?",
        "ids_relevantes": {"urgencias"},
    },
    {
        "pregunta": "Me hicieron una limpieza dental y ahora tengo sensibilidad. ¿Es normal y qué debo hacer?",
        "ids_relevantes": {"cuidados"},
    },
]

def precision_at_k(ids_recuperados, ids_relevantes):
    """Fracción de los ids recuperados que son relevantes (0.0 si no hay ninguno)."""
    if not ids_recuperados:
        return 0.0
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_recuperados)
    
    
def recall_at_k(ids_recuperados, ids_relevantes):
    """Fracción de los ids relevantes que se recuperaron (None si el caso no tiene ninguno)."""
    if not ids_relevantes:
        return None
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_relevantes)

def promediar(valores):
    """Promedio que ignora los None y evita dividir por cero."""
    validos = [v for v in valores if v is not None]
    return sum(validos) / len(validos) if validos else 0.0

def evaluar_recuperacion(retriever, casos, k=3):
    """Corre cada caso contra el retriever real y promedia precision y recall."""
    resultados = []
    for caso in casos:
        chunks = retriever.invoke(caso["pregunta"])
        ids_recuperados = [c.id for c in chunks][:k]
        p = precision_at_k(ids_recuperados, caso["ids_relevantes"])
        r = recall_at_k(ids_recuperados, caso["ids_relevantes"])
        resultados.append({"pregunta": caso["pregunta"], "precision": p, "recall": r})
        
    precision_promedio = promediar(x["precision"] for x in resultados)
    recall_promedio = promediar(x["recall"] for x in resultados)
    return resultados, precision_promedio, recall_promedio

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
vectorstore = Chroma(
        persist_directory=str(VECTORSTORE_DIR),
        embedding_function=embeddings,
)
retriever = vectorstore.as_retriever(search_kwargs={"k": K})

resultados, precision_promedio, recall_promedio = evaluar_recuperacion(
    retriever, casos_evaluacion, k=K
)

for r in resultados:
    recall_txt = "n/a" if r["recall"] is None else f"{r['recall']:.2f}"
    print(f"{r['precision']:.2f} {recall_txt} {r['pregunta']}")
print(f"\npromedio -> precision: {precision_promedio:.3f} recall: {recall_promedio:.3f}")

# paso 3. guarda el registro base en src/bloque-27/resultados_evaluacion.txt
with open(RESULTADOS_PATH, "w", encoding="utf-8") as archivo:
    archivo.write(f"Fecha: {date.today()}\n")
    archivo.write(f"Configuracion: k={K}, chunk_size=documento_completo, chunk_overlap=0\n")
    for r in resultados:
        recall_txt = "n/a" if r["recall"] is None else f"{r['recall']:.2f}"
        archivo.write(f"{r['precision']:.2f} {recall_txt} {r['pregunta']}\n")
    archivo.write(
        f"\npromedio -> precision: {precision_promedio:.3f} recall: {recall_promedio:.3f}\n"
    )
print(f"Resultados guardados en {RESULTADOS_PATH}")