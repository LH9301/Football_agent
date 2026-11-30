import React from "react";

export function FilterBar ( {
  selectedLeague,
  selectedRound,
  onRoundChange,
  selectedTeam,
  onTeamChange,
  selectedDate,
  onDateChange,
  availableTeams,
  onAnalyzeRound,
  isLoading
} ) {
  return (
    <section className="bg-slate-900 border border-slate-800 rounded-xl p-5 mb-6 shadow-md">
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4 items-end">
        {/* Fixed selected league */}
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
            Liga
          </label>
          <input
            type="text"
            value={selectedLeague}
            disabled
            className="w-full bg-slate-800 text-emerald-400 font-semibold px-3 py-2 rounded-lg border border-slate-700 cursor-not-allowed"
          />
        </div>

        {/* Round / Matchweek selector */}
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
            Jornada / Semana
          </label>
          <select
            value={selectedRound}
            onChange={( event ) => onRoundChange ( event.target.value )}
            className="w-full bg-slate-800 text-white px-3 py-2 rounded-lg border border-slate-700 focus:outline-none focus:border-emerald-500"
          >
            {Array.from ( { length: 17 }, ( _, idx ) => String ( idx + 1 ) ).map ( ( roundNum ) => (
              <option key={roundNum} value={roundNum}>
                Jornada {roundNum}
              </option>
            ) )}
          </select>
        </div>

        {/* Team filter */}
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
            Equipo
          </label>
          <select
            value={selectedTeam}
            onChange={( event ) => onTeamChange ( event.target.value )}
            className="w-full bg-slate-800 text-white px-3 py-2 rounded-lg border border-slate-700 focus:outline-none focus:border-emerald-500"
          >
            <option value="">Todos los equipos</option>
            {availableTeams.map ( ( teamName ) => (
              <option key={teamName} value={teamName}>
                {teamName}
              </option>
            ) )}
          </select>
        </div>

        {/* Match date filter */}
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
            Fecha del partido
          </label>
          <input
            type="date"
            value={selectedDate}
            onChange={( event ) => onDateChange ( event.target.value )}
            className="w-full bg-slate-800 text-white px-3 py-2 rounded-lg border border-slate-700 focus:outline-none focus:border-emerald-500"
          />
        </div>

        {/* Trigger multi-agent analysis */}
        <div>
          <button
            type="button"
            onClick={onAnalyzeRound}
            disabled={isLoading}
            className="w-full bg-emerald-600 hover:bg-emerald-500 disabled:bg-slate-700 text-white font-semibold py-2 px-4 rounded-lg transition-colors"
          >
            {isLoading ? "Analizando..." : "Analizar Jornada"}
          </button>
        </div>
      </div>
    </section>
  );
}