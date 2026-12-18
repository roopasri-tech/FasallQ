import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { cropService } from '../services/cropService';
import { marketService } from '../services/marketService';
import DataDisclaimerBanner from '../components/DataDisclaimerBanner';
import { LoadingSpinner, PageHeader } from '../components/ui/CommonUI';
import { formatINR, formatShortMonth } from '../utils/formatters';

export default function PriceTrendsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [crops, setCrops] = useState([]);
  const [markets, setMarkets] = useState([]);
  const [cropId, setCropId] = useState(searchParams.get('cropId') || '');
  const [marketId, setMarketId] = useState('');
  const [trends, setTrends] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([cropService.list(), marketService.listMarkets()]).then(([c, m]) => {
      setCrops(c);
      setMarkets(m);
      if (!cropId && c.length > 0) {
        setCropId(String(c[0].id));
      }
    });
  }, []);

  useEffect(() => {
    if (!cropId) return;
    setLoading(true);
    setSearchParams({ cropId }, { replace: true });
    marketService
      .getTrends(cropId, marketId || undefined)
      .then((data) => setTrends(data))
      .finally(() => setLoading(false));
  }, [cropId, marketId]);

  const seriesData = (trends?.series || []).map((p) => ({
    ...p,
    label: formatShortMonth(p.date),
  }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Crop Price Trends"
        subtitle="Inspect historical min, max, and modal prices, seasonal variations, and cross-market comparisons."
      />

      <DataDisclaimerBanner message={trends?.data_disclaimer} />

      <div className="card p-4 flex flex-wrap items-center gap-4">
        <div className="min-w-[200px]">
          <label className="label-text">Select Crop</label>
          <select value={cropId} onChange={(e) => setCropId(e.target.value)} className="input-field py-2">
            {crops.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>
        <div className="min-w-[220px]">
          <label className="label-text">Filter Market (Optional)</label>
          <select value={marketId} onChange={(e) => setMarketId(e.target.value)} className="input-field py-2">
            <option value="">All Sample Markets (Average)</option>
            {markets.map((m) => <option key={m.id} value={m.id}>{m.name} ({m.state})</option>)}
          </select>
        </div>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading price trend series..." />
      ) : (
        <div className="space-y-6">
          <div className="card p-6">
            <h2 className="text-base font-bold text-slate-900 mb-4">
              {trends?.crop_name} — 12-Month Modal, Min &amp; Max Price Trend (₹/Quintal)
            </h2>
            {seriesData.length === 0 ? (
              <p className="text-sm text-slate-500 py-8 text-center">No price records found for the selected crop/market combination.</p>
            ) : (
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={seriesData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip formatter={(val) => formatINR(val)} />
                    <Legend />
                    <Area type="monotone" dataKey="max_price" name="Max Price" stroke="#0284c7" fill="#e0f2fe" strokeWidth={1.8} />
                    <Area type="monotone" dataKey="modal_price" name="Modal Price" stroke="#15803d" fill="#dcfce7" strokeWidth={2.5} />
                    <Area type="monotone" dataKey="min_price" name="Min Price" stroke="#d97706" fill="#fef3c7" strokeWidth={1.8} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          <div className="grid lg:grid-cols-2 gap-6">
            <div className="card p-6">
              <h2 className="text-base font-bold text-slate-900 mb-4">Seasonal Price Comparison</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={trends?.seasonal_breakdown || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="season" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip formatter={(val) => formatINR(val)} />
                    <Bar dataKey="avg_modal_price_inr" name="Avg Modal Price" fill="#15803d" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card p-6">
              <h2 className="text-base font-bold text-slate-900 mb-4">APMC Market Comparison</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
                    <tr>
                      <th className="px-3 py-2.5">Market</th>
                      <th className="px-3 py-2.5 text-right">Avg Modal</th>
                      <th className="px-3 py-2.5 text-right">Latest</th>
                      <th className="px-3 py-2.5 text-right">Demand</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {(trends?.market_comparison || []).map((mc) => (
                      <tr key={mc.market_id}>
                        <td className="px-3 py-2.5">
                          <p className="font-semibold text-slate-900">{mc.market_name}</p>
                          <p className="text-slate-500">{mc.district}, {mc.state}</p>
                        </td>
                        <td className="px-3 py-2.5 text-right font-semibold">{formatINR(mc.avg_modal_price_inr)}</td>
                        <td className="px-3 py-2.5 text-right text-brand-700 font-semibold">{formatINR(mc.latest_modal_price_inr)}</td>
                        <td className="px-3 py-2.5 text-right">{mc.avg_demand_index}/100</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
