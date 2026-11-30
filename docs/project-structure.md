# Estructura / Directorio del Proyecto

```text
football-assistant/
├── README.md                                      # Guía de instalación, ejecución y evidencia
├── .gitignore                                     # Exclusión de .env, bases locales y cachés
├── .env.example                                   # Plantilla de variables de entorno sin secretos
├── requirements.txt                               # Dependencias de Python del backend y ML
├── backend/
│   ├── main.py                                    # Punto de entrada FastAPI y configuración CORS
│   ├── api/
│   │   └── routes.py                              # Endpoints REST (/health, /teams, /rounds, /history)
│   ├── agents/
│   │   ├── ModelsOR.py                            # Catálogo de modelos disponibles en OpenRouter
│   │   ├── NemotronOcelSM.py                      # Script base de referencia OpenRouter
│   │   ├── openrouter_client.py                   # Cliente HTTP reutilizable con metadatos de fecha
│   │   ├── orchestrator.py                        # Facade de coordinación entre agentes y BD
│   │   ├── data_agent.py                          # Ingesta, cálculo de features y auditoría de faltantes
│   │   ├── analysis_agent.py                      # Ejecución de Regresión Logística y confianza
│   │   └── explanation_agent.py                   # Generación de narrativa en español en UI
│   ├── services/
│   │   ├── livescore_client.py                    # Adaptador REST GET para Live Score API
│   │   ├── sportmonks_client.py                   # Adaptador REST GET con presupuesto de 180 calls
│   │   ├── historical_loader.py                   # Validación y carga inicial del CSV histórico
│   │   ├── build_database.py                      # Pipeline ETL de limpieza y carga hacia SQLite
│   │   └── feature_builder.py                     # Ingeniería de características sin fuga temporal
│   ├── repositories/
│   │   ├── sqlite_cache_store.py                  # Persistencia de respuestas de API en SQLite
│   │   └── hybrid_match_repository.py             # Coordinador de cuotas y caché entre ambas APIs
│   ├── models/
│   │   ├── logistic_regression_predictor.py       # Modelo de Regresión Logística Multinomial
│   │   ├── train_and_evaluate.py                  # División 80/20, Log Loss, Brier Score y guardado
│   │   └── artifacts/
│   │       └── multinomial_logreg_v1.joblib       # Modelo serializado entrenado con Liga MX
│   └── prompts/
│       ├── orchestrator_prompt.txt                # Prompt estructurado del Orquestador
│       ├── data_agent_prompt.txt                  # Prompt estructurado del Agente de Datos
│       ├── analysis_agent_prompt.txt              # Prompt estructurado del Agente de Análisis
│       └── explanation_agent_prompt.txt           # Prompt estructurado del Agente de Explicación
├── frontend/
│   ├── package.json                               # Dependencias React, Vite y Tailwind CSS
│   └── src/
│       ├── App.jsx                                # Componente raíz de la aplicación web
│       ├── services/
│       │   └── apiClient.js                       # Cliente HTTP hacia el backend FastAPI
│       ├── components/
│       │   ├── FilterBar.jsx                      # Filtros por liga, jornada, equipo y fecha
│       │   └── MatchCard.jsx                      # Tarjeta visual de probabilidades, confianza y análisis
│       └── pages/
│           └── RoundDashboardPage.jsx             # Tablero principal de partidos de la jornada
├── data/
│   ├── raw/
│   │   └── 2016-2022_liga_mx.csv                  # Dataset histórico original de Liga MX
│   └── processed/
│       └── cleaned_liga_mx.csv                    # Dataset limpio y normalizado generado por ETL
├── database/
│   ├── schema.sql                                 # Definición DDL de tablas e índices SQLite
│   └── liga_mx.db                                 # Base de datos SQLite generada localmente
├── tests/
│   └── test_prediction_pipeline.py                # Pruebas unitarias automatizadas con Pytest
└── docs/
    ├── api-analysis.md                            # Documentación técnica de Live Score y Sportmonks
    ├── league-selection.md                        # Ficha y justificación de la Liga MX
    ├── feature-selection.md                       # Justificación de variables predictivas
    ├── data-dictionary.md                         # Diccionario de datos y proceso ETL
    ├── architecture.md                            # Arquitectura multi-agente y flujo de datos
    ├── prompts.md                                 # Documentación consolidada de prompts
    ├── prediction-methodology.md                  # Formulación matemática de Regresión Logística
    ├── model_evaluation_report.json               # Métricas reproducibles en conjunto de prueba
    ├── ui-architecture.md                         # Diseño de interfaz y flujo frontend-backend
    ├── design-patterns.md                         # Patrones de diseño implementados
    ├── tech-stack.md                              # Tabla comparativa de tecnologías
    ├── project-structure.md                       # Estructura de directorios documentada
    └── screenshots/                               # Capturas de UI, ejecución y pruebas para entrega
```

## Descripción General

La solución está organizada bajo una arquitectura desacoplada **FastAPI + React**, separando claramente las responsabilidades de adquisición de datos, análisis predictivo, generación de explicaciones mediante LLM, persistencia y presentación visual.

### Backend

El directorio `backend/` concentra toda la lógica de negocio y procesamiento:

- **API REST (`api/`)**: expone los endpoints consumidos por la interfaz React.
- **Agentes (`agents/`)**: implementan la arquitectura multi-agente para recopilación de datos, análisis estadístico, generación de explicaciones y orquestación de procesos.
- **Servicios (`services/`)**: encapsulan el acceso a APIs externas y procesos ETL.
- **Repositorios (`repositories/`)**: gestionan la persistencia y la política de caché.
- **Modelos (`models/`)**: contienen el entrenamiento, evaluación y ejecución del modelo predictivo de Regresión Logística.
- **Prompts (`prompts/`)**: almacenan los prompts estructurados utilizados por los diferentes agentes.

### Frontend

El directorio `frontend/` contiene la aplicación React responsable de:

- Visualizar partidos de la jornada.
- Mostrar probabilidades de resultado.
- Presentar niveles de confianza.
- Renderizar análisis explicativos generados por IA.
- Aplicar filtros por liga, fecha, jornada y equipos.

### Datos y Persistencia

Los directorios `data/` y `database/` almacenan:

- Datos históricos originales.
- Datos procesados mediante ETL.
- Esquema relacional SQLite.
- Caché persistente de APIs.
- Historial de predicciones generadas.

### Documentación

El directorio `docs/` reúne toda la documentación técnica del proyecto:

- Arquitectura.
- Metodología predictiva.
- Patrones de diseño.
- Selección tecnológica.
- Ingeniería de características.
- Evaluación del modelo.
- Capturas y evidencias para la entrega final.

### Pruebas

El directorio `tests/` contiene pruebas automatizadas con **Pytest** que validan el correcto funcionamiento del pipeline completo de predicción.