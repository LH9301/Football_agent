Para operar dentro de las cuotas asignadas sin agotar peticiones, el sistema implementa una arquitectura híbrida con caché persistente: Live Score API actúa como fuente primaria de actualización frecuente (calendarios, resultados recientes y tabla general) y Sportmonks API opera exclusivamente bajo demanda para enriquecer estadísticas avanzadas de los equipos de la jornada seleccionada.

1.1. Live Score API

Propósito de la API: Suministrar información futbolística en tiempo real, calendarios de próximos partidos, resultados históricos y tablas de posiciones para 523 competiciones nacionales e internacionales en más de 30 idiomas.

URL base: \[https://live-score-api.com/football-api\](https://live-score-api.com/football-api) (cada endpoint se deriva de esta raíz al iniciar sesión en el panel de usuario).

Autenticación requerida: Par de credenciales compuesto por key (API key) y secret (API secret) generadas desde el perfil del usuario. Las credenciales de ejemplo demo\_key y demo\_secret que aparecen en la documentación pública no devuelven datos reales; las claves activas se inyectan mediante variables de entorno.

Endpoints seleccionados (de los 5 disponibles en el plan):

Fixtures API (Bulk Matches): Obtiene la lista de partidos futuros programados para la temporada actual, permitiendo identificar los encuentros de la jornada a analizar.

History API (Bulk Matches): Recupera resultados de partidos ya finalizados para complementar el archivo histórico posterior a 2022 y calcular rachas recientes.

Standings API (Competitions): Devuelve la tabla de posiciones de la competición (general o por grupo) para evaluar puntos y clasificación actual.

Livescores API y Live Standings API (apoyo en tiempo real): Permiten consultar marcadores de encuentros en curso o finalizados en las últimas 3 a 4 horas y la tabla recalculada dinámicamente durante jornadas activas.

Parámetros necesarios: Credenciales obligatorias key y secret enviadas como parámetros de consulta (query parameters), acompañadas de filtros por competición, temporada o equipo según el endpoint.

Estructura de request: Peticiones HTTP exclusivamente mediante el método GET (POST no está soportado por la plataforma).

Estructura de response: Respuestas estructuradas en formato JSON bajo objetos estandarizados (Standard Response Objects) que encapsulan el estado de la petición y los arreglos de partidos o posiciones.

Límites de peticiones: Plan free trial de 15 días con un límite de 1,500 peticiones por día (con monitoreo por ventana horaria asociado al par key/secret).

Manejo de errores: Validación de los objetos de error estandarizados (Standard Errors) devueltos en el JSON ante fallos de autenticación, cuotas excedidas o parámetros inválidos, además de manejo de excepciones de red y timeouts HTTP.

Datos útiles para el proyecto: Calendario de partidos por disputar (Fixtures), resultados recientes para actualizar forma de los equipos (History) y posiciones en la tabla (Standings).

Justificación de selección: Al disponer de 1,500 consultas diarias, estos endpoints cubren la sincronización periódica de jornadas y resultados sin consumir la cuota limitada de Sportmonks.

Ejemplo de petición y respuesta documentada:

GET https://live-score-api.com/football-api/\[endpoint\]?key=YOUR\_API\_KEY&secret=YOUR\_API\_SECRET&competition\_id=COMPETITION\_ID

{

  "success": true,

  "data": {

    "match": \[

      {

        "id": 104582,

        "date": "2026-12-05",

        "time": "19:00:00",

        "round": "17",

        "home\_name": "Toluca",

        "away\_name": "Club America",

        "location": "Estadio Nemesio Diez"

      }

    \]

  }

}

1.2. Sportmonks API

Propósito de la API: Proveer métricas futbolísticas profundas y estadísticas avanzadas para la Liga MX (México), competición que cuenta con cobertura clasificada como Excellent en eventos, goles esperados (xG), estadísticas de partido/equipo, tabla desglosada y predicciones.

URL base: Portal de cobertura en \[https://my.sportmonks.com/coverage-finder\](https://my.sportmonks.com/coverage-finder) (las peticiones de datos consumen los endpoints REST de Sportmonks con salida JSON y soporte de exportación CSV).

Autenticación requerida: Token personal de API (SPORTMONKS\_API\_TOKEN) asociado a la cuenta de My Sportmonks, cargado desde el entorno local y excluido del control de versiones.

Endpoints / módulos seleccionados (según atributos cubiertos para Liga MX):

Schedule & Results (Fixtures, Schedules, Team Venues, Lineups): Entrega programación de encuentros, alineaciones y datos del estadio (Venue Address, Venue City Name, Venue Capacity, Venue Coordinates, Venue Surface).

Standings (Standings, Standing Statistic — 22/23 campos): Suministra la tabla general y el rendimiento separado como local (Home Won, Home Draws, Home Lost, Home Scored, Home Conceded, Home Points) y visitante (Away Won, Away Draws, Away Lost, Away Scored, Away Conceded, Away Points).

Statistics (Fixture Statistics — 35/40 campos; Team Statistics — 23/26 campos; Referee Statistics — 5/5 campos): Proporciona posesión de balón (Ball Possession %), tiros totales (Shots Total), tiros a puerta (Shots On Target), ataques peligrosos (Dangerous Attacks), pases, faltas y tarjetas.

Expected Goals (Team XG — 13/13 campos): Incluye goles esperados (Goals), goles en jugada abierta (Open Play Goals), balón parado (Set Play Goals), goles en contra esperados (Goals Against) y eficiencia de tiro (Shooting Performance).

Teams & Participants (Injuries & Suspensions — 3/3 campos): Reporta jugadores lesionados o suspendidos (Start Date, End Date, Games Missed).

Parámetros necesarios: Token de autenticación de usuario e identificadores de liga (Liga MX), temporada, jornada o partido, junto con el parámetro de inclusión de relaciones (include) para obtener estadísticas y participantes en una sola llamada.

Estructura de request: Peticiones HTTP GET con parámetros de filtro e inclusión para consolidar múltiples atributos por solicitud.

Estructura de response: Objetos JSON estructurados con nodo principal data y arreglos anidados para estadísticas de local/visitante, eventos y bajas médicas.

Límites de peticiones: Cuota total estricta de 180 API calls disponibles.

Manejo de errores:

Verificación de códigos de estado HTTP (401/403 por token, 429 por límite de peticiones, 404 por recurso no encontrado) y contador interno de llamadas restantes.

Tolerancia a atributos no cubiertos en Liga MX: Según el Coverage Finder, algunos campos aparecen como Not Covered / Not in this league (Venue Zip Code, Pre Match News, Post Match News, Headers, Challenges, Counter Attacks, Through Balls, Average Points Per Game y Streak). El cliente parsea estos campos de forma segura asignando None si están ausentes.

Datos útiles para el proyecto: Desempeño diferenciado local/visitante, métricas de generación ofensiva (xG, tiros a puerta, posesión) y bajas por lesión o suspensión.

Justificación de selección: Debido al límite de 180 llamadas, seleccionar módulos consolidados (Standing Statistic, Team XG, Team Statistics e Injuries & Suspensions) permite extraer el máximo valor predictivo por cada petición ejecutada y almacenarlo en caché.

Ejemplo de petición y respuesta documentada:

GET https://api.sportmonks.com/v3/football/\[resource\]?api\_token=YOUR\_API\_TOKEN&include=statistics;participants

{

  "data": {

    "id": 19142810,

    "name": "Toluca vs Club America",

    "starting\_at": "2026-12-05 19:00:00",

    "statistics": \[

      {

        "location": "home",

        "type": "Ball Possession %",

        "value": 56

      },

      {

        "location": "home",

        "type": "Shots On Target",

        "value": 6

      }

    \]

  }

}