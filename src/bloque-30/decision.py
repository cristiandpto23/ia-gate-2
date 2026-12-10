from pathlib import Path


# PASO 1 - Método de decisión con evidencia cuantitativa

def recomendar_estrategia(respuestas):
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

# evidencia de tu proyecto (clínica)
# ajusta True/False y los comentarios con tus conteos reales
respuestas_mi_caso = {
    "informacion_cambia_seguido": True,            # precios, horarios o convenios cambian >= 1 vez al mes
    "problema_de_formato_o_tono": True,            # >= 3 de 20 respuestas fallan formato JSON o tono
    "dataset_grande_y_de_calidad": False,          # 12 ejemplos validados en Bloque 29 (< 200)
    "presupuesto_limitado_o_iterar_rapido": True,  # max 2 intentos / iterar en menos de un dia
    "necesita_multiples_variantes": False,         # 1 solo asistente para toda la clinica
}

if any(valor is None for valor in respuestas_mi_caso.values()):
    raise SystemExit("Completa las cinco respuestas con True o False antes de continuar.")

puntos, ganadoras = recomendar_estrategia(respuestas_mi_caso)
print("=== PASO 1: puntaje de mi caso ===")
print(puntos)
print("candidatas:", ganadoras)


# PASO 2 - generar el esqueleto de decision_personalizacion.md
 
def generar_esqueleto_decision(problema, puntos, ganadoras):
    empate = len(ganadoras) > 1
    lineas = []
    lineas.append("# Decision de personalizacion")
    lineas.append("")
    lineas.append("## 1. El problema")
    lineas.append(problema)
    lineas.append("")
    lineas.append("## 2. Resultado del metodo de decision")
    for tecnica, p in sorted(puntos.items(), key=lambda x: -x[1]):
        lineas.append(f"- {tecnica}: {p} puntos")
    if empate:
        lineas.append("")
        lineas.append(f"**Empate entre: {', '.join(ganadoras)}**")
    lineas.append("")
    lineas.append("## 3. Tecnica elegida y por que")
    if empate:
        lineas.append(
            "[COMPLETAR: el puntaje no resolvio el empate solo -- "
            "justifica aqui con criterio propio]"
        )
    else:
        lineas.append(f"[COMPLETAR: por que {ganadoras} responde mejor a este caso]")
    lineas.append("")
    lineas.append("## 4. Que necesitaria para ejecutarla")
    lineas.append(
        "[COMPLETAR: corpus faltante, o cantidad de ejemplos etiquetados que faltan]"
    )
    return "\n".join(lineas)

problema_clinica = (
    "El asistente de la clínica odontológica necesita responder consultas con precios, "
    "horarios y convenios actualizados, y a la vez clasificar mensajes de pacientes en "
    "un formato JSON consistente."
)

esqueleto = generar_esqueleto_decision(problema_clinica, puntos, ganadoras)
print("\n=== PASO 2: esqueleto generado ===")
print(esqueleto)

# crea decision_personalizacion.md en la misma carpeta donde está decision.py
salida_md = Path(__file__).resolve().parent / "decision_personalizacion.md"
salida_md.write_text(esqueleto, encoding="utf-8")
print(f"\nArchivo creado en: {salida_md}")
