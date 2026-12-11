# Decision de personalizacion: Asistente Centro Odontologico Perla del Norte

## 1. El problema
El asistente de atencion a pacientes debe responder con precision sobre horarios, protocolos de urgencias, cuidados post-procedimiento, citas y convenios vigentes de la clinica sin inventar datos clinicos ni telefonos de contacto. El modelo base no conoce esta informacion interna y los datos operativos cambian periodicamente.

## 2. Resultado del metodo de decision
- RAG: 5 puntos (`informacion_cambia_seguido=True` [+3], `presupuesto_limitado_o_iterar_rapido=True` [+2])
- PEFT: 1 punto (`presupuesto_limitado_o_iterar_rapido=True` [+1])
- Fine-tuning completo: 0 puntos

Ganadora clara: RAG.

## 3. Tecnica elegida y por que
Elijo **RAG**. El puntaje dio un ganador claro sin empate porque la carencia principal es conocimiento interno y actualizable de la clinica (horarios, convenios como Mantos Blancos/INJUV y canales de citas/urgencias), no un problema de estilo ni de formato JSON. Ademas, RAG permite actualizar un documento modificado en segundos reindexando en Chroma sin reentrenar parametros ni etiquetar un dataset de entrenamiento. Descarto fine-tuning completo y PEFT porque memorizar hechos cambiantes en los pesos es costoso y propenso a desactualizacion.

## 4. Que necesitaria para ejecutarla
- **Corpus indexado:** los **6 archivos Markdown** actuales en `data/knowledge_base/` (`citas.md`, `cuidados.md`, `horarios.md`, `pagos_seguros.md`, `servicios.md`, `urgencias.md`), particionados en chunks persistidos en `vectorstore/` sin necesidad de ejemplos etiquetados de entrenamiento.
- **Mantenimiento:** reindexacion incremental con IDs explicitos (`indexar_corpus.py`) cada vez que cambie cualquiera de los 6 documentos o se incorpore un nuevo convenio o servicio.
