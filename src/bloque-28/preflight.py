from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] 
VECTORSTORE_DIR = ROOT / "src" / "bloque-27" / "vectorstore"
GITIGNORE_PATH = ROOT / ".gitignore"

def preflight_check(persist_directory: Path, gitignore_path: Path):
    """Confirma, sin llamar a ninguna API, que lo basico del flujo esta en orden.""" 
    problemas = [] 
    if not persist_directory.is_dir(): 
        problemas.append(f"{persist_directory} no existe: corriste la indexacion?") 
  
    if gitignore_path.exists(): 
        contenido = gitignore_path.read_text(encoding="utf-8") 
        ruta_relativa = persist_directory.relative_to(ROOT).as_posix() 
        if persist_directory.name not in contenido and ruta_relativa not in contenido: 
            problemas.append(f"{ruta_relativa}/ no esta en {gitignore_path.name}") 
    else: 
        problemas.append(f"no existe {gitignore_path.name} en este proyecto") 
    return problemas

if __name__ == "__main__":
    problemas = preflight_check(VECTORSTORE_DIR, GITIGNORE_PATH)
    if problemas:
        print("Preflight con problemas:")
        for problema in problemas:
            print(" -", problema)
    else:
        print("Preflight OK: la carpeta del indice existe y esta en .gitignore")

