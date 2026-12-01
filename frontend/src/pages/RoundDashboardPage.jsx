import React, { useState, useEffect } from "react";
import { FilterBar } from "../components/FilterBar";
import { MatchCard } from "../components/MatchCard";
import {
  fetchLigaMxTeams,
  fetchRoundPredictions,
  fetchSavedPredictions
} from "../services/apiClient";

export function RoundDashboardPage ( ) {
  const [ selectedLeague ] = useState ( "Liga MX" );
  const [ selectedRound, setSelectedRound ] = useState ( "17" );
  const [ selectedTeam, setSelectedTeam ] = useState ( "" );
  const [ selectedDate, setSelectedDate ] = useState ( "" );
  const [ availableTeams, setAvailableTeams ] = useState ( [ ] );
  const [ predictions, setPredictions ] = useState ( [ ] );
  const [ auditSummary, setAuditSummary ] = useState ( "" );
  const [ isLoading, setIsLoading ] = useState ( false );
  const [ errorMessage, setErrorMessage ] = useState ( "" );

  useEffect ( ( ) => {
    async function initializeDashboard ( ) {
      try {
        const teamsPayload = await fetchLigaMxTeams ( );
        const resolvedTeams = Array.isArray ( teamsPayload )
          ? teamsPayload
          : ( teamsPayload.teams || [ ] );
        setAvailableTeams ( resolvedTeams );
      } catch ( error ) {
        setAvailableTeams ( [ ] );
      }

      try {
        const savedPayload = await fetchSavedPredictions ( 18 );
        if ( savedPayload.predictions && savedPayload.predictions.length > 0 ) {
          const validSaved = savedPayload.predictions.filter (
            ( item ) => item.home_team && item.away_team && item.home_team !== "Unknown" && item.away_team !== "Unknown"
          );
          const mappedSaved = validSaved.map ( ( item ) => ( {
            fixture_id: item.fixture_id,
            date: item.generated_at ? item.generated_at.slice ( 0, 10 ) : "",
            round: selectedRound,
            home_team: item.home_team,
            away_team: item.away_team,
            venue_name: "Liga MX",
            prob_home_win: item.prob_home_win,
            prob_draw: item.prob_draw,
            prob_away_win: item.prob_away_win,
            confidence_level: item.confidence_level,
            explanation: item.llm_explanation
          } ) );
          setPredictions ( mappedSaved );
        }
      } catch ( error ) {
        setPredictions ( [ ] );
      }
    }

    initializeDashboard ( );
  }, [ ] );

  async function handleAnalyzeRound ( ) {
    setIsLoading ( true );
    setErrorMessage ( "" );
    setAuditSummary ( "" );

    try {
      const responseData = await fetchRoundPredictions ( selectedRound, selectedDate );
      const fetchedMatches = responseData.predictions || responseData.matches || [ ];
      setPredictions ( fetchedMatches );

      if ( responseData.data_quality_audit ) {
        const summaryText =
          responseData.data_quality_audit.coverage_summary ||
          responseData.data_quality_audit.caveat ||
          "";
        setAuditSummary ( summaryText );
      }

      if ( fetchedMatches.length === 0 && selectedDate ) {
        setErrorMessage (
          `Live Score API (competition_id=45) aún no tiene publicados partidos para la fecha ${selectedDate}. Limpia el campo de fecha para consultar los encuentros activos.`
        );
      }
    } catch ( error ) {
      setErrorMessage ( error.message || "Error al consultar las predicciones de la jornada." );
    } finally {
      setIsLoading ( false );
    }
  }

  // Client-side filtering by team and match date
  const filteredMatches = predictions.filter ( ( match ) => {
    const matchesTeam =
      !selectedTeam ||
      match.home_team === selectedTeam ||
      match.away_team === selectedTeam;
    const matchesDate = !selectedDate || match.date === selectedDate;
    return matchesTeam && matchesDate;
  } );

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 py-8 px-4 sm:px-8">
      <div className="max-w-7xl mx-auto">
        <header className="mb-8">
          <h1 className="text-3xl font-extrabold tracking-tight text-white">
            Asistente Inteligente de Análisis — Liga MX
          </h1>
          <p className="text-slate-400 mt-1">
            Probabilidades calculadas mediante Regresión Logística Multinomial y explicadas por agentes de IA.
          </p>
        </header>

        <FilterBar
          selectedLeague={selectedLeague}
          selectedRound={selectedRound}
          onRoundChange={setSelectedRound}
          selectedTeam={selectedTeam}
          onTeamChange={setSelectedTeam}
          selectedDate={selectedDate}
          onDateChange={setSelectedDate}
          availableTeams={availableTeams}
          onAnalyzeRound={handleAnalyzeRound}
          isLoading={isLoading}
        />

        {auditSummary && (
          <div className="bg-slate-900/70 border border-slate-800 text-slate-300 text-sm px-4 py-3 rounded-lg mb-6">
            <strong className="text-emerald-400">Auditoría de datos:</strong> {auditSummary}
          </div>
        )}

        {errorMessage && (
          <div className="bg-rose-950/60 border border-rose-700 text-rose-200 text-sm px-4 py-3 rounded-lg mb-6">
            {errorMessage}
          </div>
        )}

        {filteredMatches.length === 0 && !isLoading ? (
          <div className="text-center py-16 bg-slate-900/40 border border-dashed border-slate-800 rounded-xl">
            <p className="text-slate-400">
              No hay partidos mostrados para los filtros actuales. Selecciona una jornada y presiona{" "}
              <span className="text-emerald-400 font-semibold">Analizar Jornada</span>.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {filteredMatches.map ( ( match ) => (
              <MatchCard key={match.fixture_id} match={match} />
            ) )}
          </div>
        )}
      </div>
    </main>
  );
}