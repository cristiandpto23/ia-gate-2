from collections import Counter
import json
from google.genai import types


# PASO 1: Construir y validar el dataset

ejemplos_raw = [
    (
        "TimeoutError: la conexion tardo mas de 10 segundos en responder.",
        {"categoria": "red", "accion_sugerida": "reintentar con backoff exponencial"},
    ),
    (
        "ValueError: la clave de API no tiene el formato esperado.",
        {"categoria": "autenticacion", "accion_sugerida": "revisar GEMINI_API_KEY, no reintentar"},
    ),
    (
        "429 RESOURCE_EXHAUSTED: se supero el limite de peticiones por minuto.",
        {"categoria": "cuota", "accion_sugerida": "esperar y reintentar, con backoff"},
    ),
    (
        "API key not valid. Please pass a valid API key.",
        {"categoria": "autenticacion", "accion_sugerida": "revisar GEMINI_API_KEY, no reintentar"},
    ),
    (
        "RuntimeError: Your system has an unsupported version of sqlite3.",
        {"categoria": "entorno", "accion_sugerida": "instalar pysqlite3-binary"},
    ),
    (
        "ModuleNotFoundError: No module named langchain_chroma.",
        {"categoria": "entorno", "accion_sugerida": "instalar dependencia faltante"},
    ),
    (
        "PermissionError al crear la carpeta del vector store.",
        {"categoria": "entorno", "accion_sugerida": "revisar permisos de escritura"},
    ),
    (
        "InvalidArgumentError: Collection expecting embedding with dimension of 768, got 1536.",
        {"categoria": "consistencia_indice", "accion_sugerida": "reindexar con el mismo modelo de embeddings"},
    ),
]

examples = [
    types.TuningExample(text_input=texto, output=json.dumps(salida, ensure_ascii=False))
    for texto, salida in ejemplos_raw
]

print("=== PASO 1: construir y validar el dataset ===")
print(len(examples), "ejemplos construidos")
print(examples)

def validar_dataset(examples, claves_esperadas=("categoria", "accion_sugerida")):
    problemas = []
    vistos = set()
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

problemas = validar_dataset(examples)
print(f"{len(examples)} ejemplos, {len(problemas)} problemas encontrados")
for p in problemas:
    print(" -", p)

# PASO 2: Balance entre categorías

def chequear_balance(ejemplos_raw):
    categorias = Counter(salida["categoria"] for _, salida in ejemplos_raw)
    return categorias

print("\n=== PASO 2: balance entre categorias ===")
balance = chequear_balance(ejemplos_raw)
for categoria, cuenta in balance.most_common():
    print(f"{categoria}: {cuenta}")

maximo = max(balance.values())
minimo = min(balance.values())
print()
print(f"categoria mas representada: {maximo} ejemplos")
print(f"categoria menos representada: {minimo} ejemplos")
print(f"razon max/min: {maximo / minimo:.1f}x")


# PASO 3: Probar el validador con un dataset roto a propósito

print("\n=== PASO 3: probar el validador con un dataset roto a proposito ===")
examples_rotos = examples + [ 
    types.TuningExample(text_input="", output='{"categoria": "red"}'), 
    types.TuningExample( 
        text_input="TimeoutError: la conexion tardo mas de 10 segundos en responder.", 
        output="no es json", 
    ),
]

problemas2 = validar_dataset(examples_rotos)
print(f"{len(examples_rotos)} ejemplos, {len(problemas2)} problemas encontrados")
for p in problemas2:
    print(" -", p)


# PASO 4: Estados de un trabajo de tuning + config PEFT (sin enviar)

print("\n=== PASO 4: estados de un trabajo de tuning + config PEFT (sin enviar) ===")
print("Estados posibles de un trabajo de tuning:")
for estado in types.JobState:
    print(" ", estado)

dataset = types.TuningDataset(examples=examples)
config = types.CreateTuningJobConfig(
    tuning_mode=types.TuningMode.TUNING_MODE_PEFT_ADAPTER,
    adapter_size=types.AdapterSize.ADAPTER_SIZE_FOUR,
    epoch_count=5,
    tuned_model_display_name="clasificador-errores-cliente",
)

print("\ntuning_mode:", config.tuning_mode)
print("adapter_size:", config.adapter_size)
print("epoch_count:", config.epoch_count)
print("(configuración armada; no se envió ningún trabajo)")
