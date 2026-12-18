import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { LogIn } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { AlertBanner } from '../components/ui/CommonUI';
import { extractApiError } from '../utils/formatters';

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const from = location.state?.from?.pathname || '/dashboard';

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const user = await login({ email, password });
      navigate(user.role === 'admin' ? '/admin' : from, { replace: true });
    } catch (err) {
      setError(extractApiError(err, 'Invalid email or password.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="card p-7 sm:p-8 shadow-card">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-slate-900">Farmer Login</h2>
        <p className="text-sm text-slate-500 mt-1">
          Sign in to access your farm details, AI plans, and market dashboard.
        </p>
      </div>

      {error && <div className="mb-4"><AlertBanner message={error} onClose={() => setError('')} /></div>}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="label-text" htmlFor="email">Email Address</label>
          <input
            id="email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="farmer@fasaliq.com"
            className="input-field"
          />
        </div>

        <div>
          <label className="label-text" htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter your password"
            className="input-field"
          />
        </div>

        <button type="submit" disabled={submitting} className="w-full btn-primary py-3">
          <LogIn className="h-4 w-4" />
          {submitting ? 'Signing In...' : 'Sign In'}
        </button>
      </form>

      <div className="mt-5 rounded-xl bg-brand-50 border border-brand-100 p-3.5 text-xs text-brand-900">
        <p className="font-semibold">Local Seed Demo Account:</p>
        <p className="mt-0.5 text-brand-800">Configure credentials via <code>backend/.env</code> (see <code>LOCAL_SETUP.md</code>).</p>
      </div>

      <div className="mt-6 flex items-center justify-between text-sm text-slate-600">
        <Link to="/register" className="font-semibold text-brand-700 hover:underline">
          Create farmer account
        </Link>
        <Link to="/admin/login" className="text-slate-500 hover:text-brand-700 font-medium">
          Admin Login →
        </Link>
      </div>
    </div>
  );
}
