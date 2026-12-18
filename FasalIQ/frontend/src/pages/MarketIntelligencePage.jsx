import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowUpRight, Search, TrendingDown, TrendingUp } from 'lucide-react';
import { marketService } from '../services/marketService';
import DataDisclaimerBanner from '../components/DataDisclaimerBanner';
import { LoadingSpinner, PageHeader, RiskBadge } from '../components/ui/CommonUI';
import { SEASONS } from '../utils/constants';
import { formatINR, formatNumber } from '../utils/formatters';

export default function MarketIntelligencePage() {
  const [summary, setSummary] = useState([]);
  const [season, setSeason] = useState('');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  const loadSummary = async (selectedSeason) => {
    setLoading(true);
    try {
      const data = await marketService.getSummary(selectedSeason || undefined);
      setSummary(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSummary(season);
  }, [season]);

  const filtered = summary.filter((item) =>
    item.crop_name.toLowerCase().includes(search.toLowerCase()) ||
    item.category.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-6">
      <PageHeader
        title="Market Intelligence"
        subtitle="Compare crop modal prices, historical range, demand index, arrival volumes, and oversupply status."
        actions={
          <>
            <Link to="/price-trends" className="btn-secondary">Price Trends</Link>
            <Link to="/demand-supply" className="btn-primary">Demand &amp; Supply</Link>
          </>
        }
      />

      <DataDisclaimerBanner />

      <div className="card p-4 flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
        <div className="relative flex-1 max-w-sm">
          <Search className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search crop or category..."
            className="input-field pl-9"
          />
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-slate-500">Season:</span>
          <select value={season} onChange={(e) => setSeason(e.target.value)} className="input-field py-2 w-40">
            <option value="">All Seasons</option>
            {SEASONS.filter((s) => s !== 'Annual').map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
      </div>

      {loading ? (
        <LoadingSpinner label="Loading market intelligence..." />
      ) : (
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-slate-50 text-xs font-semibold uppercase tracking-wide text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="px-5 py-3.5">Crop</th>
                  <th className="px-4 py-3.5 text-right">Latest Modal</th>
                  <th className="px-4 py-3.5 text-right">Avg Price</th>
                  <th className="px-4 py-3.5 text-right">Change</th>
                  <th className="px-4 py-3.5 text-center">Demand Idx</th>
                  <th className="px-4 py-3.5 text-right">Arrivals (t)</th>
                  <th className="px-4 py-3.5">Supply Status</th>
                  <th className="px-4 py-3.5">Risk</th>
                  <th className="px-4 py-3.5 text-right">Explore</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filtered.map((item) => {
                  const isUp = item.price_change_pct >= 0;
                  return (
                    <tr key={item.crop_id} className="hover:bg-brand-50/40 transition">
                      <td className="px-5 py-3.5">
                        <p className="font-bold text-slate-900">{item.crop_name}</p>
                        <p className="text-xs text-slate-500">{item.category} • {item.data_source}</p>
                      </td>
                      <td className="px-4 py-3.5 text-right font-semibold text-slate-900">
                        {formatINR(item.latest_modal_price_inr)}
                      </td>
                      <td className="px-4 py-3.5 text-right text-slate-600">
                        {formatINR(item.avg_modal_price_inr)}
                      </td>
                      <td className="px-4 py-3.5 text-right">
                        <span className={`inline-flex items-center gap-0.5 text-xs font-bold ${isUp ? 'text-emerald-700' : 'text-rose-600'}`}>
                          {isUp ? <TrendingUp className="h-3.5 w-3.5" /> : <TrendingDown className="h-3.5 w-3.5" />}
                          {isUp ? '+' : ''}{item.price_change_pct}%
                        </span>
                      </td>
                      <td className="px-4 py-3.5 text-center">
                        <span className="inline-flex rounded-full bg-brand-50 px-2.5 py-0.5 text-xs font-semibold text-brand-800">
                          {item.avg_demand_index}/100
                        </span>
                      </td>
                      <td className="px-4 py-3.5 text-right text-slate-600">
                        {formatNumber(item.total_arrival_tonnes)}
                      </td>
                      <td className="px-4 py-3.5 text-xs text-slate-600">{item.supply_status}</td>
                      <td className="px-4 py-3.5"><RiskBadge level={item.oversupply_risk} /></td>
                      <td className="px-4 py-3.5 text-right">
                        <Link
                          to={`/price-trends?cropId=${item.crop_id}`}
                          className="inline-flex items-center gap-1 text-xs font-semibold text-brand-700 hover:underline"
                        >
                          Trends <ArrowUpRight className="h-3.5 w-3.5" />
                        </Link>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
