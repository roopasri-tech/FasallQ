import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { AlertBanner } from '../components/ui/CommonUI';
import { extractApiError } from '../utils/formatters';

export default function AdminLoginPage() {
  const { adminLogin } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await adminLogin({ email, password });
      navigate('/admin', { replace: true });
    } catch (err) {
      setError(extractApiError(err, 'Administrator authentication failed.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="card p-7 sm:p-8 shadow-card border-t-4 border-t-brand-800">
      <div className="mb-6 flex items-start gap-3">
        <div className="h-10 w-10 rounded-xl bg-brand-800 text-white flex items-center justify-center shrink-0">
          <ShieldCheck className="h-5 w-5" />
        </div>
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Admin Portal Login</h2>
          <p className="text-sm text-slate-500 mt-0.5">
            Restricted access for crop catalog, market feeds, and CSV imports.
          </p>
        </div>
      </div>

      {error && <div className="mb-4"><AlertBanner message={error} onClose={() => setError('')} /></div>}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="label-text" htmlFor="admin-email">Administrator Email</label>
          <input
            id="admin-email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="admin@fasaliq.com"
            className="input-field"
          />
        </div>

        <div>
          <label className="label-text" htmlFor="admin-password">Password</label>
          <input
            id="admin-password"
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter admin password"
            className="input-field"
          />
        </div>

        <button type="submit" disabled={submitting} className="w-full btn-primary py-3 bg-brand-800 hover:bg-brand-900">
          <ShieldCheck className="h-4 w-4" />
          {submitting ? 'Authenticating...' : 'Sign In as Administrator'}
        </button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-600">
        Are you a farmer?{' '}
        <Link to="/login" className="font-semibold text-brand-700 hover:underline">
          Use Farmer Login
        </Link>
      </p>
    </div>
  );
}
