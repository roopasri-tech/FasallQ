import { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { cropService } from '../services/cropService';
import { marketService } from '../services/marketService';
import DataDisclaimerBanner from '../components/DataDisclaimerBanner';
import { LoadingSpinner, PageHeader } from '../components/ui/CommonUI';
import { formatNumber, formatShortMonth } from '../utils/formatters';

export default function DemandSupplyPage() {
  const [crops, setCrops] = useState([]);
  const [cropId, setCropId] = useState('');
  const [arrivals, setArrivals] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    cropService.list().then((c) => {
      setCrops(c);
      if (c.length > 0) setCropId(String(c[0].id));
    });
  }, []);

  useEffect(() => {
    if (!cropId) return;
    setLoading(true);
    marketService
      .getArrivals(cropId)
      .then((data) => setArrivals(data))
      .finally(() => setLoading(false));
  }, [cropId]);

  const series = (arrivals?.series || []).map((s) => ({
    ...s,
    label: formatShortMonth(s.date),
  }));

  const latestRatio = series.length > 0 ? series[series.length - 1].supply_pressure_ratio : 0;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Crop Demand & Supply Analysis"
        subtitle="Compare monthly mandi arrival tonnes against estimated demand to spot oversupply risk early."
      />

      <DataDisclaimerBanner />

      <div className="card p-4 flex flex-wrap items-center justify-between gap-4">
        <div className="min-w-[220px]">
          <label className="label-text">Select Crop</label>
          <select value={cropId} onChange={(e) => setCropId(e.target.value)} className="input-field py-2">
            {crops.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>

        <div className="rounded-xl bg-slate-50 border border-slate-200 px-4 py-2.5 text-xs">
          <p className="text-slate-500 font-semibold uppercase tracking-wide">Latest Supply Pressure Ratio</p>
          <p className={`text-lg font-extrabold mt-0.5 ${latestRatio >= 1.15 ? 'text-rose-600' : latestRatio >= 0.92 ? 'text-amber-600' : 'text-emerald-700'}`}>
            {formatNumber(latestRatio, 2)}x{' '}
            <span className="text-xs font-medium text-slate-500">
              ({latestRatio >= 1.15 ? 'Oversupply Pressure' : latestRatio >= 0.92 ? 'Balanced' : 'Firm Demand'})
            </span>
          </p>
        </div>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading arrival and demand curves..." />
      ) : (
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="card p-6 lg:col-span-2">
            <h2 className="text-base font-bold text-slate-900 mb-4">
              {arrivals?.crop_name} — Market Arrivals vs. Estimated Demand (Tonnes)
            </h2>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={series}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="arrival_tonnes" name="Arrivals (Tonnes)" fill="#d97706" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="estimated_demand_tonnes" name="Est. Demand (Tonnes)" fill="#15803d" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card p-6 lg:col-span-2">
            <h2 className="text-base font-bold text-slate-900 mb-1">Supply Pressure Ratio Trend</h2>
            <p className="text-xs text-slate-500 mb-4">
              Values above 1.15 indicate arrivals substantially exceed estimated demand (potential price softening).
            </p>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={series}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                  <YAxis domain={[0.4, 'auto']} tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Line
                    type="monotone"
                    dataKey="supply_pressure_ratio"
                    name="Arrival / Demand Ratio"
                    stroke="#0f766e"
                    strokeWidth={2.5}
                    dot={{ r: 4 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
