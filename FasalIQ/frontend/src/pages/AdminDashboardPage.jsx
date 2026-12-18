import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  BarChart3,
  Database,
  Sparkles,
  Sprout,
  UploadCloud,
  Users,
} from 'lucide-react';
import { adminService } from '../services/adminService';
import DataDisclaimerBanner from '../components/DataDisclaimerBanner';
import { LoadingSpinner, PageHeader, StatCard } from '../components/ui/CommonUI';
import { formatDate } from '../utils/formatters';

export default function AdminDashboardPage() {
  const [overview, setOverview] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminService
      .getOverview()
      .then((data) => setOverview(data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner label="Loading admin overview..." />;

  const m = overview?.metrics || {};

  return (
    <div className="space-y-6">
      <PageHeader
        title="Admin Dashboard"
        subtitle="Monitor platform usage, crop master data, market price records, dataset uploads, and audit logs."
        actions={
          <>
            <Link to="/admin/crops" className="btn-secondary">
              <Sprout className="h-4 w-4" />
              Manage Crops
            </Link>
            <Link to="/admin/datasets" className="btn-primary">
              <UploadCloud className="h-4 w-4" />
              Upload CSV Dataset
            </Link>
          </>
        }
      />

      <DataDisclaimerBanner message={m.data_source_notice} />

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Registered Users" value={m.total_users ?? 0} hint={`${m.total_farmers ?? 0} farmers • ${m.total_admins ?? 0} admins`} icon={Users} accent="brand" />
        <StatCard label="Active Crops" value={m.total_crops ?? 0} hint={`${m.total_markets ?? 0} APMC markets`} icon={Sprout} accent="sky" />
        <StatCard label="Market Records" value={(m.total_market_prices ?? 0) + (m.total_market_arrivals ?? 0)} hint={`${m.total_market_prices ?? 0} prices • ${m.total_market_arrivals ?? 0} arrivals`} icon={BarChart3} accent="amber" />
        <StatCard label="AI Plans Generated" value={m.total_recommendations ?? 0} hint={`${m.total_profit_calculations ?? 0} saved profit calcs`} icon={Sparkles} accent="brand" />
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card overflow-hidden">
          <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900">Recent Audit Logs</h2>
            <Database className="h-4 w-4 text-slate-400" />
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
                <tr>
                  <th className="px-4 py-2.5">Action</th>
                  <th className="px-4 py-2.5">User</th>
                  <th className="px-4 py-2.5">Details</th>
                  <th className="px-4 py-2.5">When</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {(overview?.recent_logs || []).map((log) => (
                  <tr key={log.id}>
                    <td className="px-4 py-2.5 font-semibold text-brand-800">{log.action}</td>
                    <td className="px-4 py-2.5 text-slate-600">{log.user_email || 'System'}</td>
                    <td className="px-4 py-2.5 text-slate-600 max-w-xs truncate">{log.details || log.resource_type}</td>
                    <td className="px-4 py-2.5 text-slate-400 whitespace-nowrap">{formatDate(log.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card overflow-hidden">
          <div className="px-6 py-4 border-b border-slate-100">
            <h2 className="text-base font-bold text-slate-900">Recent Users</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
                <tr>
                  <th className="px-4 py-2.5">Name</th>
                  <th className="px-4 py-2.5">Email</th>
                  <th className="px-4 py-2.5">Role</th>
                  <th className="px-4 py-2.5">Joined</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {(overview?.recent_users || []).map((u) => (
                  <tr key={u.id}>
                    <td className="px-4 py-2.5 font-semibold text-slate-900">{u.full_name}</td>
                    <td className="px-4 py-2.5 text-slate-600">{u.email}</td>
                    <td className="px-4 py-2.5">
                      <span className={`rounded-full px-2 py-0.5 font-semibold capitalize ${u.role === 'admin' ? 'bg-brand-100 text-brand-800' : 'bg-slate-100 text-slate-700'}`}>
                        {u.role}
                      </span>
                    </td>
                    <td className="px-4 py-2.5 text-slate-400">{formatDate(u.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
