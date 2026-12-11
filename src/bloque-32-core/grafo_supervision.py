from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool

def proponer(estado: EstadoDespliegue):
    return {}

def supervisar(estado: EstadoDespliegue):
    decision = interrupt(
        {
            "motivo": "aprobar nueva version de prompt en produccion",
            "huella_propuesta": estado["huella_nueva"],
        }
    )
    return {"aprobado": decision}

def aplicar(estado: EstadoDespliegue):
    if estado["aprobado"]:
        print("version", estado["huella_nueva"], "activada")
    else:
        print("version", estado["huella_nueva"], "rechazada, se mantiene la anterior")
    return {}

grafo = StateGraph(EstadoDespliegue)
grafo.add_node("proponer", proponer)
grafo.add_node("supervisar", supervisar)
grafo.add_node("aplicar", aplicar)
grafo.add_edge(START, "proponer")
grafo.add_edge("proponer", "supervisar")
grafo.add_edge("supervisar", "aplicar")
grafo.add_edge("aplicar", END)

app_despliegue = grafo.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    huella = "bbf3b6b87552"  # huella de v2 del Paso 1

    # Camino 1: aprobacion
    config_aprobado = {"configurable": {"thread_id": "clinica-despliegue-1"}}
    resultado = app_despliegue.invoke(
        {"huella_nueva": huella, "aprobado": False},
        config=config_aprobado,
    )
    print("1) tras invocar:", resultado)
    primer_interrupt, *_ = app_despliegue.get_state(config_aprobado).interrupts
    print("2) pendiente:", primer_interrupt.value)

    resultado = app_despliegue.invoke(Command(resume=True), config=config_aprobado)
    print("3) tras aprobar:", resultado)

    # Camino 2: rechazo con un thread_id distinto
    config_rechazado = {"configurable": {"thread_id": "clinica-despliegue-2"}}
    app_despliegue.invoke(
        {"huella_nueva": huella, "aprobado": False},
        config=config_rechazado,
    )
    resultado_rechazo = app_despliegue.invoke(Command(resume=False), config=config_rechazado)
    print("4) tras rechazar:", resultado_rechazo)
