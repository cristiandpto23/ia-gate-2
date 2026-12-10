import sys

# Verificación mínima del entorno (Python 3.10+)
print("Python", sys.version.split())
if sys.version_info < (3, 10):
    raise SystemExit("Necesitas Python 3.10 o superior.")
print("Entorno listo\n")


# PASO 1 - Primera versión (bug: max() oculta los empates)

def recomendar_estrategia_v1(respuestas):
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

    ganador = max(puntos, key=puntos.get)
    return puntos, ganador

respuestas_caso2 = {
    "informacion_cambia_seguido": False,
    "problema_de_formato_o_tono": True,
    "dataset_grande_y_de_calidad": True,
    "presupuesto_limitado_o_iterar_rapido": False,
    "necesita_multiples_variantes": False,
}

print("=== PASO 1: la primera version esconde el empate ===")
puntos2, ganador2 = recomendar_estrategia_v1(respuestas_caso2)
print("caso 2:", puntos2, "-> recomendacion:", ganador2)

# PASO 2 - Versión corregida (reporta empates)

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

print("\n=== PASO 2: la version corregida lo reporta ===")
puntos2, ganadoras2 = recomendar_estrategia(respuestas_caso2)
print("caso 2:", puntos2)
print("candidatas empatadas:", ganadoras2)


# PASO 3 - Análisis de sensibilidad del empate

print("\n=== PASO 3: analisis de sensibilidad del empate ===")
for clave in respuestas_caso2:
    prueba = dict(respuestas_caso2)
    prueba[clave] = not prueba[clave]
    _, nuevas_ganadoras = recomendar_estrategia(prueba)
    etiqueta = "[CAMBIA]" if nuevas_ganadoras != ganadoras2 else "[IGUAL]"
    print(f"{clave} -> {prueba[clave]}: {nuevas_ganadoras}  {etiqueta}")


# PASO 4 - Un caso sin empate (Caso 1 de la guía)

respuestas_caso1 = {
    "informacion_cambia_seguido": True,
    "problema_de_formato_o_tono": True,
    "dataset_grande_y_de_calidad": False,
    "presupuesto_limitado_o_iterar_rapido": True,
    "necesita_multiples_variantes": False,
}

print("\n=== PASO 4: un caso sin empate ===")
puntos1, ganadoras1 = recomendar_estrategia(respuestas_caso1)
print("caso 1:", puntos1)
print("candidatas empatadas:", ganadoras1)

# ============================================================
# PASO 5: Evaluación de tu proyecto (Clínica Odontológica)
# ============================================================
respuestas_clinica = {
    "informacion_cambia_seguido": True,            # precios, horarios, convenios
    "problema_de_formato_o_tono": True,            # JSON fijo + tono de atención
    "dataset_grande_y_de_calidad": False,          # 12 ejemplos validados (Bloque 29)
    "presupuesto_limitado_o_iterar_rapido": True,  # iteración ágil con bajo costo
    "necesita_multiples_variantes": False,
}

print("\n=== PASO 5: tu proyecto (Clinica Odontologica) ===")
puntos_c, ganadoras_c = recomendar_estrategia(respuestas_clinica)
print("clinica:", puntos_c)
print("recomendacion principal:", ganadoras_c)
