const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

export async function fetchLigaMxTeams ( ) {
  const response = await fetch ( `${API_BASE_URL}/teams` );
  if ( !response.ok ) {
    throw new Error ( "No se pudo obtener la lista de equipos de Liga MX." );
  }
  return await response.json ( );
}

export async function fetchRoundPredictions ( roundNumber ) {
  const encodedRound = encodeURIComponent ( roundNumber );
  const response = await fetch ( `${API_BASE_URL}/rounds/${encodedRound}/predictions` );
  if ( !response.ok ) {
    const errorBody = await response.json ( ).catch ( ( ) => ( { } ) );
    throw new Error ( errorBody.detail || "Error al ejecutar el análisis de la jornada." );
  }
  return await response.json ( );
}

export async function fetchSavedPredictions ( limit = 20 ) {
  const response = await fetch ( `${API_BASE_URL}/predictions/history?limit=${limit}` );
  if ( !response.ok ) {
    throw new Error ( "No se pudo cargar el historial de predicciones." );
  }
  return await response.json ( );
}