# Justificación Tecnológica y Requerimientos Visuales

Para presentar los análisis de la **Liga MX** de forma clara y responsiva, se implementa una arquitectura desacoplada **FastAPI (Backend REST) + React (Frontend SPA)**:

## 1. Desacoplamiento ante latencia de agentes

La ejecución secuencial de `DataAgent`, `AnalysisAgent` y `ExplanationAgent` sobre OpenRouter toma varios segundos por jornada. Separar el backend REST del cliente React permite mostrar indicadores de carga claros, persistir los resultados en `database/liga_mx.db` y aplicar filtros instantáneos en el navegador sin volver a consumir cuotas de API ni tokens de LLM.

## 2. Cobertura completa de consultas solicitadas

La interfaz permite consultar y filtrar por:

- **Liga** (`Liga MX`)
- **Jornada/Semana**
- **Partidos**
- **Equipos**
- **Fecha del partido**
- **Probabilidad de victoria local**
- **Probabilidad de empate**
- **Probabilidad de victoria visitante**
- **Nivel de confianza** (`Alta`, `Media`, `Baja`)
- **Explicación generada con ayuda del LLM**

## 3. Estructura de tarjeta por partido

Cada encuentro renderiza exactamente el formato de salida requerido:

- Encabezado con equipos enfrentados.
- Desglose porcentual que suma `100%`.
- Etiqueta de confianza.
- Bloque narrativo de análisis.