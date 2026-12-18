import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  BarChart3,
  Calculator,
  MapPin,
  ShieldAlert,
  Sparkles,
  Sprout,
  TrendingUp,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { useAuth } from '../context/AuthContext';
import { farmerService } from '../services/farmerService';
import { marketService } from '../services/marketService';
import { riskService } from '../services/riskService';
import DataDisclaimerBanner from '../components/DataDisclaimerBanner';
import { LoadingSpinner, PageHeader, RiskBadge, StatCard } from '../components/ui/CommonUI';
import { formatINR } from '../utils/formatters';

export default function FarmerDashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [summary, setSummary] = useState([]);
  const [risks, setRisks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      farmerService.getDashboardStats(),
      marketService.getSummary(),
      riskService.getAnalysis(),
    ])
      .then(([s, m, r]) => {
        setStats(s);
        setSummary(m);
        setRisks(r.items || []);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner label="Loading your agricultural dashboard..." />;

  const chartData = summary.slice(0, 8).map((item) => ({
    crop: item.crop_name.split(' ')[0],
    price: Math.round(item.latest_modal_price_inr),
    demand: item.avg_demand_index,
  }));

  const highRiskItems = risks.filter((r) => r.risk_level === 'High').slice(0, 3);

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Welcome, ${user?.full_name || 'Farmer'}`}
        subtitle="Your personalized snapshot of farm plots, AI plans, mandi trends, and market risks."
        actions={
          <>
            <Link to="/profit-calculator" className="btn-secondary">
              <Calculator className="h-4 w-4" />
              Profit Calculator
            </Link>
            <Link to="/recommendations" className="btn-primary">
              <Sparkles className="h-4 w-4" />
              New Crop Recommendation
            </Link>
          </>
        }
      />

      <DataDisclaimerBanner />

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          label="Registered Farms"
          value={stats?.total_farms ?? 0}
          hint={`${stats?.total_land_acres ?? 0} total acres`}
          icon={MapPin}
          accent="brand"
        />
        <StatCard
          label="Saved AI Plans"
          value={stats?.total_recommendations ?? 0}
          hint={stats?.latest_recommended_crop ? `Latest: ${stats.latest_recommended_crop}` : 'Run your first analysis'}
          icon={Sprout}
          accent="sky"
        />
        <StatCard
          label="Profit Calculations"
          value={stats?.total_profit_calculations ?? 0}
          hint={stats?.latest_estimated_profit_inr != null ? `Latest: ${formatINR(stats.latest_estimated_profit_inr)}` : 'No saved calculation yet'}
          icon={Calculator}
          accent="brand"
        />
        <StatCard
          label="High-Risk Crops"
          value={risks.filter((r) => r.risk_level === 'High').length}
          hint="Oversupply / volatility alerts"
          icon={ShieldAlert}
          accent="rose"
        />
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 card p-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-slate-900">Latest Sample Modal Prices (₹ / Quintal)</h2>
              <p className="text-xs text-slate-500">Top crops across sample APMC markets</p>
            </div>
            <Link to="/price-trends" className="text-xs font-semibold text-brand-700 hover:underline flex items-center gap-1">
              <TrendingUp className="h-3.5 w-3.5" />
              Full Trends
            </Link>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="crop" tick={{ fontSize: 12, fill: '#475569' }} />
                <YAxis tick={{ fontSize: 12, fill: '#475569' }} />
                <Tooltip
                  formatter={(value) => [formatINR(value), 'Modal Price']}
                  contentStyle={{ borderRadius: '12px', border: '1px solid #e2e8f0' }}
                />
                <Bar dataKey="price" fill="#15803d" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-6 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-slate-900">Oversupply Risk Watch</h2>
            <Link to="/risk-analysis" className="text-xs font-semibold text-brand-700 hover:underline">
              View All
            </Link>
          </div>
          <div className="space-y-3 flex-1">
            {highRiskItems.length === 0 ? (
              <p className="text-sm text-slate-500">No high-risk alerts detected in the current dataset.</p>
            ) : (
              highRiskItems.map((item) => (
                <div key={item.crop_id} className="rounded-xl border border-rose-100 bg-rose-50/50 p-3.5">
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-sm font-bold text-slate-900">{item.crop_name}</p>
                    <RiskBadge level={item.risk_level} />
                  </div>
                  <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                    Volatility: <strong>{item.price_volatility_pct}%</strong> • Supply Ratio: <strong>{item.supply_pressure_ratio}x</strong>
                  </p>
                  {item.suggested_alternatives?.length > 0 && (
                    <p className="text-[11px] text-emerald-800 mt-1.5 font-medium">
                      Lower-risk alternatives: {item.suggested_alternatives.slice(0, 2).join(', ')}
                    </p>
                  )}
                </div>
              ))
            )}
          </div>
          <div className="mt-4 pt-4 border-t border-slate-100 grid grid-cols-2 gap-2">
            <Link to="/market-intelligence" className="btn-secondary text-xs py-2">
              <BarChart3 className="h-3.5 w-3.5" />
              Market Intel
            </Link>
            <Link to="/farms" className="btn-secondary text-xs py-2">
              <MapPin className="h-3.5 w-3.5" />
              Manage Farms
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
