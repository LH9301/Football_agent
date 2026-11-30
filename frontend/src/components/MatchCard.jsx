import React from "react";

export function MatchCard ( { match } ) {
  const confidenceBadgeStyle = {
    Alta: "bg-emerald-500/20 text-emerald-300 border-emerald-500/40",
    Media: "bg-amber-500/20 text-amber-300 border-amber-500/40",
    Baja: "bg-rose-500/20 text-rose-300 border-rose-500/40"
  };

  const badgeClasses = confidenceBadgeStyle [ match.confidence_level ] || confidenceBadgeStyle.Media;

  return (
    <article className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg flex flex-col justify-between">
      <div>
        {/* Metadata header: Date, Round, Venue */}
        <div className="flex items-center justify-between text-xs text-slate-400 mb-3">
          <span>
            Jornada {match.round} • {match.date}
          </span>
          <span>{match.venue_name}</span>
        </div>

        {/* Matchup Title */}
        <h3 className="text-xl font-bold text-white mb-4">
          {match.home_team} <span className="text-slate-500 font-normal">vs</span> {match.away_team}
        </h3>

        {/* Probability Breakdown (Sums to 100%) */}
        <div className="grid grid-cols-3 gap-2 text-center mb-3">
          <div className="bg-slate-800/80 rounded-lg p-3 border border-slate-700/60">
            <p className="text-xs text-slate-400">Local gana</p>
            <p className="text-lg font-bold text-emerald-400">{match.prob_home_win}%</p>
          </div>
          <div className="bg-slate-800/80 rounded-lg p-3 border border-slate-700/60">
            <p className="text-xs text-slate-400">Empate</p>
            <p className="text-lg font-bold text-amber-300">{match.prob_draw}%</p>
          </div>
          <div className="bg-slate-800/80 rounded-lg p-3 border border-slate-700/60">
            <p className="text-xs text-slate-400">Visitante gana</p>
            <p className="text-lg font-bold text-sky-400">{match.prob_away_win}%</p>
          </div>
        </div>

        {/* Proportional Probability Bar */}
        <div className="w-full h-2.5 bg-slate-800 rounded-full overflow-hidden flex mb-4">
          <div
            style={{ width: `${match.prob_home_win}%` }}
            className="bg-emerald-500"
            title={`Local gana ${match.prob_home_win}%`}
          />
          <div
            style={{ width: `${match.prob_draw}%` }}
            className="bg-amber-400"
            title={`Empate ${match.prob_draw}%`}
          />
          <div
            style={{ width: `${match.prob_away_win}%` }}
            className="bg-sky-500"
            title={`Visitante gana ${match.prob_away_win}%`}
          />
        </div>

        {/* Confidence Level */}
        <div className="mb-4">
          <span className={`inline-block text-xs font-semibold px-3 py-1 rounded-full border ${badgeClasses}`}>
            Confianza: {match.confidence_level}
          </span>
        </div>

        {/* LLM Generated Explanation */}
        <div className="bg-slate-950/70 border border-slate-800 rounded-lg p-4">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
            Análisis
          </p>
          <p className="text-sm text-slate-200 leading-relaxed">
            "{match.explanation}"
          </p>
        </div>
      </div>
    </article>
  );
}