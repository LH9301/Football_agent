# Patrón 1: Repository (*Repositorio Híbrido con Caché*)

## 1. Nombre
**Repository Pattern**.

## 2. Problema que resuelve

Evita acoplar los agentes de IA y la lógica de negocio a las consultas SQL de SQLite o a los detalles de consumo de las APIs externas, además de proteger el límite estricto de **180 llamadas totales** de Sportmonks API mediante consulta previa a caché persistente.

## 3. Explicación de implementación

`HybridMatchRepository` actúa como punto único de acceso a los datos de la jornada. Primero consulta `LiveScoreClient` (cuota de 1,500 peticiones/día) para obtener partidos y tabla, y luego verifica en `SQLiteCacheStore` si las estadísticas avanzadas de Sportmonks ya existen para esa jornada antes de ejecutar una petición HTTP externa.

## 4. Clases / Componentes involucrados

- `HybridMatchRepository` (`football-assistant/backend/repositories/hybrid_match_repository.py`)
- `SQLiteCacheStore` (`football-assistant/backend/repositories/sqlite_cache_store.py`)
- `DataAgent` (`football-assistant/backend/agents/data_agent.py`)

## 5. Fragmento de código (`football-assistant/backend/repositories/hybrid_match_repository.py`)

```python
# Check local persistent cache before invoking Sportmonks API (180 total calls limit)

cached_standings_split = self.cache_store.get(
    f"sm_standings_{sportmonks_season_id}_{round_number}"
)

if not cached_standings_split:
    cached_standings_split = self.sportmonks_client.get_season_standings_split(
        sportmonks_season_id
    )
    self.cache_store.save(
        f"sm_standings_{sportmonks_season_id}_{round_number}",
        cached_standings_split
    )
```

### Justificación de su utilización

Centraliza la política de persistencia y ahorro de cuota en un solo componente; si en el futuro se migra SQLite a PostgreSQL, los agentes no requieren modificaciones.

---

# Patrón 2: Adapter (*Adaptadores de Clientes Externos REST*)

## 1. Nombre

**Adapter Pattern**.

## 2. Problema que resuelve

Cada proveedor externo exige contratos HTTP incompatibles:

- Live Score API requiere autenticación por parámetros `key` y `secret` únicamente vía `GET`.
- Sportmonks utiliza `api_token` con parámetros `include` y campos nulos en Liga MX.
- OpenRouter requiere peticiones `POST` con historial de mensajes y metadatos temporales.

## 3. Explicación de implementación

Cada cliente encapsula la traducción de parámetros, cabeceras, manejo de errores HTTP y normalización de respuesta hacia métodos de dominio limpios en Python.

## 4. Clases / Componentes involucrados

- `LiveScoreClient` (`football-assistant/backend/services/livescore_client.py`)
- `SportmonksClient` (`football-assistant/backend/services/sportmonks_client.py`)
- `OpenRouterClient` (`football-assistant/backend/agents/openrouter_client.py`)

## 5. Fragmento de código (`football-assistant/backend/services/sportmonks_client.py`)

```python
def get_team_advanced_profile(
    self,
    team_id: str,
    season_id: str
) -> Dict[str, Any]:

    # Adapt Sportmonks nested includes into a normalized Liga MX team dictionary
    params: Dict[str, Any] = {
        "include": "statistics;sidelined",
        "filters": f"teamStatisticSeasons:{season_id}"
    }

    raw_payload: Dict[str, Any] = self._execute_get(
        f"teams/{team_id}",
        params
    )

    return self._normalize_liga_mx_fields(raw_payload)
```

### Justificación de su utilización

Aísla los cambios de versión o estructura JSON de terceros y garantiza que los atributos no cubiertos en Liga MX por Sportmonks no rompan el flujo analítico.

---

# Patrón 3: Facade (*Fachada de Orquestación Multi-Agente*)

## 1. Nombre

**Facade Pattern**.

## 2. Problema que resuelve

Ejecutar el análisis de una jornada implica coordinar cuatro subsistemas independientes:

