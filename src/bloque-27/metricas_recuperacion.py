# metricas recuperacion: precision@k, recall@k y F1
# solo python estandar: no hay que instalar librerías ni API key

def precision_at_k(ids_recuperados, ids_relevantes):
    """Fracción de los ids recuperados que de verdad son relevantes."""
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_recuperados)

def recall_at_k(ids_recuperados, ids_relevantes):
    """Fracción de los ids relevantes que efectivamente se recuperaron."""
    acertados = [i for i in ids_recuperados if i in ids_relevantes]    
    return len(acertados) / len(ids_relevantes)

def f1(precision, recall):
    """Media armónica de precisión y recall."""
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall) 


# Datos de partida: corpus de 5 documentos, un chunk por documento
corpus = {
    "doc0": ( 
        "El cliente reintenta hasta 3 veces ante un TimeoutError, con espera" 
        " creciente." 
    ), 
    "doc1": ( 
        "Los errores de autenticacion nunca se reintentan: fallan de inmediato" 
        " con un ValueError." 
    ), 
    "doc2": ( 
        "El costo de cada llamada se calcula a partir de totalTokenCount y la" 
        " tarifa vigente por cada 1000 tokens." 
    ), 
    "doc3": ( 
        "El agente de la Unidad 2.4 decide por si mismo que herramienta usar," 
        " segun la descripcion de cada una." 
    ), 
    "doc4": ( 
        "Las pruebas unitarias del cliente usan mocks, de forma que la suite" 
        " completa corre en menos de un segundo." 
    ),
}

pregunta = "que hace el cliente si una llamada tarda demasiado?"
ids_relevantes = {"doc0"} # etiquetado a mano: solo doc0 responde a la pregunta
ids_recuperados = ["doc2", "doc0", "doc4"] # lo que devolvió el retriever con k=3
ranked = ["doc2", "doc4", "doc0", "doc1", "doc3"] # ranking completo, de más a menos

# 1. precision y recall con k=3
print("precision@3:", precision_at_k(ids_recuperados, ids_relevantes))
print("recall@3:", recall_at_k(ids_recuperados, ids_relevantes))

# 2. el trade-off al variar k
print()
for k in range(1, 6):
    sub = ranked[:k]
    p = precision_at_k(sub, ids_relevantes)
    r = recall_at_k(sub, ids_relevantes)
    print(f"k={k}: precision={p:.3f} recall={r:.3f} recuperados={sub}")
    
# 3. F1 para cada k
print()
for k in range(1, 6):
    sub = ranked[:k]
    p = precision_at_k(sub, ids_relevantes)
    r = recall_at_k(sub, ids_relevantes)
    print(f"k={k}: F1={f1(p, r):.3f}")