def puntaje_riesgo(probabilidad: int, impacto: int) -> int:
    return probabilidad * impacto

def categoria_riesgo(puntaje: int) -> str:
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"

def esta_en_el_limite(probabilidad: int, impacto: int) -> bool:
    categoria_actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = [
        (probabilidad + 1, impacto),
        (probabilidad - 1, impacto),
        (probabilidad, impacto + 1),
        (probabilidad, impacto - 1),
    ]
    for p2, i2 in vecinos:
        if not (1 <= p2 <= 5 and 1 <= i2 <= 5):
            continue
        if categoria_riesgo(puntaje_riesgo(p2, i2)) != categoria_actual:
            return True
    return False


if __name__ == "__main__":
    mis_riesgos = [
        {
            "riesgo": "Inyeccion de prompt indirecta via documento o nota indexada en Chroma",
            "probabilidad": 4,
            "impacto": 4,
            "mitigacion": "Filtro de patrones + delimitacion <contexto> + roles separados en logging_rag.py (Bloque 31)",
        }, 
        { 
            "riesgo": "No diferenciar emergencia medica grave (SAMU 131) de urgencia odontologica en la respuesta", 
            "probabilidad": 3, 
            "impacto": 5, 
            "mitigacion": "Prompt con citas obligatorias sobre urgencias.md y regla de no diagnosticar (Bloques 26 y 31)", 
        }, 
        { 
            "riesgo": "Confirmar citas o aplicar descuentos (Mantos Blancos / INJUV) sin validacion del personal", 
            "probabilidad": 3, 
            "impacto": 4, 
            "mitigacion": "Restricciones explicitas en prompt de sistema usando citas.md y pagos_seguros.md (Bloques 26 y 32)", 
        }, 
        { 
            "riesgo": "Filtracion de datos personales o sintomas de pacientes en logs JSON", 
            "probabilidad": 2, 
            "impacto": 4, 
            "mitigacion": "Registrar solo pregunta_len, trace_id y conteo de tokens sin texto crudo en logging_rag.py (Bloque 31)", 
        }, 
        { 
            "riesgo": "Informar horarios, tarifas ($10.000 CLP) o convenios desactualizados por indice sin refrescar", 
            "probabilidad": 3, 
            "impacto": 2, 
            "mitigacion": "Reindexacion con IDs explicitos por archivo en indexar_corpus.py (Bloques 25 y 31)", 
        }, 
    ] 
    print("=== MATRIZ DE RIESGOS: CENTRO ODONTOLOGICO PERLA DEL NORTE ===") 
    for r in mis_riesgos: 
        r["puntaje"] = puntaje_riesgo(r["probabilidad"], r["impacto"]) 
        r["categoria"] = categoria_riesgo(r["puntaje"]) 
        r["al_limite"] = esta_en_el_limite(r["probabilidad"], r["impacto"]) 
        
    for r in sorted(mis_riesgos, key=lambda x: -x["puntaje"]): 
        marca = "[AL LIMITE]" if r["al_limite"] else "" 
        print(f"{r['categoria']:8} ({r['puntaje']:2}) - {r['riesgo']} {marca}") 
    
    print("\n=== FILAS AL LIMITE (REVISAR CON OTRA PERSONA) ===") 
    for r in sorted(mis_riesgos, key=lambda x: -x["puntaje"]): 
        if r["al_limite"]: 
            print("revisar con otra persona:", r["riesgo"])