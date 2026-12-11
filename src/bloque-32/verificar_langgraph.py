import sys
from importlib.metadata import PackageNotFoundError, version

print("Python:", sys.version.split())
for paquete in ["langgraph", "langgraph-checkpoint-sqlite"]:
    try:
        print(paquete + ":", version(paquete))
    except PackageNotFoundError:
        print(paquete + ": NO instalado")

from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt

print("imports de la leccion: ok")
