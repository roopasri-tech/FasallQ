import { Link, Outlet } from 'react-router-dom';
import BrandLogo from '../components/BrandLogo';
import { useAuth } from '../context/AuthContext';

export default function PublicLayout() {
  const { isAuthenticated, isAdmin } = useAuth();

  return (
    <div className="min-h-screen flex flex-col bg-earth-50">
      <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/95 backdrop-blur">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <Link to="/">
            <BrandLogo />
          </Link>

          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-600">
            <a href="#features" className="hover:text-brand-700 transition">Features</a>
            <a href="#how-it-works" className="hover:text-brand-700 transition">How It Works</a>
            <Link to="/market-intelligence" className="hover:text-brand-700 transition">Market Data</Link>
            <Link to="/risk-analysis" className="hover:text-brand-700 transition">Risk Insights</Link>
          </nav>

          <div className="flex items-center gap-2.5">
            {isAuthenticated ? (
              <Link to={isAdmin ? '/admin' : '/dashboard'} className="btn-primary">
                Open Dashboard
              </Link>
            ) : (
              <>
                <Link to="/admin/login" className="hidden sm:inline-flex text-xs font-semibold text-slate-500 hover:text-brand-700 px-2.5 py-2">
                  Admin Portal
                </Link>
                <Link to="/login" className="btn-secondary">
                  Login
                </Link>
                <Link to="/register" className="btn-primary">
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-4 text-xs text-slate-500">
          <div>
            <p className="font-semibold text-slate-800">
              FasalIQ – AI-Powered Market Intelligence and Sustainable Crop Planning System
            </p>
            <p className="mt-1">
              Academic B.Tech Final-Year Project • Uses clearly-labeled SAMPLE_DEMO_DATA for demonstration. Predictions are estimates, not guarantees.
            </p>
          </div>
          <div className="flex flex-wrap gap-4">
            <Link to="/login" className="hover:text-brand-700">Farmer Login</Link>
            <Link to="/register" className="hover:text-brand-700">Register</Link>
            <Link to="/admin/login" className="hover:text-brand-700">Admin Login</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
