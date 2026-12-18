import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ChevronDown, ChevronUp, History, Sparkles, Trash2 } from 'lucide-react';
import { recommendationService } from '../services/recommendationService';
import { EmptyState, LoadingSpinner, PageHeader, RiskBadge } from '../components/ui/CommonUI';
import { formatDate, formatINR } from '../utils/formatters';

export default function RecommendationHistoryPage() {
  const [items, setItems] = useState([]);
  const [expandedId, setExpandedId] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    recommendationService
      .getHistory()
      .then((data) => {
        setItems(data);
        if (data.length > 0) setExpandedId(data[0].id);
      })
      .finally(() => setLoading(false));
  }, []);

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this saved recommendation?')) return;
    await recommendationService.remove(id);
    setItems((prev) => prev.filter((x) => x.id !== id));
  };

  if (loading) return <LoadingSpinner label="Loading your recommendation history..." />;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Recommendation History"
        subtitle="Review or compare your previously generated AI crop recommendations."
        actions={
          <Link to="/recommendations" className="btn-primary">
            <Sparkles className="h-4 w-4" />
            New Recommendation
          </Link>
        }
      />

      {items.length === 0 ? (
        <EmptyState
          icon={History}
          title="No recommendations saved yet"
          description="Run the AI Crop Recommendation engine to generate and save your top-5 crop plan."
          action={<Link to="/recommendations" className="btn-primary">Get Recommendations</Link>}
        />
      ) : (
        <div className="space-y-4">
          {items.map((rec) => {
            const isOpen = expandedId === rec.id;
            return (
              <div key={rec.id} className="card overflow-hidden">
                <div className="p-5 flex flex-wrap items-center justify-between gap-4">
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-base font-bold text-slate-900">Top Pick: {rec.top_crop_name}</span>
                      <span className="rounded-full bg-brand-50 text-brand-800 px-2.5 py-0.5 text-xs font-semibold">
                        {rec.season}
                      </span>
                      <span className="text-xs text-slate-400">#{rec.id} • {formatDate(rec.created_at)}</span>
                    </div>
                    <p className="text-xs text-slate-500">
                      {rec.location} • {rec.land_area_acres} acres • {rec.soil_type} soil • Water: {rec.water_availability} • Budget: {formatINR(rec.budget_inr)}
                    </p>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => setExpandedId(isOpen ? null : rec.id)}
                      className="btn-secondary text-xs py-2"
                    >
                      {isOpen ? 'Hide Details' : 'View Top 5'}
                      {isOpen ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDelete(rec.id)}
                      className="p-2 rounded-xl text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                      aria-label="Delete recommendation"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>

                {isOpen && (
                  <div className="border-t border-slate-100 bg-slate-50/60 p-5 overflow-x-auto">
                    <table className="w-full text-xs text-left">
                      <thead className="text-slate-500 uppercase border-b border-slate-200">
                        <tr>
                          <th className="py-2 pr-3">Rank</th>
                          <th className="py-2 pr-3">Crop</th>
                          <th className="py-2 pr-3 text-right">Score</th>
                          <th className="py-2 pr-3 text-right">Est. Cost</th>
                          <th className="py-2 pr-3 text-right">Exp. Profit</th>
                          <th className="py-2 pr-3">Risk</th>
                          <th className="py-2">Demand</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200/70">
                        {rec.recommendations.map((c) => (
                          <tr key={c.crop_id}>
                            <td className="py-2.5 pr-3 font-bold">#{c.rank}</td>
                            <td className="py-2.5 pr-3 font-semibold text-slate-900">{c.crop_name}</td>
                            <td className="py-2.5 pr-3 text-right font-bold text-brand-700">{c.suitability_score}%</td>
                            <td className="py-2.5 pr-3 text-right">{formatINR(c.estimated_cost_inr)}</td>
                            <td className="py-2.5 pr-3 text-right font-semibold text-emerald-700">{formatINR(c.expected_profit_inr)}</td>
                            <td className="py-2.5 pr-3"><RiskBadge level={c.oversupply_risk} /></td>
                            <td className="py-2.5">{c.market_demand}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
