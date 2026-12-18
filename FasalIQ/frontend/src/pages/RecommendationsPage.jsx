import { useEffect, useState } from 'react';
import { CheckCircle2, Droplets, Leaf, Sparkles, TrendingUp } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { farmerService } from '../services/farmerService';
import { recommendationService } from '../services/recommendationService';
import DataDisclaimerBanner from '../components/DataDisclaimerBanner';
import { AlertBanner, PageHeader, RiskBadge } from '../components/ui/CommonUI';
import { SEASONS, SOIL_TYPES, WATER_LEVELS } from '../utils/constants';
import { extractApiError, formatINR, formatNumber } from '../utils/formatters';

export default function RecommendationsPage() {
  const [farms, setFarms] = useState([]);
  const [modelMeta, setModelMeta] = useState(null);
  const [form, setForm] = useState({
    location: 'Nashik, Maharashtra',
    land_area_acres: 5,
    soil_type: 'Black',
    soil_ph: '6.8',
    water_availability: 'Medium',
    budget_inr: 90000,
    season: 'Rabi',
    crop_preferences: '',
  });
  const [result, setResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    farmerService
      .listFarms()
      .then((list) => {
        setFarms(list);
        if (list.length > 0) {
          const f = list[0];
          setForm((prev) => ({
            ...prev,
            location: `${f.location}, ${f.state}`,
            land_area_acres: f.land_area_acres,
            soil_type: f.soil_type,
            soil_ph: f.soil_ph ?? '',
            water_availability: f.water_availability,
            budget_inr: f.default_budget_inr || prev.budget_inr,
          }));
        }
      })
      .catch(() => {});

    recommendationService
      .getModelInfo()
      .then((info) => setModelMeta(info))
      .catch(() => {});
  }, []);

  const applySavedFarm = (farmId) => {
    const f = farms.find((x) => String(x.id) === String(farmId));
    if (!f) return;
    setForm((prev) => ({
      ...prev,
      location: `${f.location}, ${f.state}`,
      land_area_acres: f.land_area_acres,
      soil_type: f.soil_type,
      soil_ph: f.soil_ph ?? '',
      water_availability: f.water_availability,
      budget_inr: f.default_budget_inr || prev.budget_inr,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const payload = {
        location: form.location,
        land_area_acres: Number(form.land_area_acres),
        soil_type: form.soil_type,
        soil_ph: form.soil_ph === '' ? null : Number(form.soil_ph),
        water_availability: form.water_availability,
        budget_inr: Number(form.budget_inr),
        season: form.season,
        crop_preferences: form.crop_preferences.trim() || null,
      };
      const data = await recommendationService.generate(payload);
      setResult(data);
    } catch (err) {
      setError(extractApiError(err, 'Could not generate crop recommendations.'));
    } finally {
      setSubmitting(false);
    }
  };

  const chartData = (result?.recommendations || []).map((r) => ({
    name: r.crop_name.split(' ')[0],
    profit: Math.round(r.expected_profit_inr),
    cost: Math.round(r.estimated_cost_inr),
  }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI Crop Recommendations"
        subtitle="Generate top 5 ranked crops combining ML suitability probabilities, agronomy rules, and market oversupply analysis."
        actions={
          modelMeta?.model_version && (
            <span className="inline-flex items-center gap-1.5 rounded-full border border-brand-200 bg-brand-50 px-3 py-1.5 text-xs font-semibold text-brand-800">
              <Sparkles className="h-3.5 w-3.5" />
              Engine: {modelMeta.model_version}
            </span>
          )
        }
      />

      <DataDisclaimerBanner message={result?.data_disclaimer} />

      {error && <AlertBanner message={error} onClose={() => setError('')} />}

      <form onSubmit={handleSubmit} className="card p-6 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <h2 className="text-base font-bold text-slate-900">Enter Your Farm &amp; Season Parameters</h2>
          {farms.length > 0 && (
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold text-slate-500">Load Saved Plot:</span>
              <select
                onChange={(e) => applySavedFarm(e.target.value)}
                defaultValue=""
                className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs bg-white"
              >
                <option value="" disabled>Choose farm...</option>
                {farms.map((f) => (
                  <option key={f.id} value={f.id}>
                    {f.farm_name} ({f.land_area_acres} ac)
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="lg:col-span-2">
            <label className="label-text" htmlFor="rec-location">Location (District, State)</label>
            <input
              id="rec-location"
              required
              value={form.location}
              onChange={(e) => setForm({ ...form, location: e.target.value })}
              placeholder="e.g. Nashik, Maharashtra"
              className="input-field"
            />
          </div>
          <div>
            <label className="label-text" htmlFor="rec-area">Land Area (Acres)</label>
            <input
              id="rec-area"
              required
              type="number"
              step="0.1"
              min="0.1"
              value={form.land_area_acres}
              onChange={(e) => setForm({ ...form, land_area_acres: e.target.value })}
              className="input-field"
            />
          </div>
          <div>
            <label className="label-text" htmlFor="rec-budget">Total Budget (₹)</label>
            <input
              id="rec-budget"
              required
              type="number"
              min="1000"
              step="500"
              value={form.budget_inr}
              onChange={(e) => setForm({ ...form, budget_inr: e.target.value })}
              className="input-field"
            />
          </div>
          <div>
            <label className="label-text" htmlFor="rec-soil">Soil Type</label>
            <select id="rec-soil" value={form.soil_type} onChange={(e) => setForm({ ...form, soil_type: e.target.value })} className="input-field">
              {SOIL_TYPES.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div>
            <label className="label-text" htmlFor="rec-ph">Soil pH (Optional)</label>
            <input
              id="rec-ph"
              type="number"
              step="0.1"
              min="3"
              max="10"
              value={form.soil_ph}
              onChange={(e) => setForm({ ...form, soil_ph: e.target.value })}
              placeholder="e.g. 6.8"
              className="input-field"
            />
          </div>
          <div>
            <label className="label-text" htmlFor="rec-water">Water Availability</label>
            <select id="rec-water" value={form.water_availability} onChange={(e) => setForm({ ...form, water_availability: e.target.value })} className="input-field">
              {WATER_LEVELS.map((w) => <option key={w} value={w}>{w}</option>)}
            </select>
          </div>
          <div>
            <label className="label-text" htmlFor="rec-season">Farming Season</label>
            <select id="rec-season" value={form.season} onChange={(e) => setForm({ ...form, season: e.target.value })} className="input-field">
              {SEASONS.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div className="sm:col-span-2 lg:col-span-4">
            <label className="label-text" htmlFor="rec-pref">Crop Preferences (Optional, comma-separated)</label>
            <input
              id="rec-pref"
              value={form.crop_preferences}
              onChange={(e) => setForm({ ...form, crop_preferences: e.target.value })}
              placeholder="e.g. Pulse, Mustard, Millet"
              className="input-field"
            />
          </div>
        </div>

        <div className="flex justify-end">
          <button type="submit" disabled={submitting} className="btn-primary px-7 py-3">
            <Sparkles className="h-4 w-4" />
            {submitting ? 'Analyzing Crops & Market Risks...' : 'Generate Top 5 Recommendations'}
          </button>
        </div>
      </form>

      {result && (
        <div className="space-y-6">
          {/* Summary chart */}
          <div className="card p-6">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
              <div>
                <h2 className="text-lg font-bold text-slate-900">
                  Top 5 Profit vs. Cost Comparison ({result.land_area_acres} Acres • {result.season})
                </h2>
                <p className="text-xs text-slate-500">
                  Saved automatically to your Recommendation History (#{result.id})
                </p>
              </div>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 border border-emerald-200 px-3 py-1 text-xs font-semibold text-emerald-700">
                <CheckCircle2 className="h-3.5 w-3.5" />
                Top Pick: {result.top_crop_name}
              </span>
            </div>

            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip formatter={(val) => formatINR(val)} />
                  <Bar dataKey="cost" name="Est. Cost" fill="#94a3b8" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="profit" name="Est. Profit" fill="#15803d" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Detailed Ranked Cards */}
          <div className="space-y-4">
            {result.recommendations.map((crop) => (
              <div key={crop.crop_id} className="card-hover p-6">
                <div className="flex flex-col lg:flex-row lg:items-start justify-between gap-4">
                  <div className="flex items-start gap-4">
                    <div className="h-12 w-12 rounded-2xl bg-brand-700 text-white flex flex-col items-center justify-center shrink-0">
                      <span className="text-[10px] font-semibold leading-none opacity-80">RANK</span>
                      <span className="text-lg font-extrabold leading-tight">#{crop.rank}</span>
                    </div>
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <h3 className="text-xl font-bold text-slate-900">{crop.crop_name}</h3>
                        <span className="rounded-full bg-slate-100 text-slate-600 px-2.5 py-0.5 text-xs font-semibold">
                          {crop.category}
                        </span>
                        <RiskBadge level={crop.oversupply_risk} />
                        {!crop.within_budget && (
                          <span className="rounded-full bg-amber-100 text-amber-800 px-2.5 py-0.5 text-xs font-semibold">
                            Above Budget
                          </span>
                        )}
                      </div>
                      <p className="text-sm text-slate-600 mt-2 leading-relaxed max-w-3xl">
                        {crop.explanation}
                      </p>
                      <div className="flex flex-wrap gap-4 mt-3 text-xs text-slate-600">
                        <span className="inline-flex items-center gap-1">
                          <Droplets className="h-3.5 w-3.5 text-sky-600" />
                          Water: <strong>{crop.water_requirement}</strong>
                        </span>
                        <span className="inline-flex items-center gap-1">
                          <TrendingUp className="h-3.5 w-3.5 text-brand-700" />
                          Demand: <strong>{crop.market_demand}</strong>
                        </span>
                        <span>Supply: <strong>{crop.supply_level}</strong></span>
                        <span className="inline-flex items-center gap-1">
                          <Leaf className="h-3.5 w-3.5 text-emerald-600" />
                          Sustainability: <strong>{crop.sustainability_score}/10</strong>
                        </span>
                        <span>Duration: <strong>{crop.duration_days} days</strong></span>
                      </div>
                    </div>
                  </div>

                  <div className="lg:text-right shrink-0">
                    <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Suitability Score</p>
                    <p className="text-3xl font-extrabold text-brand-700">{crop.suitability_score}%</p>
                    <div className="mt-1.5 h-2 w-32 bg-slate-100 rounded-full overflow-hidden lg:ml-auto">
                      <div className="h-full bg-brand-600 rounded-full" style={{ width: `${crop.suitability_score}%` }} />
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 mt-5 pt-4 border-t border-slate-100 text-xs">
                  <div className="rounded-xl bg-slate-50 p-3">
                    <p className="text-slate-500">Expected Yield</p>
                    <p className="font-bold text-slate-900 mt-0.5">{formatNumber(crop.expected_yield_quintals)} qtl</p>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3">
                    <p className="text-slate-500">Est. Cost</p>
                    <p className="font-bold text-slate-900 mt-0.5">{formatINR(crop.estimated_cost_inr)}</p>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3">
                    <p className="text-slate-500">Exp. Price / qtl</p>
                    <p className="font-bold text-slate-900 mt-0.5">{formatINR(crop.expected_market_price_inr)}</p>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3">
                    <p className="text-slate-500">Exp. Revenue</p>
                    <p className="font-bold text-slate-900 mt-0.5">{formatINR(crop.expected_revenue_inr)}</p>
                  </div>
                  <div className={`rounded-xl p-3 col-span-2 sm:col-span-1 ${crop.expected_profit_inr >= 0 ? 'bg-emerald-50' : 'bg-rose-50'}`}>
                    <p className={crop.expected_profit_inr >= 0 ? 'text-emerald-700' : 'text-rose-700'}>
                      Exp. Profit ({crop.roi_percent}% ROI)
                    </p>
                    <p className={`font-bold mt-0.5 ${crop.expected_profit_inr >= 0 ? 'text-emerald-900' : 'text-rose-900'}`}>
                      {formatINR(crop.expected_profit_inr)}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
