"""Matriz de riesgos de IA generativa — Centro Odontológico Perla del Norte (Bloque 32)."""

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

mis_riesgos = [
    {
        "riesgo": (
            "Inyeccion de prompt via fragmento recuperado que altere "
            "indicaciones de urgencias o cuidados odontologicos"
        ),
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": (
            "Filtro de patrones sospechosos y delimitacion explicita de contexto "
            "en servicio_rag.py (Bloque 31)"
        ),
        "punto_supervision": (
            "Frenar la respuesta automatica cuando el filtro descarta documentos "
            "y exigir aprobacion con interrupt()/Command para cambios de prompt (Bloque 32)"
        ),
    },
    {
        "riesgo": (
            "Filtracion de PII (nombre, telefono de contacto o sintomas del paciente) "
            "en los archivos de logs"
        ),
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": (
            "Registro estructurado solo con trace_id, longitud de pregunta y conteo "
            "de tokens en logs/auditoria.jsonl (Bloque 31)"
        ),
        "punto_supervision": (
            "Aprobacion humana para acceso a logs de auditoria y validacion automatica "
            "en test_gate2.py antes de cada despliegue"
        ),
    },
    {
        "riesgo": (
            "Orientacion clinica erronea ante emergencia medica grave (dificultad para "
            "respirar/tragar) o recomendacion de medicamentos"
        ),
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": (
            "Prompt estricto restringido al contexto recuperado con citas obligatorias "
            "a urgencias.md y cuidados.md (Bloque 26)"
        ),
        "punto_supervision": (
            "Revision clinica y aprobacion humana del prompt del sistema mediante "
            "interrupt()/Command antes de activar cambios en produccion (Bloque 32)"
        ),
    },
    {
        "riesgo": (
            "Confusion de beneficios, cuotas o exclusiones entre convenios "
            "(Mantos Blancos, INJUV 50% y seguros complementarios)"
        ),
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": (
            "Recuperacion con k=5 y citas obligatorias a pagos_seguros.md derivando "
            "validacion de coberturas al personal (Bloque 26)"
        ),
        "punto_supervision": (
            "Revision humana del prompt de convenios ante actualizaciones de aranceles "
            "y validacion presencial/telefonica por recepcion (Bloque 32)"
        ),
    },
    {
        "riesgo": (
            "Deprecacion sin aviso del modelo de embeddings o LLM configurado "
            "sobre el indice persistido en vectorstore/"
        ),
        "probabilidad": 2,
        "impacto": 4,
        "mitigacion": (
            "Monitoreo de tiempos, tokens y costo por consulta en registro_rag.py "
            "y configuracion centralizada de modelos (Bloque 28)"
        ),
        "punto_supervision": None,
    },
    {
        "riesgo": (
            "Entrega de horarios o telefonos desactualizados (citas vs urgencias) "
            "por modificar un Markdown sin reindexar"
        ),
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": (
            "Actualizacion incremental del indice vectorial con IDs explicitos "
            "en indexar_corpus.py (Bloque 25)"
        ),
        "punto_supervision": None,
    },
]

def main():
    for r in mis_riesgos:
        r["puntaje"] = puntaje_riesgo(r["probabilidad"], r["impacto"])
        r["categoria"] = categoria_riesgo(r["puntaje"])
        r["al_limite"] = esta_en_el_limite(r["probabilidad"], r["impacto"])

        if r["categoria"] in {"ALTO", "CRITICO"} and not r["punto_supervision"]:
            raise ValueError(f"Riesgo grave sin punto de supervision: {r['riesgo']}")

    print("=== MATRIZ DE RIESGOS — PERLA DEL NORTE (ORDENADA POR PUNTAJE) ===")
    for r in sorted(mis_riesgos, key=lambda x: -x["puntaje"]):
        marca = "[AL LIMITE]" if r["al_limite"] else ""
        print(f"{r['categoria']:8} ({r['puntaje']:2}) - {r['riesgo']} {marca}")
        print(f"   Mitigacion : {r['mitigacion']}")
        if r["punto_supervision"]:
            print(f"   Supervision: {r['punto_supervision']}")

    print("\n=== ANALISIS DE SENSIBILIDAD Y CONTRASTE ===")
    for r in mis_riesgos:
        if r["al_limite"]:
            print("Revisar con otra persona:", r["riesgo"])

    print(
        "Riesgo de contraste (probabilidad=1, impacto=1):",
        "AL LIMITE" if esta_en_el_limite(1, 1) else "no al limite",
        "- puntaje",
        puntaje_riesgo(1, 1),
        categoria_riesgo(puntaje_riesgo(1, 1)),
    )

if __name__ == "__main__":
    main()

