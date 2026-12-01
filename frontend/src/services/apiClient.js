const API_BASE_URL = "http://localhost:8000/api/v1";

export async function fetchLigaMxTeams ( ) {
  const response = await fetch ( `${API_BASE_URL}/teams` );
  if ( !response.ok ) {
    throw new Error ( `Error cargando equipos: HTTP ${response.status}` );
  }
  return await response.json ( );
}

export async function fetchRoundPredictions ( roundNumber, matchDate = "" ) {
  const queryParams = new URLSearchParams ( );
  if ( matchDate && matchDate.trim ( ) !== "" ) {
    queryParams.set ( "date", matchDate.trim ( ) );
  }

  const queryString = queryParams.toString ( );
  const endpointUrl = queryString
    ? `${API_BASE_URL}/rounds/${encodeURIComponent ( roundNumber )}/predictions?${queryString}`
    : `${API_BASE_URL}/rounds/${encodeURIComponent ( roundNumber )}/predictions`;

  const response = await fetch ( endpointUrl );
  if ( !response.ok ) {
    let detailMessage = `HTTP ${response.status}`;
    try {
      const errBody = await response.json ( );
      if ( errBody.detail ) {
        detailMessage = errBody.detail;
      }
    } catch {
      // Keep default HTTP status message
    }
    throw new Error ( detailMessage );
  }

  return await response.json ( );
}

export async function fetchSavedPredictions ( limit = 18 ) {
  const response = await fetch ( `${API_BASE_URL}/predictions/history?limit=${limit}` );
  if ( !response.ok ) {
    throw new Error ( `Error cargando historial: HTTP ${response.status}` );
  }
  return await response.json ( );
}