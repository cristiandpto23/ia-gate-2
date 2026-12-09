from langchain_chroma import Chroma
from langchain_core.embeddings import DeterministicFakeEmbedding

corpus = [
    (
        "El cliente reintenta hasta 3 veces ante un TimeoutError, con espera"
        " creciente."
    ),
    (
        "Los errores de autenticación nunca se reintentan: fallan de inmedaito"
        " con un ValueError."
    ),
    (
        "El costo de cada llamada se calcula a partir de totalTokenCount y la"
        " tarifa vigente por cada 1000 tokens."
    ),
    (
        "El agente de la Unidad 2.4 decide por sí mismo que herramienta usar,"
        " según la descripción de cada una."
    ),
    (
        "Las pruebas unitarias del cliente usan mocks, de forma que la suite"
        " completa corre en menos de un segundo."
    ),
]
metadatas = [{"fuente": f"doc{i}.md"} for i in range(len(corpus))]

# embeddings de prueba: deterministas, sin red ni consumo de cuota
fake_emb = DeterministicFakeEmbedding(size=16)
vectorsstore_demo = Chroma.from_texts(
    corpus,
    embedding=fake_emb,
    metadatas=metadatas,
    collection_name="demo_similarity",
)

print("=== 1. similarity_searh ===")
resultados = vectorsstore_demo.similarity_search(
    "que pasa si la conexion tarda demasiado", k=3
)
for i, r in enumerate(resultados, 1):
    print(i, r.page_content[:55], "|", r.metadata)
    
print("\n=== 2. similarity_search with score ===")
resultados_con_score = vectorsstore_demo.similarity_search_with_score(
    "que pasa si la conexión tarda demasiado", k=3
)
for doc, score in resultados_con_score:
    # en chroma, menor distancia = mayor parecido
    print(round(score, 4), doc.page_content[:50])
    
print("\n=== 3. as_retriever (.invoke) ===")
retriever = vectorsstore_demo.as_retriever(search_kwargs={"k": 2})
resultados_ret = retriever.invoke("cuanto cuesta cada llamada")
for r in resultados_ret:
    print(r.page_content, "|", r.metadata)