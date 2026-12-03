import os

from dotenv import load_dotenv
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

# 1. herramientas del dominio de logística
ENVIOS_DB = {
    "AR12345": "en tránsito, entrega estimada en 2 días",
    "AR67890": "entregado en destino",
    "CL99887": "en centro de distribución local"
}

@tool
def consultar_estado_envio(codigo_seguimiento: str) -> str:
    """Consulte el estado actual de un envío a partir de su código de seguimiento.
    
    Usar cuando el usuario pregunte dónde está su paquete o el estado de su orden.
    """
    
    try:
        codigo_limpio = codigo_seguimiento.strip().upper()
        if codigo_limpio in ENVIOS_DB:
            return f"El envío {codigo_limpio} está {ENVIOS_DB[codigo_limpio]}."
        return f"No se encontró ningún envío asociado al código '{codigo_seguimiento}'."
    except Exception as error:
        return f"Error al consultar el envío: {error}"

@tool
def calcular_costo_envio(peso_kg: float, distancia_km: float) -> str:
    """Calcula el costo estimado de un envío según el peso en kilogramos y la distancia en kilómetros.
    
    Usar cuando el usuario pregunte cuánto cuesta enviar un paquete o cotizaciones de flete.
    """
    try:
        # tarifa base $ 500 + $ 120 por kg + $ 3 por km
        costo = 500 + (float(peso_kg) * 120) + (float(distancia_km) * 3)
        return (
            f"El costo estimado para {peso_kg} kg y {distancia_km} km es de"
            f" ${costo:.2f}."
        )
    except Exception as error:
        return f"Error al calcular el costo de envío: {error}"
    
# 2. construccion del agente

def construir_ejecutor_agente(modelo):
    herramientas = [consultar_estado_envio, calcular_costo_envio]
    
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            (
                "Eres un asistente de logística y atención al cliente. "
                "Responde de manera precisa y amable usando las herramientas"
                " disponibles cuando sea necesario."
            ),
        ),
        ("human", "{entrada}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])
    
    agente = create_tool_calling_agent(
        llm=modelo, tools=herramientas, prompt=prompt
    )
    
    return AgentExecutor(
        agent=agente,
        tools=herramientas,
        verbose=True,
        return_intermediate_steps=True
    )
    
# 3. validación programática con intermediate_steps


# def extraer_texto(salida):
#     """Limpiar el formato multimodal si Gemini devuelve estructura de bloques."""
#     if isinstance(salida, list) and len(salida) > 0 and isinstance(salida, dict):
#         return salida.get("text", salida)
#     return salida

def extraer_texto(salida):
    if (
        isinstance(salida, list)
        and len(salida) > 0
        and isinstance(salida[0], dict)
    ):
        return salida[0].get("text", salida)
    return salida

if __name__ == "__main__":
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: falta configurar GOOGLE_API_KEY")
        exit(1)
    
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)
    
    ejecutor = construir_ejecutor_agente(llm)
    
    print("\n" + "=" * 60)
    print("VALIDACIÓN 1: Disparar 'consultar_estado_envio'")
    print("=" * 60)
    res_1 = ejecutor.invoke({"entrada": "¿Dónde está mi pedido AR12345?"})
    herramienta_usada_1 = res_1["intermediate_steps"][0][0].tool
    print(f"Herramienta elegida: {herramienta_usada_1}")
    assert (
        herramienta_usada_1 == "consultar_estado_envio"        
    ), f"Esperado 'consultar_estado_envio', recibido {herramienta_usada_1}"
    print(f"Respuesta:\n{extraer_texto(res_1['output'])}")
    
    print("\n" + "=" * 60)
    print("VALIDACIÓN 2: Disparar 'calcular_costo_envio'")
    print("=" * 60)
    res_2 = ejecutor.invoke({"entrada": "¿Cuánto cuesta enviar un paquete de 5 kg a una distancia de 150 km?"})
    herramienta_usada_2 = res_2["intermediate_steps"][0][0].tool
    print(f"Herramienta elegida: {herramienta_usada_2}")
    assert (
        herramienta_usada_2 == "calcular_costo_envio"
    ), f"Esperado 'calcular_costo_envio', recibido {herramienta_usada_2}"
    print(f"Respuesta:\n{extraer_texto(res_2['output'])}")
    
    print("\n" + "=" * 60)
    print("VALIDACIÓN 3: Pregunta general sin herramientas")
    print("=" * 60)
    res_3 = ejecutor.invoke({"entrada": "Hola, ¿en qué horario atienden en sus sucursales?"})
    print(f"Pasos intermedios: {res_3['intermediate_steps']}")
    assert (
        res_3["intermediate_steps"] == []
    ), "Se esperaba que no usara ninguna herramienta"
    print(f"Respuesta:\n{extraer_texto(res_3['output'])}")
    
    print("\n Todas las aserciones de intermediate_steps pasaron correctamente.")
        
    