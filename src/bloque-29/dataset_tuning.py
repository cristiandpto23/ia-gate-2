from collections import Counter
import json
from google.genai import types



# PASO 1: Dataset propio (clasificación y prioridad de mensajes de pacientes de la clínica odontológica)

ejemplos_raw: list[tuple[str, dict]] = [
    # --- urgencia (3) ---
    (
        "Me duele muchísimo la muela desde anoche y tengo la encía hinchada, ¿me pueden ver hoy?",
        {"categoria": "urgencia", "prioridad": "alta"},
    ),
    (
        "Se me rompió un diente delantero comiendo y tengo sangrado, necesito atención inmediata.",
        {"categoria": "urgencia", "prioridad": "alta"},
    ),
    (
        "Se me salió una corona provisoria y siento sensibilidad fuerte al respirar.",
        {"categoria": "urgencia", "prioridad": "alta"},
    ),
    # --- citas (3) ---
    (
        "Hola, quería agendar una limpieza dental para la próxima semana en horario de tarde.",
        {"categoria": "citas", "prioridad": "media"},
    ),
    (
        "Tengo turno el jueves a las 10:00 pero surgió un imprevisto, ¿lo podemos pasar al viernes?",
        {"categoria": "citas", "prioridad": "media"},
    ),
    (
        "Necesito cancelar mi control de ortodoncia de mañana porque estoy con gripe.",
        {"categoria": "citas", "prioridad": "media"},
    ),
    # --- servicios (3) ---
    (
        "¿Qué diferencia hay entre las carillas de resina y las de porcelana en cuanto a duración?",
        {"categoria": "servicios", "prioridad": "baja"},
    ),
    (
        "Quisiera saber qué incluye la evaluación inicial de ortodoncia invisible.",
        {"categoria": "servicios", "prioridad": "baja"},
    ),
    (
        "¿Realizan blanqueamiento dental en una sola sesión o requiere varias visitas?",
        {"categoria": "servicios", "prioridad": "baja"},
    ),
    # --- pagos_seguros (3) ---
    (
        "¿Aceptan pago en cuotas sin interés con tarjeta de crédito para implantes?",
        {"categoria": "pagos_seguros", "prioridad": "media"},
    ),
    (
        "Necesito la boleta detallada del tratamiento de ayer para pedir el reembolso en mi seguro.",
        {"categoria": "pagos_seguros", "prioridad": "media"},
    ),
    (
        "¿Trabajan con convenio de seguro dental o tengo que pagar particular y luego rendir?",
        {"categoria": "pagos_seguros", "prioridad": "media"},
    ),
]

examples: list[types.TuningExample] = [
    types.TuningExample(
        text_input=texto,
        output=json.dumps(salida, ensure_ascii=False),
    )
    for texto, salida in ejemplos_raw
]

print(len(examples), "ejemplos construidos")
print(examples)


# PASO 2: Revisar el balance entre categorías

def chequear_balance(ejemplos_raw: list[tuple[str, dict]], clave: str) -> Counter:
    categorias = Counter(salida[clave] for _, salida in ejemplos_raw)
    return categorias

print("\n=== PASO 2: balance de mi dataset ===")
balance = chequear_balance(ejemplos_raw, "categoria")
for categoria, cuenta in balance.most_common():
    print(f"{categoria}: {cuenta}")


# PASO 3: Validar formato antes de enviar nada

def validar_dataset(
    examples: list[types.TuningExample],
    claves_esperadas: tuple[str, ...],
) -> list[str]:
    problemas: list[str] = []
    vistos: set[str] = set()
    for i, ej in enumerate(examples):
        if not ej.text_input or not ej.text_input.strip():
            problemas.append(f"ejemplo {i}: text_input vacio")
        if not ej.output or not ej.output.strip():
            problemas.append(f"ejemplo {i}: output vacio")
            continue
        if ej.text_input in vistos:
            problemas.append(f"ejemplo {i}: text_input duplicado")
        vistos.add(ej.text_input)
        try:
            salida = json.loads(ej.output)
        except json.JSONDecodeError:
            problemas.append(f"ejemplo {i}: output no es JSON valido")
            continue
        for clave in claves_esperadas:
            if clave not in salida:
                problemas.append(f'ejemplo {i}: output no tiene la clave "{clave}"')
    return problemas

print("\n=== PASO 3: validacion de mi dataset ===")
problemas = validar_dataset(examples, claves_esperadas=("categoria", "prioridad"))
print(f"{len(examples)} ejemplos, {len(problemas)} problemas encontrados")
for p in problemas:
    print(" -", p)


# PRUEBA DEL VALIDADOR: romper un ejemplo a propósito

print("\n=== PRUEBA: rompo un ejemplo a proposito ===")
examples_rotos = list(examples)
examples_rotos[5] = types.TuningExample(
    text_input=examples[5].text_input,
    output="{'categoria': 'citas', 'prioridad': 'media'}",  # comillas simples = JSON invalido
)
problemas_rotos = validar_dataset(examples_rotos, claves_esperadas=("categoria", "prioridad"))
print(f"{len(examples_rotos)} ejemplos, {len(problemas_rotos)} problemas encontrados")
for p in problemas_rotos:
    print(" -", p)