- Extracción y limpieza de datos (`DataAgent`).
- Inferencia estadística con Regresión Logística (`AnalysisAgent`).
- Generación narrativa con LLM (`ExplanationAgent`).
- Registro en base de datos (`prediction_logs`).

Exponer esta secuencia directamente en los endpoints HTTP complicaría la capa web.

## 3. Explicación de implementación

`OrchestratorAgent` expone un único método de alto nivel (`run_round_pipeline`) que oculta la comunicación entre agentes, valida la continuidad de datos y entrega un diccionario consolidado listo para serializar como respuesta JSON.

## 4. Clases / Componentes involucrados

- `OrchestratorAgent` (`football-assistant/backend/agents/orchestrator.py`)
- `DataAgent`, `AnalysisAgent`, `ExplanationAgent` (`football-assistant/backend/agents/`)
- `routes.py` (`football-assistant/backend/api/routes.py`)

## 5. Fragmento de código (`football-assistant/backend/agents/orchestrator.py`)

```python
def run_round_pipeline(
    self,
    livescore_comp_id: str,
    sportmonks_season_id: str,
    round_number: str,
    sportmonks_team_ids: List[str]
) -> Dict[str, Any]:

    # Coordinate ingestion, statistical inference,
    # explanation, and persistence behind one interface

    prepared_bundle: Dict[str, Any] = (
        self.data_agent.prepare_round_dataset(
            livescore_comp_id=livescore_comp_id,
            sportmonks_season_id=sportmonks_season_id,
            round_number=round_number,
            sportmonks_team_ids=sportmonks_team_ids
        )
    )

    analyzed_matches: List[Dict[str, Any]] = (
        self.analysis_agent.analyze_round_matches(
            prepared_matches=prepared_bundle["matches"]
        )
    )
```

### Justificación de su utilización

Reduce el acoplamiento entre la API REST (`FastAPI`) y la lógica interna de los agentes, facilitando tanto la invocación desde la UI como desde scripts de prueba.

---

# Patrón 4: Dependency Injection & Factory (*Inyección de Dependencias y Ensamblador*)

## 1. Nombre

**Dependency Injection & Factory Method**.

## 2. Problema que resuelve

Instanciar clientes de API, conexiones a SQLite y artefactos `.joblib` dentro del constructor de cada agente impediría ejecutar pruebas unitarias sin consumir llamadas reales de API o tokens de OpenRouter.

## 3. Explicación de implementación

Todos los agentes reciben sus colaboradores (`hybrid_repository`, `statistical_predictor`, `cache_store`) mediante parámetros explícitos en `__init__`, mientras que la función fábrica `build_orchestrator` ensambla el grafo completo de objetos para producción.

## 4. Clases / Componentes involucrados

- `build_orchestrator` (`football-assistant/backend/api/routes.py`)
- `DataAgent`, `AnalysisAgent`, `OrchestratorAgent` (`football-assistant/backend/agents/`)

## 5. Fragmento de código (`football-assistant/backend/api/routes.py`)

```python
def build_orchestrator() -> OrchestratorAgent:
    # Assemble dependencies via dependency injection

    livescore_client = LiveScoreClient()

    sportmonks_client = SportmonksClient(
        max_calls_budget=180
    )

    cache_store = SQLiteCacheStore(
        sqlite_db_path=SQLITE_DB_PATH
    )

    hybrid_repo = HybridMatchRepository(
        livescore_client=livescore_client,
        sportmonks_client=sportmonks_client,
        cache_store=cache_store
    )

    predictor = LogisticRegressionPredictor(
        artifact_path=(
            "backend/models/artifacts/"
            "multinomial_logreg_v1.joblib"
        )
    )

    return OrchestratorAgent(
        data_agent=DataAgent(
            hybrid_repository=hybrid_repo,
            sqlite_db_path=SQLITE_DB_PATH
        ),
        analysis_agent=AnalysisAgent(
            statistical_predictor=predictor
        ),
        explanation_agent=ExplanationAgent(),
        sqlite_db_path=SQLITE_DB_PATH
    )
```

### Justificación de su utilización

Permite sustituir repositorios o predictores por objetos simulados (*mocks*) durante las pruebas automatizadas sin modificar el código productivo.