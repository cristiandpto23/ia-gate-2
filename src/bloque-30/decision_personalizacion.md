# Decision de personalizacion

## 1. El problema
El asistente de la clínica odontológica necesita responder consultas con precios, horarios y convenios actualizados, y a la vez clasificar mensajes de pacientes en un formato JSON consistente.

## 2. Resultado del metodo de decision
- RAG: 5 puntos
- PEFT: 3 puntos
- Fine-tuning completo: 1 puntos

## 3. Tecnica elegida y por que
Elijo **RAG** porque obtuvo el mayor puntaje (5 puntos) y resuelve el problema principal del asistente: mantener la información de la clínica actualizada indexando documentos nuevos, sin necesidad de etiquetar un dataset grande ni reentrenar el modelo [1].

## 4. Que necesitaria para ejecutarla
Actualmente cuento con [6] documentos de la clínica indexados en Chroma y me faltan [5] documentos por agregar (por ejemplo, convenios o tarifas actualizadas) para completar el corpus [1, 2].
