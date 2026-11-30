-   **Motor seleccionado:** **SQLite** (`football-assistant/database/liga_mx.db`), complementado con respaldo procesado en CSV (`football-assistant/data/processed/cleaned_liga_mx.csv`). SQLite permite consultas SQL relacionales con índices, transacciones ACID y portabilidad total dentro del repositorio de GitHub sin requerir servidores externos ni exponer credenciales.

-   **Fuente de los datos:**

    1.  Archivo histórico base `football-assistant/data/raw/2016-2022_liga_mx.csv`.

    2.  Resultados finalizados posteriores a 2022 recuperados mediante el endpoint *History* de **Live Score API**.

    3.  Estadísticas avanzadas y caché de jornada obtenidas de **Sportmonks API** (*Standing Statistic*, *Team XG*, *Team Statistics*, *Injuries & Suspensions*).

-   **Proceso de obtención:** El script `build_database.py` lee el archivo CSV histórico local para inicializar las tablas relacionales y posteriormente el servicio de sincronización consulta `LiveScoreClient.get_history ( )` y `HybridMatchRepository` para anexar jornadas recientes.

-   **Proceso de limpieza y normalización:**

    1.  **Estandarización de nombres de equipos:** Unificación de variantes ortográficas y acentos entre el CSV histórico y las APIs (por ejemplo, `"Club America"` / `"América"` $\\rightarrow$ `"Club America"`, `"Queretaro"` / `"Querétaro"` $\\rightarrow$ `"Queretaro"`, `"Atletico San Luis"` / `"Atlético de San Luis"` $\\rightarrow$ `"Atletico San Luis"`, `"Leon"` / `"León"` $\\rightarrow$ `"Leon"`, `"Juarez"` / `"FC Juárez"` $\\rightarrow$ `"FC Juarez"`).

    2.  **Validación de marcador y resultado (`result`):** Recálculo verificable de la etiqueta `result` (`H` si `home_score > away_score`, `D` si son iguales, `A` si `home_score < away_score`) para corregir posibles inconsistencias en los datos crudos.

    3.  **Tratamiento de valores nulos y tipos:** Conversión estricta de `date` a formato ISO-8601 (`YYYY-MM-DD`), casteo de goles a enteros (`INTEGER`) y preservación de `home_ht_score` / `away_ht_score` como opcionales (`NULL` si el registro de API no incluye marcador de medio tiempo).

    4.  **Deduplicación:** Restricción `UNIQUE` sobre `(date, home_team, away_team)` y clave primaria `match_id` para evitar registros duplicados al fusionar CSV con respuestas de API.

-   **Número de temporadas y registros:** Abarca las temporadas de Liga MX de **2016 a 2022** (torneos Apertura y Clausura contenidos en `2016-2022_liga_mx.csv`) más las temporadas anexadas desde el historial de la API. Al ejecutar `build_database.py`, el sistema imprime y registra en consola el conteo exacto de temporadas y filas limpias insertadas.

-   **Actualización de datos:** Al finalizar cada jornada, el sistema ejecuta una operación idempotente (`INSERT OR IGNORE` / `UPSERT`) consumiendo el endpoint *History* de Live Score API para incorporar los marcadores definitivos, e invalida la caché de Sportmonks correspondiente a la jornada concluida.

-   **Seguridad de credenciales:** Ninguna API key, token o secreto se almacena dentro de `liga_mx.db`, `schema.sql` ni en los archivos CSV; todas las credenciales residen exclusivamente en el archivo local `.env` ignorado por `.gitignore`.