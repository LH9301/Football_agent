# Asistente Inteligente de Análisis Deportivo — Liga MX

Sistema completo de análisis predictivo para partidos de la **Liga MX** que combina ingeniería de características libre de fuga temporal (*leakage-free*), un modelo estadístico supervisado de **Regresión Logística Multinomial** y una arquitectura **multi-agente** sobre OpenRouter, presentado a través de una interfaz web moderna en **React + Tailwind CSS** conectada a un backend en **FastAPI** y almacenamiento local en **SQLite**.

## Características Principales

* **Predicción Probabilística Calibrada:** Calcula exactamente las tres probabilidades mutuamente excluyentes (`Local`, `Empate`, `Visitante`) sumando `100.0%` mediante Regresión Logística Multinomial regularizada ($L_2$, Softmax), junto con un indicador de nivel de confianza (`Alta`, `Media`, `Baja`).

* **Ingeniería de Características sin Fuga Temporal:** Extrae ventanas móviles de las últimas 5 jornadas, rendimiento diferenciado por condición (`local` vs `visitante`) y balance de enfrentamientos directos (*Head-to-Head*) calculados estrictamente con datos previos a la fecha de cada encuentro.

* **Arquitectura Multi-Agente con Respaldo Resiliente:**

  * **`DataAgent`:** Integra datos en tiempo real desde Live Score API (`competition_id=45`) y caché persistente de Sportmonks, audita campos faltantes y construye el vector de entrada.

  * **`AnalysisAgent`:** Ejecuta el modelo entrenado (`multinomial_logreg_v1.joblib`) y determina los impulsores estadísticos clave.

  * **`ExplanationAgent`:** Traduce las probabilidades e indicadores verificados a explicaciones claras en español, incorporando respaldo determinístico ante límites de cuota (`HTTP 429`) en proveedores gratuitos de LLM.

* **Panel Interactivo por Jornada:** Permite filtrar por jornada/semana, equipo normalizado de Liga MX o fecha específica (`YYYY-MM-DD`), visualizando barras proporcionales de probabilidad y registros históricos persistidos en SQLite.

## Arquitectura y Estructura del Proyecto

```
football_assitant/
├── backend/
│   ├── agents/                  # Orquestador y agentes especializados (Data, Analysis, Explanation)
│   ├── api/                     # Endpoints REST en FastAPI (/health, /teams, /rounds/{round}/predictions)
│   ├── models/                  # Entrenamiento, evaluación y predictor de Regresión Logística Multinomial
│   ├── prompts/                 # Prompts del sistema desacoplados en archivos .txt
│   ├── repositories/            # Caché SQLite y repositorio híbrido de datos deportivos
│   ├── services/                # Clientes HTTP (Live Score API, Sportmonks), ETL y Feature Builder
│   └── main.py                  # Punto de entrada de la aplicación FastAPI
├── data/
│   ├── raw/                     # Datasets históricos originales
│   └── processed/               # Dataset limpio y normalizado (cleaned_liga_mx.csv)
├── database/
│   └── liga_mx.db               # Base de datos SQLite (matches, api_team_stats_cache, prediction_logs)
├── docs/                        # Documentación técnica, reporte de evaluación JSON y capturas
├── frontend/
│   └── src/
│       ├── components/          # FilterBar.jsx, MatchCard.jsx
│       ├── pages/               # RoundDashboardPage.jsx
│       └── services/            # apiClient.js
├── tests/                       # Pruebas unitarias con pytest (pipeline sin fuga temporal y calibración)
├── .env.example                 # Plantilla de variables de entorno (sin credenciales reales)
├── pytest.ini                   # Configuración de rutas de prueba
└── requirements.txt             # Dependencias de Python

```

## Evaluación del Modelo Estadístico

El modelo fue validado mediante partición cronológica **80% entrenamiento / 20% prueba fuera de muestra** (*out-of-sample*) descartando las primeras 30 jornadas de calentamiento, superando al predictor base uniforme (`33.33%` por clase):

| Métrica | Modelo Multinomial LogReg | Baseline Uniforme | Resultado | 
| ----- | ----- | ----- | ----- | 
| **Accuracy (Exactitud)** | **47.47%** (`0.4747`) | 33.33% (`0.3333`) | Supera el azar en +14.14 pts | 
| **Log-Loss Multiclase** | **1.0487** | 1.0986 | Probabilidades calibradas | 
| **Multiclass Brier Score** | **0.6307** | 0.6667 | Menor error cuadrático | 

El reporte completo con los coeficientes aprendidos se encuentra en `docs/model_evaluation_report.json`.

## Instalación y Ejecución Local

### 1. Clonar el repositorio y configurar variables de entorno

```
git clone <URL_DEL_REPOSITORIO>
cd football_assitant
cp .env.example .env

```

Edita el archivo `.env` con tus credenciales reales (este archivo está excluido en `.gitignore`):

```
OPENROUTER_API_KEY=tu_clave_openrouter
LIVESCORE_API_KEY=tu_key_livescore
LIVESCORE_API_SECRET=tu_secret_livescore
LIVESCORE_BASE_URL=https://livescore-api.com/api-client
SPORTMONKS_API_TOKEN=tu_token_sportmonks
SPORTMONKS_BASE_URL=https://api.sportmonks.com/v3/football
LIGA_MX_LIVESCORE_ID=45
LIGA_MX_SPORTMONKS_SEASON_ID=
SQLITE_DB_PATH=database/liga_mx.db

```

### 2. Configurar e iniciar el Backend (FastAPI)

```
python -m venv venv
# Windows (Git Bash):
source venv/Scripts/activate

pip install -r requirements.txt

```

*(Opcional)* Reconstruir la base de datos SQLite y reentrenar el modelo:

```
python -m backend.services.build_database
python -m backend.models.train_and_evaluate

```

Iniciar el servidor API en el puerto `8000`:

```
uvicorn backend.main:app --reload --port 8000

```

* Documentación interactiva Swagger UI: `http://localhost:8000/docs`

### 3. Configurar e iniciar el Frontend (React + Vite + Tailwind CSS)

En una segunda terminal:

```
cd frontend
npm install
npm run dev

```

Abre la aplicación web en **`http://localhost:5173`**.

## Pruebas Unitarias

Para ejecutar la suite de validación automatizada (normalización de clubes de Liga MX, cálculo libre de fuga temporal, suma exacta al 100% de probabilidades y umbrales de confianza):

```
pytest -v

```

## Deslindamiento de responsabilidad

No nos hacemos responsables ante nada, ya que el modelo usado para la predicción es muy básico.