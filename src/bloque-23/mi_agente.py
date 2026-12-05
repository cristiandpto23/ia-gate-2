from datetime import datetime, timezone
import json 
import select
import sys 
from langchain_core.tools import tool

# 1. función de aprobación con timeout
def esperar_aprobacion(mensaje: str, tiempo_limite_segundos: int = 30) -> bool:
    print(mensaje)
    # windows, usar input() directamente
    if sys.platform != "win32":
        listo, _, _ = select.select([sys.stdin], [], [], tiempo_limite_segundos)
        if not listo:
            return False
        return sys.stdin.readline().strip().lower() == "s"
    else:
        return input().strip().lower() == "s"
    
# 2. herramientas de alto riesgo
@tool
def generar_reembolso(numero_pedido: str, monto: float) -> str:
    """Genera un reembolso para un pedido.
    
    Acción irreversible: requiere aprobación humana antes de ejecutarse.
    """
    mensaje = f"¿Aprobar reembolso de ${monto} para {numero_pedido}? (s/n):"
    if not esperar_aprobacion(mensaje):
        return "Reembolso no aprobado por el supervisor humano."
    return f"Reembolso de ${monto} generado para el pedido {numero_pedido}."

# 3. guardado estructurado de trazas
def registrar_traza(session_id: str, entrada: str, resultado: dict) -> None:
    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "session_id": session_id,
        "entrada": entrada,
        "acciones": [
            {
                "herramienta": accion.tool,
                "argumentos": accion.tool_input,
                "observacion": observacion,
            }
            for accion, observacion in resultado.get("intermediate_steps", [])
        ],
        "respuesta_final": resultado.get("output", ""),
    }
    with open("trazas_agente.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
        
if __name__ == "__main__":
    from dotenv import load_dotenv 
    from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder 
    from langchain_google_genai import ChatGoogleGenerativeAI 
    
    load_dotenv() 
    
    # 1. Modelo y herramientas 
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0) 
    
    herramientas = [generar_reembolso] 
    
    # 2. Prompt del agente 
    prompt = ChatPromptTemplate.from_messages([
        (
            "system", 
            (
                "Eres un asistente de atención y logística. Usa las herramientas"
                " cuando sea necesario."
            ),
        ), 
        ("human", "{entrada}"), 
        MessagesPlaceholder("agent_scratchpad"), 
    ]) 
    
    agente = create_tool_calling_agent(llm, herramientas, prompt) 
    ejecutor = AgentExecutor(
        agent=agente, 
        tools=herramientas, 
        return_intermediate_steps=True, 
        verbose=False, 
    ) 
    
    # 3. Invocación de prueba de riesgo alto 
    consulta = "Por favor genera un reembolso de 150 dólares para el pedido AR123"
    print(f"\nUsuario: {consulta}")
    resultado = ejecutor.invoke({"entrada": consulta})
    print(f"\nAgente: {resultado['output']}") 
    
    # 4. Guardar la traza en trazas_agente.jsonl 
    registrar_traza( 
        session_id="sesion_test_01", 
        entrada=consulta,
        resultado=resultado 
    )
    print("\n✓ Traza registrada en trazas_agente.jsonl")