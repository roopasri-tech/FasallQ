import { useEffect, useState } from 'react';
import { Calculator, Save, Trash2 } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { cropService } from '../services/cropService';
import { profitService } from '../services/profitService';
import DataDisclaimerBanner from '../components/DataDisclaimerBanner';
import { AlertBanner, PageHeader } from '../components/ui/CommonUI';
import { extractApiError, formatDate, formatINR } from '../utils/formatters';

const PIE_COLORS = ['#15803d', '#16a34a', '#0284c7', '#d97706', '#0d9488', '#6366f1', '#94a3b8'];

export default function ProfitCalculatorPage() {
  const [crops, setCrops] = useState([]);
  const [comparison, setComparison] = useState([]);
  const [history, setHistory] = useState([]);
  const [result, setResult] = useState(null);
  const [msg, setMsg] = useState({ type: '', text: '' });
  const [submitting, setSubmitting] = useState(false);

  const [form, setForm] = useState({
    crop_id: '',
    crop_name: 'Wheat',
    land_area_acres: 2,
    seed_cost_inr: 5000,
    fertilizer_cost_inr: 7000,
    pesticide_cost_inr: 2500,
    labor_cost_inr: 9000,
    irrigation_cost_inr: 3500,
    machinery_cost_inr: 4500,
    other_cost_inr: 1500,
    expected_yield_quintals: 36,
    expected_price_per_quintal_inr: 2450,
    notes: '',
  });

  const loadData = async () => {
    const [cList, hist, comp] = await Promise.all([
      cropService.list(),
      profitService.getHistory(),
      profitService.compare(Number(form.land_area_acres) || 1),
    ]);
    setCrops(cList);
    setHistory(hist);
    setComparison((comp.items || []).slice(0, 8));
  };

  useEffect(() => {
    loadData().catch(() => {});
  }, []);

  const handleCropPreset = (selectedId) => {
    const crop = crops.find((c) => String(c.id) === String(selectedId));
    if (!crop) return;
    const acres = Number(form.land_area_acres) || 1;
    const totalEst = crop.avg_cost_per_acre_inr * acres;
    setForm((prev) => ({
      ...prev,
      crop_id: crop.id,
      crop_name: crop.name,
      seed_cost_inr: Math.round(totalEst * 0.16),
      fertilizer_cost_inr: Math.round(totalEst * 0.2),
      pesticide_cost_inr: Math.round(totalEst * 0.08),
      labor_cost_inr: Math.round(totalEst * 0.28),
      irrigation_cost_inr: Math.round(totalEst * 0.11),
      machinery_cost_inr: Math.round(totalEst * 0.12),
      other_cost_inr: Math.round(totalEst * 0.05),
      expected_yield_quintals: Number((crop.avg_yield_quintal_per_acre * acres).toFixed(1)),
      expected_price_per_quintal_inr: crop.baseline_price_per_quintal_inr,
    }));
  };

  const handleCalculate = async (save = true) => {
    setSubmitting(true);
    setMsg({ type: '', text: '' });
    try {
      const payload = {
        crop_id: form.crop_id ? Number(form.crop_id) : null,
        crop_name: form.crop_name,
        land_area_acres: Number(form.land_area_acres),
        seed_cost_inr: Number(form.seed_cost_inr) || 0,
        fertilizer_cost_inr: Number(form.fertilizer_cost_inr) || 0,
        pesticide_cost_inr: Number(form.pesticide_cost_inr) || 0,
        labor_cost_inr: Number(form.labor_cost_inr) || 0,
        irrigation_cost_inr: Number(form.irrigation_cost_inr) || 0,
        machinery_cost_inr: Number(form.machinery_cost_inr) || 0,
        other_cost_inr: Number(form.other_cost_inr) || 0,
        expected_yield_quintals: Number(form.expected_yield_quintals),
        expected_price_per_quintal_inr: Number(form.expected_price_per_quintal_inr),
        notes: form.notes || null,
        save,
      };
      const res = await profitService.calculate(payload);
      setResult(res);
      const comp = await profitService.compare(payload.land_area_acres);
      setComparison((comp.items || []).slice(0, 8));
      if (save) {
        const hist = await profitService.getHistory();
        setHistory(hist);
        setMsg({ type: 'success', text: 'Profit calculation computed and saved to database.' });
      }
    } catch (err) {
      setMsg({ type: 'error', text: extractApiError(err) });
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id) => {
    await profitService.remove(id);
    setHistory((prev) => prev.filter((item) => item.id !== id));
  };

  const pieData = result
    ? Object.entries(result.expense_breakdown || {})
        .filter(([, v]) => v > 0)
        .map(([name, value]) => ({ name, value }))
    : [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Profit Calculator"
        subtitle="Estimate cultivation cost, expected revenue, net profit, profit per acre, ROI, and break-even price."
      />

      <DataDisclaimerBanner message="Profit calculations are planning estimates based on entered expenses and assumed yield/prices, not guaranteed future returns." />

      {msg.text && <AlertBanner type={msg.type} message={msg.text} onClose={() => setMsg({ type: '', text: '' })} />}

      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 card p-6 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-100">
            <h2 className="text-base font-bold text-slate-900">Cultivation Cost &amp; Yield Inputs</h2>
            <select
              onChange={(e) => handleCropPreset(e.target.value)}
              defaultValue=""
              className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs bg-white"
            >
              <option value="" disabled>Auto-fill from crop preset...</option>
              {crops.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="label-text">Crop Name</label>
              <input value={form.crop_name} onChange={(e) => setForm({ ...form, crop_name: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Land Area (Acres)</label>
              <input type="number" step="0.1" min="0.1" value={form.land_area_acres} onChange={(e) => setForm({ ...form, land_area_acres: e.target.value })} className="input-field" />
            </div>
            {[
              ['seed_cost_inr', 'Seed Cost (₹)'],
              ['fertilizer_cost_inr', 'Fertilizer Cost (₹)'],
              ['pesticide_cost_inr', 'Pesticide Cost (₹)'],
              ['labor_cost_inr', 'Labor Cost (₹)'],
              ['irrigation_cost_inr', 'Irrigation Cost (₹)'],
              ['machinery_cost_inr', 'Machinery / Fuel Cost (₹)'],
              ['other_cost_inr', 'Other Misc. Cost (₹)'],
            ].map(([key, label]) => (
              <div key={key}>
                <label className="label-text">{label}</label>
                <input
                  type="number"
                  min="0"
                  value={form[key]}
                  onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                  className="input-field"
                />
              </div>
            ))}
            <div>
              <label className="label-text">Expected Total Yield (Quintals)</label>
              <input type="number" step="0.1" min="0.1" value={form.expected_yield_quintals} onChange={(e) => setForm({ ...form, expected_yield_quintals: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Expected Selling Price (₹/Quintal)</label>
              <input type="number" step="10" min="1" value={form.expected_price_per_quintal_inr} onChange={(e) => setForm({ ...form, expected_price_per_quintal_inr: e.target.value })} className="input-field" />
            </div>
            <div className="sm:col-span-2">
              <label className="label-text">Notes (Optional)</label>
              <input value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} placeholder="Season or mandi note..." className="input-field" />
            </div>
          </div>

          <div className="flex flex-wrap gap-3 justify-end">
            <button type="button" disabled={submitting} onClick={() => handleCalculate(false)} className="btn-secondary">
              <Calculator className="h-4 w-4" />
              Preview Estimate
            </button>
            <button type="button" disabled={submitting} onClick={() => handleCalculate(true)} className="btn-primary">
              <Save className="h-4 w-4" />
              {submitting ? 'Saving...' : 'Calculate & Save to DB'}
            </button>
          </div>
        </div>

        <div className="lg:col-span-5 space-y-5">
          {result ? (
            <div className="card p-6 space-y-4">
              <h2 className="text-base font-bold text-slate-900">Result: {result.crop_name} ({result.land_area_acres} Acres)</h2>
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="rounded-xl bg-slate-50 p-3.5">
                  <p className="text-slate-500">Total Cost</p>
                  <p className="text-lg font-extrabold text-slate-900 mt-0.5">{formatINR(result.total_cost_inr)}</p>
                </div>
                <div className="rounded-xl bg-sky-50 p-3.5">
                  <p className="text-sky-700">Expected Revenue</p>
                  <p className="text-lg font-extrabold text-sky-900 mt-0.5">{formatINR(result.expected_revenue_inr)}</p>
                </div>
                <div className={`rounded-xl p-3.5 ${result.expected_profit_inr >= 0 ? 'bg-emerald-50' : 'bg-rose-50'}`}>
                  <p className={result.expected_profit_inr >= 0 ? 'text-emerald-700' : 'text-rose-700'}>Expected Profit</p>
                  <p className={`text-lg font-extrabold mt-0.5 ${result.expected_profit_inr >= 0 ? 'text-emerald-900' : 'text-rose-900'}`}>
                    {formatINR(result.expected_profit_inr)}
                  </p>
                </div>
                <div className="rounded-xl bg-brand-50 p-3.5">
                  <p className="text-brand-700">Profit / Acre</p>
                  <p className="text-lg font-extrabold text-brand-900 mt-0.5">{formatINR(result.profit_per_acre_inr)}</p>
                </div>
              </div>

              <div className="flex justify-between text-xs bg-slate-50 rounded-xl px-4 py-2.5 text-slate-700">
                <span>ROI: <strong>{result.roi_percent}%</strong></span>
                <span>Break-even Price: <strong>{formatINR(result.breakeven_price_per_quintal_inr)}/qtl</strong></span>
              </div>

              {pieData.length > 0 && (
                <div className="h-52">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={72} label={(e) => e.name}>
                        {pieData.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                      </Pie>
                      <Tooltip formatter={(val) => formatINR(val)} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          ) : (
            <div className="card p-8 text-center text-slate-500 text-sm">
              <Calculator className="h-8 w-8 text-brand-700 mx-auto mb-2" />
              Click <strong>Calculate &amp; Save to DB</strong> to view profit breakdown, break-even price, and expense chart.
            </div>
          )}
        </div>
      </div>

      {/* Profitability Comparison Chart */}
      <div className="card p-6">
        <h2 className="text-base font-bold text-slate-900 mb-4">
          Crop Profitability Comparison ({form.land_area_acres} Acres Estimated)
        </h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={comparison.map((c) => ({ name: c.crop_name.split(' ')[0], profit: Math.round(c.expected_profit_inr) }))}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip formatter={(val) => [formatINR(val), 'Est. Profit']} />
              <Bar dataKey="profit" fill="#15803d" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Saved History */}
      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100">
          <h2 className="text-base font-bold text-slate-900">Saved Profit Calculations</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
              <tr>
                <th className="px-5 py-3">Date</th>
                <th className="px-4 py-3">Crop</th>
                <th className="px-4 py-3 text-right">Acres</th>
                <th className="px-4 py-3 text-right">Total Cost</th>
                <th className="px-4 py-3 text-right">Revenue</th>
                <th className="px-4 py-3 text-right">Profit</th>
                <th className="px-4 py-3 text-right">ROI</th>
                <th className="px-4 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {history.length === 0 ? (
                <tr><td colSpan="8" className="px-5 py-6 text-center text-slate-500">No saved profit calculations yet.</td></tr>
              ) : (
                history.map((h) => (
                  <tr key={h.id}>
                    <td className="px-5 py-3 text-slate-500">{formatDate(h.created_at)}</td>
                    <td className="px-4 py-3 font-bold text-slate-900">{h.crop_name}</td>
                    <td className="px-4 py-3 text-right">{h.land_area_acres}</td>
                    <td className="px-4 py-3 text-right">{formatINR(h.total_cost_inr)}</td>
                    <td className="px-4 py-3 text-right">{formatINR(h.expected_revenue_inr)}</td>
                    <td className={`px-4 py-3 text-right font-bold ${h.expected_profit_inr >= 0 ? 'text-emerald-700' : 'text-rose-600'}`}>
                      {formatINR(h.expected_profit_inr)}
                    </td>
                    <td className="px-4 py-3 text-right">{h.roi_percent}%</td>
                    <td className="px-4 py-3 text-right">
                      <button type="button" onClick={() => handleDelete(h.id)} className="text-slate-400 hover:text-rose-600" aria-label="Delete">
                        <Trash2 className="h-4 w-4 inline" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
