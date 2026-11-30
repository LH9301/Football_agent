Liga: Liga MX (Primera División de México).

País: México.

Temporadas disponibles:

Base histórica local (football-assistant/data/raw/2016-2022\_liga\_mx.csv): Temporadas comprendidas entre 2016 y 2022 (torneos cortos Apertura y Clausura de cada año calendario, incluyendo fase regular y fase final).

Extensión y temporada vigente vía APIs: Temporadas posteriores a 2022 y jornadas activas obtenidas mediante History, Fixtures y Standings de Live Score API y Sportmonks.

Número aproximado de partidos históricos: El conjunto base abarca 6 años completos de competencia en Primera División de México (alrededor de 1,800 a 2,100 encuentros oficiales entre fase regular y Liguilla en 2016-2022\_liga\_mx.csv, más los partidos finalizados incorporados desde el endpoint History). El conteo exacto de registros limpios se calcula automáticamente al ejecutar historical\_loader.py.

Fuente de los datos:

Archivo histórico CSV (football-assistant/data/raw/2016-2022\_liga\_mx.csv): Dataset estructurado con 13 columnas (match\_id, date, season, round, home\_team, away\_team, home\_score, away\_score, home\_ht\_score, away\_ht\_score, result, venue\_name, referee) utilizado para entrenar y validar el modelo estadístico de probabilidades.

Live Score API (football-assistant/backend/services/livescore\_client.py): Proveedor de partidos programados (Fixtures), resultados recientes (History) y tabla de clasificación (Standings).

Sportmonks API (football-assistant/backend/services/sportmonks\_client.py): Proveedor de métricas avanzadas con cobertura Excellent en Liga MX (rendimiento desglosado local/visitante, goles esperados xG, tiros a puerta, posesión y bajas por lesión/suspensión).