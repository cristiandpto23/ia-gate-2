
# Servicio IA Modular con RAG — Centro Odontológico Perla del Norte (Gate 2)

Servicio RAG en Python para responder consultas de pacientes del Centro Odontológico Perla del Norte a partir de su base de conocimiento en Markdown, con citación obligatoria de fuentes, filtro anti-inyección de prompt, observabilidad estructurada con `trace_id`, registro de consumo de tokens y punto de supervisión humana con LangGraph.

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

   No compartas ni subas `.env`; está excluido de Git junto con `vectorstore/`.

## Uso paso a paso

Con el entorno virtual activo y desde la raíz del proyecto:

### 1. Indexar el corpus en Chroma
Construye el índice vectorial persistido en `vectorstore/` a partir de los documentos en `data/knowledge_base/`:

```powershell
python indexar_corpus.py
```

### 2. Ejecutar el servicio RAG de punta a punta
Reconecta el índice persistido (sin reconstruirlo), ejecuta una consulta real con citas de fuente y trazas JSON (`trace_id`), y valida el punto de supervisión humana (`interrupt()` / `Command`):

```powershell
python servicio_rag.py
```

### 3. Verificación funcional y pruebas automatizadas
Para correr el ensayo funcional con modelo simulado (sin consumo de cuota):

```powershell
python ensayo_gate2.py
```

Para validar los cuatro criterios no compensables del Gate 2 sobre el servicio real:

```powershell
python -m pytest test_gate2.py -v
```

## Estructura

```text
.
├── indexar_corpus.py          # Chunking, embeddings y persistencia en vectorstore/
├── servicio_rag.py            # Servicio RAG integrado, filtro anti-inyección, logs y supervisión humana
├── ensayo_gate2.py            # Ensayo funcional del pipeline sin consumo de API
├── test_gate2.py              # Suite pytest de los 4 criterios no compensables
├── data/
│   └── knowledge_base/        # Corpus Markdown de la clínica (horarios, citas, urgencias, etc.)
├── docs/                      # Documentación, métricas, decisión de personalización y matriz de riesgos
├── src/                       # Módulos y prácticas de bloques anteriores
├── .env.example               # Plantilla de configuración local
├── pyproject.toml             # Metadatos y dependencias del paquete
└── requirements.txt           # Instalación reproducible con pip
```
