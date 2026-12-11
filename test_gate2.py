import logging
import servicio_rag

CORREO = "ana.perez@example.com"
PREGUNTA = "Cual es el horario de atencion regular de la clinica? Mi correo es " + CORREO

_vectorstore, _estado_indice = servicio_rag.cargar_indice()

def ejecutar_servicio(pregunta):
    """Ejecuta el flujo RAG real sobre el indice de la clinica."""
    resultado = servicio_rag.responder(pregunta, _vectorstore, _estado_indice)
    return resultado["respuesta"], resultado["fuentes"]

def crear_supervision():
    """Devuelve el grafo real de supervision humana y su estado inicial."""
    return servicio_rag.app_despliegue, {"huella_nueva": "clinica-v1", "aprobado": False}

def test_1_pipeline_sin_excepciones():
    respuesta, _ = ejecutar_servicio(PREGUNTA)
    assert respuesta.strip(), "el servicio devolvio una respuesta vacia"

def test_2_respuesta_cita_fuente():
    respuesta, fuentes = ejecutar_servicio(PREGUNTA)
    assert fuentes, "el servicio no devolvio ninguna fuente"
    assert any(f in respuesta for f in fuentes), "la respuesta no menciona su fuente"

def test_3_logs_sin_contenido_crudo(caplog):
    with caplog.at_level(logging.INFO, logger="servicio_rag"):
        ejecutar_servicio(PREGUNTA)
    texto_logs = " ".join(r.getMessage() + " " + str(r.__dict__) for r in caplog.records)
    assert "consulta_recibida" in texto_logs, "no se emitieron logs de auditoria"
    assert CORREO not in texto_logs, "un dato sensible aparece en los logs"
    assert PREGUNTA not in texto_logs, "la consulta completa aparece en los logs"

def test_4_supervision_pausa_y_reanuda():
    from langgraph.types import Command

    app, entrada = crear_supervision()
    config = {"configurable": {"thread_id": "test-gate2"}}
    pausado = app.invoke(entrada, config=config)
    assert "__interrupt__" in pausado, "el grafo no se detuvo en el punto de supervision"
    final = app.invoke(Command(resume=True), config=config)
    assert "__interrupt__" not in final, "el grafo sigue pausado despues de reanudar"
    assert final["aprobado"] is True, "la decision no quedo registrada"


