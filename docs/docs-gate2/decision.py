"""Metodo de decision y generacion de decision_personalizacion.md — Perla del Norte (Bloque 30)."""
from pathlib import Path

def recomendar_estrategia(respuestas: dict[str, bool]):
    puntos = {"RAG": 0, "Fine-tuning completo": 0, "PEFT": 0}

    if respuestas["informacion_cambia_seguido"]:
        puntos["RAG"] += 3
    if respuestas["problema_de_formato_o_tono"]:
        puntos["PEFT"] += 2
        puntos["Fine-tuning completo"] += 1
    if respuestas["dataset_grande_y_de_calidad"]:
        puntos["Fine-tuning completo"] += 2
        puntos["PEFT"] += 1
    if respuestas["presupuesto_limitado_o_iterar_rapido"]:
        puntos["RAG"] += 2
        puntos["PEFT"] += 1
    if respuestas["necesita_multiples_variantes"]:
        puntos["PEFT"] += 2

    maximo = max(puntos.values())
    ganadoras = [tecnica for tecnica, p in puntos.items() if p == maximo]
    return puntos, ganadoras

def main():
    respuestas_perla_del_norte = {
        "informacion_cambia_seguido": True,          # horarios, aranceles, convenios y telefonos en 6 .md cambian
        "problema_de_formato_o_tono": False,         # con el prompt v2 y citas [archivo.md] el formato es consistente
        "dataset_grande_y_de_calidad": False,        # no hay &gt;=200 ejemplos etiquetados de entrenamiento
        "presupuesto_limitado_o_iterar_rapido": True,  # se requiere actualizar datos en minutos y bajo costo por consulta
        "necesita_multiples_variantes": False,       # un unico asistente para la clinica
    }

    puntos, ganadoras = recomendar_estrategia(respuestas_perla_del_norte)
    print("Puntajes:", puntos)
    print("Candidatas:", ganadoras)

    documento = f"""# Decision de personalizacion: Asistente Centro Odontologico Perla del Norte

## 1. El problema
El asistente de atencion a pacientes debe responder con precision sobre horarios, protocolos de urgencias, cuidados post-procedimiento, citas y convenios vigentes de la clinica sin inventar datos clinicos ni telefonos de contacto. El modelo base no conoce esta informacion interna y los datos operativos cambian periodicamente.

## 2. Resultado del metodo de decision
- RAG: {puntos["RAG"]} puntos (`informacion_cambia_seguido=True` [+3], `presupuesto_limitado_o_iterar_rapido=True` [+2])
- PEFT: {puntos["PEFT"]} punto (`presupuesto_limitado_o_iterar_rapido=True` [+1])
- Fine-tuning completo: {puntos["Fine-tuning completo"]} puntos

Ganadora clara: {", ".join(ganadoras)}.

## 3. Tecnica elegida y por que
Elijo **RAG**. El puntaje dio un ganador claro sin empate porque la carencia principal es conocimiento interno y actualizable de la clinica (horarios, convenios como Mantos Blancos/INJUV y canales de citas/urgencias), no un problema de estilo ni de formato JSON. Ademas, RAG permite actualizar un documento modificado en segundos reindexando en Chroma sin reentrenar parametros ni etiquetar un dataset de entrenamiento. Descarto fine-tuning completo y PEFT porque memorizar hechos cambiantes en los pesos es costoso y propenso a desactualizacion.

## 4. Que necesitaria para ejecutarla
- **Corpus indexado:** los **6 archivos Markdown** actuales en `data/knowledge_base/` (`citas.md`, `cuidados.md`, `horarios.md`, `pagos_seguros.md`, `servicios.md`, `urgencias.md`), particionados en chunks persistidos en `vectorstore/` sin necesidad de ejemplos etiquetados de entrenamiento.
- **Mantenimiento:** reindexacion incremental con IDs explicitos (`indexar_corpus.py`) cada vez que cambie cualquiera de los 6 documentos o se incorpore un nuevo convenio o servicio.
"""

    salida = Path(__file__).parent / "decision_personalizacion.md"
    salida.write_text(documento, encoding="utf-8")
    print(f"Documento generado en {salida}")

if __name__ == "__main__":
    main()
