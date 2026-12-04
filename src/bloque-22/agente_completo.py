import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent

# 1. herramientas con argumentos estructurados (args_schema)

ESTADOS = {
    "AR12345": {
        "actual": "en tránsito, llega en 2 días",
        "historial": ["recibido en depósito", "en tránsito", "entregado"]
    },
    "CL99887": {
        "actual": "entregado",
        "historial": ["recibido en depósito", "en tránsito", "entregado"]
    },
}

class ArgumentosConsultaEnvio(BaseModel):
    numero_seguimiento: str = Field(
        description="Número de seguimiento del envío, por ejemplo 'AR12345'"
    )
    incluir_historial: bool = Field(
        default=False,
        description="Si es True, incluye el historial completo de estados."
    )
    
@tool(
    "consultar_estado_envio_con_historial", args_schema=ArgumentosConsultaEnvio
)
def consultar_estado_envio_detallado(
    numero_seguimiento: str, incluir_historial: bool = False
) -> str:
    """Consulta el estado de un envío, con la opción de incluir su historial completo."""
    envio = ESTADOS.get(numero_seguimiento.strip().upper())
    if envio is None:
        return (
            f"No se encontró un envío con el número"
            f" {numero_seguimiento.strip().upper()}."
        )
        
    if not incluir_historial:
        return envio["actual"]
    
    historial = ", ".join(envio["historial"])
    return f"{envio['actual']} (historial: {historial})"


@tool
def calcular_costo_envio(peso_kg: float, distancia_km: float) -> str:
    """Calcula el costo estimado de un envío según su peso en kg y la distancia en km."""
    costo = 500 + (float(peso_kg) * 120) + (float(distancia_km) * 3)
    return f"El costo estimado es de ${costo:.2f}."

# 2. construcción del agente y executor
def construir_agente(modelo):
    herramientas = [consultar_estado_envio_detallado, calcular_costo_envio]
    
    prompt_agente = ChatPromptTemplate.from_messages([
        ("system", 
            (
                "Eres un asistente de atención y logística. Responde de forma clara"
                " y amable usando las herramientas disponibles cuando sea"
                " necesario."
            )
        ),
        # 1. Historial previo de la conversación
        MessagesPlaceholder("chat_history"),
        # 2. Consutla del usuario actual
        ("human", "{entrada}"),
        # 3. Espacio para el razonamiento y acciones intermedias del agente
        MessagesPlaceholder("agent_scratchpad"),
    ])
    
    agente = create_tool_calling_agent(modelo, herramientas, prompt_agente)
    
    return AgentExecutor(
        agent=agente,
        tools=herramientas,
        verbose=True,
        return_intermediate_steps=True,
    )
    
    
# 3. memoria entre interacciones (RunnableWithMessageHistory)

historiales: dict[str, InMemoryChatMessageHistory] = {}

def obtener_historial(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in historiales:
        historiales[session_id] = InMemoryChatMessageHistory()
    return historiales[session_id]

def extraer_texto(salida):
    """Extrae el texto de los bloques que devuelve Gemini."""
    if isinstance(salida, list):
        partes = [
            bloque["text"]
            for bloque in salida
            if isinstance(bloque, dict) and isinstance(bloque.get("text"), str)
        ]
        if partes:
            return "\n".join(partes)
    return salida

# 4. pruebas de ejecución, memoria y aislamiento de sesiones

if __name__ == "__main__":
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: falta configurar GOOGLE_API_KEY o GEMINI_API_KEY")
        exit(1)

    modelo = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite", google_api_key=api_key, temperature=0
    )
    
    ejecutor_base = construir_agente(modelo)
    
    ejecutor_con_texto = ejecutor_base | RunnableLambda(
        lambda resultado: {
            **resultado,
            "output": extraer_texto(resultado["output"]),
        }
    )
    
    agente_con_memoria = RunnableWithMessageHistory(
        ejecutor_con_texto,
        obtener_historial,
        input_messages_key="entrada",
        history_messages_key="chat_history",
    )
    
    print("\n" + "=" * 60)
    print("PARTE A: Memoria en la misma sesión (cliente_1)")
    print("=" * 60)
    
    config_cliente_1 = {"configurable": {"session_id": "cliente_1"}}
    
    # Turno 1
    print("\n--- Turno 1 ---")
    res_t1 = agente_con_memoria.invoke(
        {"entrada": "¿Cuál es el estado del envío AR12345 con su historial?"},
        config=config_cliente_1,
    )
    print(f"\nRespuesta Turno 1:\n{extraer_texto(res_t1['output'])}")
    
    # Turno 2 (referencia implícita: "ese mismo envío")
    print("\n--- Turno 2 ---")
    res_t2 = agente_con_memoria.invoke(
        {"entrada": "¿Y ese mismo envío ya fue entregado?"},
        config=config_cliente_1,
    )
    print(f"\nRespuesta Turno 2:\n{extraer_texto(res_t2['output'])}")
    
    print("\n" + "=" * 60)
    print("PARTE B: Aislamiento entre sesiones (cliente_2)")
    print("=" * 60)
    
    config_cliente_2 = {"configurable": {"session_id": "cliente_2"}}
    
    # cliente_2 pregunta por un envío que nunca mencionó
    res_c2 = agente_con_memoria.invoke(
        {"entrada": "¿De qué código de envío te pregunté?"},
        config=config_cliente_2,
    )
    print(f"\nRespuesta Cliente 2:\n{extraer_texto(res_c2['output'])}")
    
    # Verificación programática de longitud de historiales
    mensajes_c1 = len(obtener_historial("cliente_1").messages)
    mensajes_c2 = len(obtener_historial("cliente_2").messages)
    
    print("\n" + "=" * 60)
    print(f"Mensajes en historial cliente_1: {mensajes_c1} (esperado: 4)")
    print(f"Mensajes en historial cliente_2: {mensajes_c2} (esperado: 2)")
    assert (mensajes_c1 == 4), f"cliente_1 debería tener 4 mensajes (2 turnos), tiene {mensajes_c1}"
    assert (mensajes_c2 == 2), f"cliente_2 debería tener 2 mensajes (1 turno), tiene {mensajes_c2}"
    print("Aislamiento de sesiones y memoria verificados correctamente.")
