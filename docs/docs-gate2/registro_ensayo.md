# Registro del ensayo funcional — Gate 2
**Proyecto:** Asistente Centro Odontológico Perla del Norte  
**Fecha:** 2026-12-10

## Hallazgos y correcciones durante la integración y verificación
1. **Ruta de `vectorstore/` en evaluación de recuperación (`evaluacion_recuperacion.py`):**
   - **Encontrado:** la primera corrida arrojó `precision: 0.000` y `recall: 0.000` porque `VECTORSTORE_DIR` no apuntaba a la raíz del proyecto y abría un índice vacío.
   - **Corregido:** se ajustó la ruta a la raíz (`vectorstore/`, 63 chunks) y se agregó verificación de colección no vacía.
   - **Resultado:** `k=3` obtuvo `precision: 0.833` y `recall: 0.944`; `k=5` obtuvo `precision: 0.800` y `recall: 0.944` (guardado en `docs/docs-gate2/resultados_evaluacion.txt`).

2. **Actualización incremental del índice (`indexar_corpus.py`):**
   - **Encontrado:** los IDs usaban un contador global secuencial y el script reconstruía todo con `shutil.rmtree`.
   - **Corregido:** se generaron IDs explícitos locales por archivo (`horarios.md_0`, etc.) y se implementó `actualizar_documento(nombre_archivo)`.
   - **Resultado:** al ejecutar `python indexar_corpus.py horarios.md`, se actualizaron solo los 8 chunks de ese archivo manteniendo 63 chunks totales.

3. **Gobernanza y versionado (`matriz_riesgos.py` y `registro_prompts.py`):**
   - **Encontrado:** la matriz inicial replicaba los ejemplos genéricos de clase sin puntos de supervisión humana y `registro_prompts.py` lanzó `IndexError` al calcular el `diff`.
   - **Corregido:** se reemplazó por 6 riesgos reales de Perla del Norte con punto de supervisión obligatorio en todos los `ALTO`/`CRITICO`, y se corrigió el índice del `diff` entre `v1` (`cdb4f3b5ccc3`) y `v2` (`ed2e1c98e3d6`).

4. **Verificación final del pipeline y pruebas automatizadas (`ensayo_gate2.py` y `test_gate2.py`):**
   - **`python ensayo_gate2.py`:** todas las verificaciones pasaron. Se confirmó el filtrado de contexto comprometido (1 documento descartado con rechazo seguro), el aislamiento del `trace_id` por consulta (`None` fuera de contexto) y el registro estructurado sin PII.
   - **`python -m pytest test_gate2.py -v`:** `4 passed in 12.32s` (`test_1_pipeline_sin_excepciones`, `test_2_respuesta_cita_fuente`, `test_3_logs_sin_contenido_crudo` y `test_4_supervision_pausa_y_reanuda`).
