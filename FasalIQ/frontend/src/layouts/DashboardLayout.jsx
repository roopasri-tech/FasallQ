import { useState } from 'react';
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  BarChart3,
  Calculator,
  Database,
  History,
  LayoutDashboard,
  LogOut,
  MapPin,
  Menu,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Sprout,
  TrendingUp,
  UploadCloud,
  UserCircle,
  X,
} from 'lucide-react';
import BrandLogo from '../components/BrandLogo';
import { useAuth } from '../context/AuthContext';

const farmerNav = [
  { label: 'Dashboard', to: '/dashboard', icon: LayoutDashboard },
  { label: 'AI Recommendations', to: '/recommendations', icon: Sparkles },
  { label: 'Market Intelligence', to: '/market-intelligence', icon: BarChart3 },
  { label: 'Crop Price Trends', to: '/price-trends', icon: TrendingUp },
  { label: 'Demand & Supply', to: '/demand-supply', icon: Database },
  { label: 'Profit Calculator', to: '/profit-calculator', icon: Calculator },
  { label: 'Market Risk Analysis', to: '/risk-analysis', icon: ShieldAlert },
  { label: 'History', to: '/history', icon: History },
  { label: 'Farm Details', to: '/farms', icon: MapPin },
  { label: 'My Profile', to: '/profile', icon: UserCircle },
];

const adminNav = [
  { label: 'Admin Dashboard', to: '/admin', icon: ShieldCheck, end: true },
  { label: 'Crop Management', to: '/admin/crops', icon: Sprout },
  { label: 'Market Data', to: '/admin/market-data', icon: BarChart3 },
  { label: 'Dataset Upload', to: '/admin/datasets', icon: UploadCloud },
];

export default function DashboardLayout() {
  const { user, isAdmin, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const renderLinks = (items) =>
    items.map(({ label, to, icon: Icon, end }) => (
      <NavLink
        key={to}
        to={to}
        end={end}
        onClick={() => setSidebarOpen(false)}
        className={({ isActive }) =>
          `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
            isActive
              ? 'bg-brand-700 text-white shadow-sm'
              : 'text-slate-600 hover:bg-brand-50 hover:text-brand-800'
          }`
        }
      >
        <Icon className="h-4 w-4 shrink-0" />
        <span>{label}</span>
      </NavLink>
    ));

  const sidebarContent = (
    <div className="flex h-full flex-col bg-white border-r border-slate-200">
      <div className="flex items-center justify-between px-5 h-16 border-b border-slate-100">
        <Link to="/" onClick={() => setSidebarOpen(false)}>
          <BrandLogo />
        </Link>
        <button
          type="button"
          className="lg:hidden p-1.5 rounded-lg text-slate-500 hover:bg-slate-100"
          onClick={() => setSidebarOpen(false)}
          aria-label="Close navigation menu"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-6">
        <div>
          <p className="px-3.5 mb-2 text-[10px] font-bold uppercase tracking-widest text-slate-400">
            Farmer Workspace
          </p>
          <div className="space-y-1">{renderLinks(farmerNav)}</div>
        </div>

        {isAdmin && (
          <div>
            <p className="px-3.5 mb-2 text-[10px] font-bold uppercase tracking-widest text-brand-700">
              Administration
            </p>
            <div className="space-y-1">{renderLinks(adminNav)}</div>
          </div>
        )}
      </nav>

      <div className="border-t border-slate-100 p-4">
        <div className="flex items-center gap-3 mb-3 px-1">
          <div className="h-9 w-9 rounded-full bg-brand-100 text-brand-800 flex items-center justify-center font-bold text-sm shrink-0">
            {(user?.full_name || 'U').charAt(0).toUpperCase()}
          </div>
          <div className="min-w-0">
            <p className="text-sm font-semibold text-slate-900 truncate">{user?.full_name || 'Guest'}</p>
            <p className="text-xs text-slate-500 capitalize truncate">{user?.role || 'Visitor'}</p>
          </div>
        </div>
        {user ? (
          <button
            type="button"
            onClick={handleLogout}
            className="w-full btn-secondary text-xs py-2"
          >
            <LogOut className="h-3.5 w-3.5" />
            Sign Out
          </button>
        ) : (
          <Link to="/login" className="w-full btn-primary text-xs py-2">
            Sign In
          </Link>
        )}
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-earth-50 flex">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block lg:w-64 lg:shrink-0 lg:sticky lg:top-0 lg:h-screen">
        {sidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs"
            onClick={() => setSidebarOpen(false)}
          />
          <aside className="relative z-10 w-64 max-w-[85vw] h-full">{sidebarContent}</aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="sticky top-0 z-20 h-16 bg-white/95 backdrop-blur border-b border-slate-200/80 px-4 sm:px-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-50"
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <span className="hidden sm:inline-flex items-center gap-1.5 rounded-full bg-brand-50 border border-brand-200 px-3 py-1 text-[11px] font-semibold text-brand-800">
              <span className="h-1.5 w-1.5 rounded-full bg-brand-600" />
              SAMPLE_DEMO_DATA Active
            </span>
          </div>

          <div className="flex items-center gap-2.5">
            <Link to="/recommendations" className="btn-primary text-xs px-3.5 py-2">
              <Sparkles className="h-3.5 w-3.5" />
              Get Crop Plan
            </Link>
          </div>
        </header>

        <main className="flex-1 px-4 sm:px-6 lg:px-8 py-6 max-w-[1440px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
