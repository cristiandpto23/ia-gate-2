import os 
from importlib.metadata import version, PackageNotFoundError 
from pathlib import Path 
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2] 
load_dotenv(ROOT / ".env")

# 1 verificar paquete y api key
try:
    print("google-genai instalado, versión:", version("google-genai"))
except PackageNotFoundError:
    raise SystemExit("Falta la librería. Ejecuta: pip install google-genai python-dotenv")

if os.environ.get("GEMINI_API_KEY"):
    print("GEMINI_API_KEY detectada")
else:
    raise SystemExit('Falta GEMINI_API_KEY. Agrégala al archivo ".env" de tu proyecto.')

# 2 inspección de tipos reales del SDK (sin llamar a la API) 
try: 
    from google.genai import types 
except ImportError: 
    raise SystemExit("No se pudo importar google.genai. Ejecuta: pip install google-genai") 

try: 
    print("\nModos de tuning disponibles:") 
    for modo in types.TuningMode: 
        print(" ", modo) 
        print("\nTamaños de adapter disponibles (solo aplica a PEFT):") 
    for tamanio in types.AdapterSize: 
        print(" ", tamanio) 
except AttributeError as e: 
    raise SystemExit( f"Tu versión del SDK no expone este tipo: {e}. Actualiza con: pip install -U google-genai" )

# 3 campos de configuración del trabajo de tuning 
print("\nCampos de configuración:") 
for campo in ["epoch_count", "learning_rate_multiplier", "batch_size"]: 
    try: 
        descripcion = types.CreateTuningJobConfig.model_fields[campo].description 
        print(campo, "->", descripcion) 
    except KeyError: 
        print(campo, "->; este campo no existe en tu versión del SDK")