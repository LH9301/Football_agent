# Asistente Inteligente para Análisis de Partidos de Fútbol — Liga MX

Sistema multi-agente basado en **Regresión Logística Multinomial** y modelos **LLM en OpenRouter** para analizar jornadas de la **Liga MX (México)**, estimar probabilidades calibradas de victoria local, empate y victoria visitante, y generar explicaciones fundamentadas en datos históricos y métricas de APIs deportivas.

---

## 1. Arquitectura General

1. **Ingesta Híbrida de Datos (`Live Score API` + `Sportmonks API` + `SQLite`):**
   - **Live Score API** (1,500 requests/día) provee calendarios de jornadas (`Fixtures`), resultados recientes (`History`) y tabla general (`Standings`).
   - **Sportmonks API** (180 API calls totales) enriquece bajo demanda estadísticas avanzadas de Liga MX (`Standing Statistic`, `Team XG`, `Team Statistics`, `Injuries & Suspensions`) con caché persistente en SQLite (`api_team_stats_cache`).
2. **Modelo Estadístico (`LogisticRegressionPredictor`):**
   - Entrenado con el histórico limpio de Liga MX (`data/raw/2016-2022_liga_mx.csv` $\rightarrow$ `database/liga_mx.db`).
   - Calcula probabilidades matemáticas mediante función *Softmax* asegurando que `Local + Empate + Visitante = 100%`. El LLM **nunca** inventa porcentajes.
3. **Sistema Multi-Agente (`OpenRouter`):**
   - `OrchestratorAgent` (`nvidia/nemotron-3-ultra-550b-a55b:free`)
   - `DataAgent` (`nvidia/nemotron-3.5-lightning:free`)
   - `AnalysisAgent` (`nvidia/nemotron-3.5-lightning:free` + `LogisticRegressionPredictor`)
   - `ExplanationAgent` (`nvidia/nemotron-3-ultra-550b-a55b:free`)

---

## 2. Requisitos Previos

- Python 3.10 o superior
- Node.js 18 o superior y `npm`
- Claves de API activas:
  - `OPENROUTER_API_KEY`
  - `LIVESCORE_API_KEY` y `LIVESCORE_API_SECRET`
  - `SPORTMONKS_API_TOKEN`

---

## 3. Instalación Desde Cero

### Paso 1: Clonar el repositorio y configurar variables de entorno

```bash
git clone <URL_DEL_REPOSITORIO_GITHUB>
cd football-assistant
cp .env.example .env