# Límites de autonomía: Agente de Logística y Envíos

## Herramientas y nivel de riesgo

- **consultar_estado_envio_con_historial**: bajo (solo lectura; consulta información existente y no altera ningún estado).
- **calcular_costo_envio**: bajo (solo lectura y cálculo matemático; no produce efectos externos ni altera registros).
- **generar_reembolso**: alto (escritura irreversible; transfiere fondos económicos y no se puede deshacer de forma automática). 

## Herramientas que requieren aprobación humana

- **generar_reembolso**: requiere aprobación interactiva obligatoria (`esperar_aprobacion`) antes de ejecutarse, debido a su naturaleza irreversible y al impacto financiero directo. Si no hay confirmación explícita o expira el tiempo límite, la acción se cancela.

## Revisión de trazas

- **Frecuencia**: revisión semanal de una muestra de interacciones en `trazas_agente.jsonl`, con auditoría del 100% de las invocaciones a `generar_reembolso`.

- **Qué se busca**:
    1. Herramientas invocadas en bucle repetitivo con argumentos similares. 
    2. Invocaciones a herramientas de riesgo alto ejecutadas sin registro previo de aprobación humana.
    3. Respuestas finales que presenten información o datos no respaldados por las observaciones de las herramientas.

## Qué hacer ante un comportamiento inesperado 

1. **Desactivar la herramienta afectada**: remover temporalmente `generar_reembolso` de las herramientas activas del agente.
2. **Revisar el prompt del sistema**: reforzar las instrucciones sobre cuándo sugerir o no la acción y delimitar el rol del agente.
3. **Ajustar la descripción de la herramienta**: clarificar el `docstring` y esquemas de parámetros para evitar selecciones erróneas del modelo.
4. **Validar con pruebas y trazas**: simular escenarios en staging verificando `trazas_agente.jsonl` antes de reactivar la herramienta en producción.