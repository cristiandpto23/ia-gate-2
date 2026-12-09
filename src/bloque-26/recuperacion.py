from pathlib import Path
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

DIRECTORIO_VECTORSTORE = str(Path(__file__).resolve().parent / "vectorstore")

PROMPT_TEMPLATE = """Responde la pregunta usando SOLO el contexto de abajo. 
    Cita la fuente de cada afirmación con su número entre corchetes, como [5].
    Si el contexto no alcanza para responder, dilo explícitamente en vez de inventar.
    
    Contexto:
    {contexto}
    
    Pregunta: {pregunta}
    
    Respuesta: 
    """
    
def formatear_contexto(chunks_recuperados):
    """Arma un bloque de contexto numerado para el prompt, y un mapa
    
    numero -> fuente para reconstruir la cita después.
    """
    lineas = []
    citas = {}
    for i, doc in enumerate(chunks_recuperados, start=1):
        fuente = doc.metadata.get("fuente", "desconocida")
        lineas.append(f"[{i}] {doc.page_content}")
        citas[i] = fuente
    contexto = "\n\n".join(lineas)
    return contexto, citas

def construir_prompt(pregunta, persist_directory=DIRECTORIO_VECTORSTORE, k=3):
    """Recupera los k chunks más relevantes para la pregunta y arma
    el prompt dinámico con contexto numerado, listo para pasarle al modelo.
    """
    
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vectorstore = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings,
    )
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    
    chunks_recuperados = retriever.invoke(pregunta)
    contexto, citas = formatear_contexto(chunks_recuperados)
    prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)
    return prompt, citas
    

if __name__ == "__main__":
    preguntas = [
        "Qué hace el cliente si hay un TimeoutError?",
        "Cómo decide el agente qué herramienta usar?",
    ]
    
    for pregunta in preguntas:
        print("=" * 60)
        prompt, citas = construir_prompt(
            pregunta,
            persist_directory=DIRECTORIO_VECTORSTORE,
        )
        print(prompt)
        print("\ncitas:", citas)
    