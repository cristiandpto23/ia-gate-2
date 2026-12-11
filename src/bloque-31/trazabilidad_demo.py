import contextvars
import hashlib
import json
import logging
import sys
import uuid
from importlib.metadata import PackageNotFoundError, version



# PASO 1 - Verificación del entorno (sin API Key)

print("=== PASO 1: verificacion del entorno ===")
try:
    print("langchain-core instalado, versión", version("langchain-core"))
except PackageNotFoundError:
    raise SystemExit("Falta la librería. Ejecuta: pip install langchain-core")

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.documents import Document
from langchain_core.language_models.fake import FakeListLLM
from langchain_core.retrievers import BaseRetriever
from langchain_core.runnables import RunnableLambda

print("Importaciones correctas\n")


# PASO 2 - Logs estructurados en JSON (JsonFormatter)

class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "msg": record.getMessage(),
        }
        if hasattr(record, "trace_id"):
            payload["trace_id"] = record.trace_id
        if hasattr(record, "extra_data"):
            payload.update(record.extra_data)
        return json.dumps(payload, ensure_ascii=False)

logger = logging.getLogger("rag_pipeline")
logger.setLevel(logging.INFO)
stream_handler = logging.StreamHandler(sys.stdout)
stream_handler.setFormatter(JsonFormatter())
logger.handlers = [stream_handler]
logger.propagate = False

print("=== PASO 2: logs estructurados en JSON ===")
logger.info(
    "consulta recibida",
    extra={"trace_id": "abc-123", "extra_data": {"pregunta_len": 42}},
)
logger.info(
    "documentos recuperados",
    extra={"trace_id": "abc-123", "extra_data": {"k": 4, "fuente_top": "manual.pdf"}},
)


# PASO 3 - Trace ID automático con contextvars + uuid

trace_id_var = contextvars.ContextVar("trace_id", default=None)

def sub_paso():
    print("  dentro de sub_paso, mismo trace_id sin pasarlo como argumento:", trace_id_var.get())

def procesar(pregunta):
    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:8])
    try:
        print("trace_id activo:", trace_id_var.get())
        sub_paso()
        return trace_id_var.get()
    finally:
        trace_id_var.reset(token)

print("\n=== PASO 3: contextvars + uuid ===")
trace_activo = procesar("cual es la politica de devoluciones")
print("fuera del contexto:", trace_id_var.get())


# PASO 4: Gobernanza en logs (huella en lugar de texto completo)

def huella(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]

print("\n=== PASO 4: huella de contenido sin exponer texto ===")
doc1 = "Politica de devoluciones: 30 dias desde la compra."
doc2 = "Politica de devoluciones: 30 dias desde la compra."
doc3 = "Politica de envios: 5 dias habiles a todo el pais."
print("doc1 huella:", huella(doc1), "longitud:", len(doc1))
print("doc2 huella:", huella(doc2), "longitud:", len(doc2))
print("doc3 huella:", huella(doc3), "longitud:", len(doc3))
print("doc1 == doc2 (mismo contenido)?", huella(doc1) == huella(doc2))


# PASO 5 - Callbacks de LangChain en cadena (run_id / parent_run_id)

class RetrieverFijo(BaseRetriever):
    documentos: list[Document] = []

    def _get_relevant_documents(self, query, *, run_manager=None):
        return self.documentos

class HandlerDeCadena(BaseCallbackHandler):
    def __init__(self):
        self.raiz = None
        self.eventos = []

    def on_chain_start(self, serialized, inputs, *, run_id, parent_run_id=None, **kwargs):
        if parent_run_id is None:
            self.raiz = run_id  # la cadena completa no tiene padre

    def on_retriever_start(self, serialized, query, *, run_id, parent_run_id=None, metadata=None, **kwargs):
        self.eventos.append(("retriever", parent_run_id, metadata))

    def on_llm_start(self, serialized, prompts, *, run_id, parent_run_id=None, metadata=None, **kwargs):
        self.eventos.append(("llm", parent_run_id, metadata))

print("\n=== PASO 5: jerarquia de callbacks y metadata en cadena ===")
docs = [Document(page_content="Politica de devoluciones: 30 dias.", metadata={"fuente": "manual.pdf"})]
retriever = RetrieverFijo(documentos=docs)
a_contexto = RunnableLambda(lambda documentos: documentos[0].page_content)
llm = FakeListLLM(responses=["Esta es una respuesta simulada, sin llamar a ninguna API real."])
cadena = retriever | a_contexto | llm

handler = HandlerDeCadena()
respuesta = cadena.invoke(
    "cual es la politica de devoluciones",
    config={"callbacks": [handler], "metadata": {"trace_id": trace_activo}},
)

for etapa, padre, metadata in handler.eventos:
    print(f"{etapa}: hijo de la cadena = {padre == handler.raiz}, trace_id = {metadata['trace_id']}")

print("respuesta:", respuesta)
