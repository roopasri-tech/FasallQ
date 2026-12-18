import { useEffect, useState } from 'react';
import { ShieldAlert, ShieldCheck, TriangleAlert } from 'lucide-react';
import { riskService } from '../services/riskService';
import DataDisclaimerBanner from '../components/DataDisclaimerBanner';
import { LoadingSpinner, PageHeader, RiskBadge, StatCard } from '../components/ui/CommonUI';

export default function RiskAnalysisPage() {
  const [data, setData] = useState(null);
  const [filter, setFilter] = useState('All');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    riskService
      .getAnalysis()
      .then((res) => setData(res))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner label="Analyzing market volatility and oversupply risk..." />;

  const items = (data?.items || []).filter((i) => filter === 'All' || i.risk_level === filter);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Market Risk Analysis"
        subtitle="Assess price fluctuations, arrival-to-demand oversupply pressure, and recommended lower-risk alternatives."
      />

      <DataDisclaimerBanner message={data?.disclaimer} />

      <div className="grid sm:grid-cols-3 gap-4">
        <StatCard label="Low Risk Crops" value={data?.low_risk_count ?? 0} hint="Stable prices & steady demand" icon={ShieldCheck} accent="brand" />
        <StatCard label="Medium Risk Crops" value={data?.medium_risk_count ?? 0} hint="Monitor regional arrivals" icon={TriangleAlert} accent="amber" />
        <StatCard label="High Risk Crops" value={data?.high_risk_count ?? 0} hint="High volatility / oversupply risk" icon={ShieldAlert} accent="rose" />
      </div>

      <div className="flex flex-wrap gap-2">
        {['All', 'High', 'Medium', 'Low'].map((lvl) => (
          <button
            key={lvl}
            type="button"
            onClick={() => setFilter(lvl)}
            className={`rounded-full px-4 py-1.5 text-xs font-semibold border transition ${
              filter === lvl
                ? 'bg-brand-700 text-white border-brand-700'
                : 'bg-white text-slate-600 border-slate-300 hover:bg-slate-50'
            }`}
          >
            {lvl} {lvl !== 'All' ? 'Risk' : 'Crops'}
          </button>
        ))}
      </div>

      <div className="grid md:grid-cols-2 gap-5">
        {items.map((item) => (
          <div key={item.crop_id} className="card p-6 space-y-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <h3 className="text-lg font-bold text-slate-900">{item.crop_name}</h3>
                <p className="text-xs text-slate-500">{item.category} • {item.oversupply_status}</p>
              </div>
              <div className="text-right">
                <RiskBadge level={item.risk_level} />
                <p className="text-xs text-slate-500 mt-1">Score: <strong>{item.risk_score}/100</strong></p>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-2 text-xs">
              <div className="rounded-xl bg-slate-50 p-2.5">
                <p className="text-slate-500">Volatility</p>
                <p className="font-bold text-slate-900">{item.price_volatility_pct}%</p>
              </div>
              <div className="rounded-xl bg-slate-50 p-2.5">
                <p className="text-slate-500">Supply Ratio</p>
                <p className="font-bold text-slate-900">{item.supply_pressure_ratio}x</p>
              </div>
              <div className="rounded-xl bg-slate-50 p-2.5">
                <p className="text-slate-500">Season Swing</p>
                <p className="font-bold text-slate-900">{item.seasonal_swing_pct}%</p>
              </div>
            </div>

            <p className="text-xs text-slate-600 leading-relaxed">{item.explanation}</p>

            <div>
              <p className="text-[11px] font-bold uppercase tracking-wide text-slate-500 mb-1.5">Mitigation Guidance</p>
              <ul className="space-y-1 text-xs text-slate-600 list-disc pl-4">
                {item.mitigation_tips.map((tip, i) => <li key={i}>{tip}</li>)}
              </ul>
            </div>

            {item.suggested_alternatives?.length > 0 && (
              <div className="rounded-xl bg-emerald-50 border border-emerald-100 px-3.5 py-2.5 text-xs text-emerald-900">
                <strong>Suggested Lower-Risk Alternatives:</strong> {item.suggested_alternatives.join(', ')}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
