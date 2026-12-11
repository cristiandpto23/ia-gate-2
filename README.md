# Servicio IA Modular con RAG — Centro Odontológico Perla del Norte (Gate 2)

Servicio RAG en Python para responder consultas de pacientes del Centro Odontológico Perla del Norte a partir de su base de conocimiento en Markdown, con citación obligatoria de fuentes, filtro anti-inyección de prompt, observabilidad estructurada con `trace_id` en disco, telemetría de latencia y costo estimado, y punto de supervisión humana con LangGraph.

## Requisitos

- Python 3.12 o superior (compatible con Python 3.10+).
- Una clave de API de Gemini (`GEMINI_API_KEY`).

## Configuración

Los ejemplos incluyen comandos para PowerShell en Windows y para una shell de Linux.

1. Clona el repositorio y entra en su carpeta raíz.
2. Crea y activa un entorno virtual (opcional si usas `uv`). En PowerShell:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   En Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Instala las dependencias del proyecto con `pip` (el comando es igual en PowerShell y Linux):

   ```powershell
   python -m pip install -r requirements.txt
   ```

   O con `uv`:

   ```powershell
   uv sync
   ```

4. Copia `.env.example` a `.env` y agrega tu clave de Gemini:

   ```env
   GEMINI_API_KEY=tu_clave_de_gemini
   ```

   No compartas ni subas `.env`; está excluido de Git junto con `.venv/` y `vectorstore/`.

## Uso paso a paso

Con el entorno virtual activo y desde la raíz del proyecto:

### 1. Indexar el corpus en Chroma
Construye el índice vectorial persistido en `vectorstore/` a partir de los documentos en `data/knowledge_base/`:

```powershell
python indexar_corpus.py
```

Para actualizar incrementalmente un único archivo modificado sin reconstruir todo el índice:

```powershell
python indexar_corpus.py horarios.md
```

### 2. Ejecutar el servicio RAG de punta a punta
Reconecta el índice persistido (sin reconstruirlo), ejecuta una consulta real con citas de fuente, guarda las trazas JSON con `trace_id` en `logs/auditoria.jsonl` y valida el punto de supervisión humana (`interrupt()` / `Command`):

```powershell
python servicio_rag.py
```

### 3. Medir latencia y costo por consulta
Ejecuta la batería de consultas de telemetría sobre `vectorstore/` (comparando distintos valores de `k`) y guarda los tiempos por etapa, consumo de tokens y `costo_estimado_usd` en `registros_latencia_costo.jsonl`:

```powershell
python registro_rag.py
```

### 4. Verificación funcional y pruebas automatizadas
Para correr el ensayo funcional con modelo simulado (sin consumo de cuota):

```powershell
python ensayo_gate2.py
```

Para validar los cuatro criterios no compensables del Gate 2 sobre el servicio real:

```powershell
python -m pytest test_gate2.py -v
```

### 5. Evaluación de recuperación, decisión y gobernanza
Scripts de soporte para evaluación sobre el corpus, decisión de personalización y control de riesgos/prompts:

```powershell
python docs/docs-gate2/evaluacion_recuperacion.py
python docs/docs-gate2/decision.py
python docs/docs-gate2/matriz_riesgos.py
python docs/docs-gate2/registro_prompts.py
```

## Estructura

```text
.
├── indexar_corpus.py               # Chunking, embeddings, persistencia y actualización incremental en vectorstore/
├── servicio_rag.py                 # Servicio RAG, filtro anti-inyección, logs y supervisión humana
├── registro_rag.py                 # Telemetría de latencia por etapa, tokens y costo estimado
├── ensayo_gate2.py                 # Ensayo funcional del pipeline sin consumo de API
├── test_gate2.py                   # Suite pytest de los 4 criterios no compensables
├── logs/
│   └── auditoria.jsonl             # Trazas estructuradas correlacionadas por trace_id
├── registros_latencia_costo.jsonl  # Registro operativo de tiempos, tokens y costo en USD
├── data/
│   └── knowledge_base/             # Corpus Markdown de la clínica (horarios, citas, urgencias, etc.)
├── docs/
│   └── docs-gate2/
│       ├── decision.py                 # Matriz de 5 preguntas y generador de decisión de personalización
│       ├── decision_personalizacion.md # Fundamentación de RAG frente a fine-tuning y PEFT
│       ├── evaluacion_recuperacion.py  # Evaluación precision@k y recall@k sobre el corpus (k=3 y k=5)
│       ├── resultados_evaluacion.txt   # Resultados guardados de la última evaluación
│       ├── matriz_riesgos.py           # Matriz de riesgos con sensibilidad y puntos de supervisión
│       ├── registro_prompts.py         # Historial versionado de prompts con huella SHA-256 y diff
│       └── registro_ensayo.md          # Registro de hallazgos, correcciones y verificación final
├── src/                            # Módulos y prácticas de bloques anteriores
├── .env.example                    # Plantilla de configuración local
├── pyproject.toml                  # Metadatos y dependencias del paquete
└── requirements.txt                # Instalación reproducible con pip
```
