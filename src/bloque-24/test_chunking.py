from langchain_text_splitters import (
    CharacterTextSplitter,
    RecursiveCharacterTextSplitter,
)

# 1. texto de prueba con tres ideas técnicas distintas
texto = (
    "El cliente reintenta hasta 3 veces ante un TimeoutError, con espera"
    " creciente entre intento e intento.\n\n"
    "Los errores de autenticación nunca se reintentan: fallan de inmediato con"
    " un ValueError, sin ninguna espera.\n\n"
    "El costo de cada llamada se acumula en una variable de sesión mientras el"
    " programa sigue corriendo."
)

print(f"Longitud total del texto: {len(texto)} caracteres\n")

# 2. estrategia 1: tamaño fijo (CharacterTextSplitter)
splitter_fijo = CharacterTextSplitter(
    separator="",
    chunk_size=110,
    chunk_overlap=0,
)

chunks_fijo = splitter_fijo.split_text(texto)

print(
    f"=== Estrategia 1: Tamaño fijo ({len(chunks_fijo)} chunks generados) ==="
)
for i, chunk in enumerate(chunks_fijo):
    print(f"--- chunk {i} ({len(chunk)} caracteres ---")
    print(chunk)
    print()
    
# 3. Estrategia 2: Chunking recursivo (RecursiveCharacterTextSplitter)
splitter_recursivo = RecursiveCharacterTextSplitter(
    chunk_size=110,
    chunk_overlap=20,
)

chunks_recursivo = splitter_recursivo.split_text(texto)

print(
    f"=== Estrategia 2: Recursivo ({len(chunks_recursivo)} chunks generados)"
    " ==="
)

for i, chunk in enumerate(chunks_recursivo):
    print(f"--- chunk {i} ({len(chunk)} caracteres) ---")
    print(chunk)
    print()
    
    