### Flujo de Comunicación y Selección de Modelos (OpenRouter)

Para evitar que el LLM invente porcentajes y garantizar separación estricta de responsabilidades, el sistema divide el procesamiento en un flujo secuencial coordinado por `OrchestratorAgent` utilizando los modelos definidos en `ModelsOR.py` y el patrón de inyección de contexto temporal de `NemotronOcelSM.py`:

[Usuario / UI] 
      │ (Solicita análisis de Jornada N - Liga MX)
      ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ OrchestratorAgent (Modelo: nvidia/nemotron-3-ultra-550b-a55b:free)      │
└─────┬─────────────────────────────┬───────────────────────────────┬─────┘
      │ 1. Solicita datos           │ 2. Solicita probabilidades    │ 3. Solicita explicación
      ▼                             ▼                               ▼
┌───────────────────┐     ┌───────────────────────┐     ┌─────────────────────────┐
│    DataAgent      │     │    AnalysisAgent      │     │    ExplanationAgent     │
│ (Nemotron 3.5     │────▶│ (Regresión Logística  │────▶│ (Nemotron 3 Ultra /     │
│  Lightning)       │     │  + Nemotron 3.5 Light)│     │  Gemma 4 31B)           │
└───────────────────┘     └───────────────────────┘     └─────────────────────────┘
  • Live Score API          • LogisticRegression            • Narrativa en español
  • Sportmonks (caché)      • Pesos y confianza             • Cero invención de datos
  • SQLite (liga_mx.db)     • Suma exacta = 100%            • Persistencia en BD


**¿Por qué Regresión Logística Multinomial en lugar de Regresión Lineal?** Una regresión lineal produce valores continuos no acotados ($-\\infty$ a $+\\infty$) y asume orden numérico entre categorías; en cambio, la **Regresión Logística Multinomial** (*softmax*) modela directamente las tres clases mutuamente excluyentes (`H`: Victoria Local, `D`: Empate, `A`: Victoria Visitante) garantizando que cada probabilidad esté en $\[0, 1\]$ y que $P(H) + P(D) + P(A) = 100\\%$.

### Especificación Formal de los Agentes

| **Nombre** | **Responsabilidad** | **Entrada** | **Herramientas** | **Prompt** | **Salida** | **Consumidor** |
| --- | --- | --- | --- | --- | --- | --- |
| **`OrchestratorAgent`** | Coordinar el pipeline multi-agente por jornada, verificar la integridad de los contratos JSON entre etapas y registrar resultados en SQLite. | `round_number`, `season_id`, `competition_id` | `DataAgent`, `AnalysisAgent`, `ExplanationAgent`, `OpenRouterClient` (`NEMOTRON_3_ULTRA`), SQLite (`prediction_logs`) | `orchestrator_prompt.txt` | Lista JSON de partidos analizados con probabilidades, confianza y explicación. | Backend API (`FastAPI`) y Frontend UI |
| **`DataAgent`** | Consultar partidos de la jornada, tabla general, forma reciente y métricas avanzadas (con caché), normalizar nombres y auditar campos faltantes. | `round_number`, `season_id`, `competition_id` | `HybridMatchRepository`, `LiveScoreClient`, `SportmonksClient`, `MatchFeatureBuilder`, SQLite (`liga_mx.db`), `OpenRouterClient` (`NEMOTRON_3_5_LIGHTNING`) | `data_agent_prompt.txt` | JSON estructurado con metadatos de partidos, vector de características numéricas y reporte de `missing_fields`. | `OrchestratorAgent` $\\rightarrow$ `AnalysisAgent` |
| **`AnalysisAgent`** | Ejecutar el modelo estadístico entrenado (**Regresión Logística Multinomial**) sobre el vector de características, calcular el nivel de confianza (`Alta`, `Media`, `Baja`) y extraer los factores estadísticos determinantes. | JSON de partidos y vectores de características emitidos por `DataAgent` | `LogisticRegressionPredictor` (`scikit-learn`), SQLite (`liga_mx.db`), `OpenRouterClient` (`NEMOTRON_3_5_LIGHTNING`) | `analysis_agent_prompt.txt` | JSON con `prob_home_win`, `prob_draw`, `prob_away_win`, `confidence_level` y `key_statistical_drivers`. | `OrchestratorAgent` $\\rightarrow$ `ExplanationAgent` |
| **`ExplanationAgent`** | Redactar una explicación clara, objetiva y comprensible en español que interprete las probabilidades y estadísticas verificadas para el usuario final. | JSON consolidado con datos del partido (`DataAgent`) y resultados estadísticos (`AnalysisAgent`) | `OpenRouterClient` (`NEMOTRON_3_ULTRA`), contexto temporal (`datetime`) | `explanation_agent_prompt.txt` | Texto narrativo estructurado en español listo para mostrarse en la tarjeta del partido en la UI. | `OrchestratorAgent` $\\rightarrow$ UI |