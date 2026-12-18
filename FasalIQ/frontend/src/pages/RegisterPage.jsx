import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { UserPlus } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { AlertBanner } from '../components/ui/CommonUI';
import { INDIAN_STATES } from '../utils/constants';
import { extractApiError } from '../utils/formatters';

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    phone: '',
    state: 'Maharashtra',
    district: '',
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (form.password.length < 8) {
      setError('Password must be at least 8 characters long.');
      return;
    }
    setSubmitting(true);
    try {
      await register(form);
      navigate('/dashboard');
    } catch (err) {
      setError(extractApiError(err, 'Registration failed. Please check your details.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="card p-7 sm:p-8 shadow-card">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-slate-900">Create Farmer Account</h2>
        <p className="text-sm text-slate-500 mt-1">
          Start generating AI crop recommendations and profit plans.
        </p>
      </div>

      {error && <div className="mb-4"><AlertBanner message={error} onClose={() => setError('')} /></div>}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="label-text" htmlFor="full_name">Full Name</label>
          <input
            id="full_name"
            name="full_name"
            required
            value={form.full_name}
            onChange={handleChange}
            placeholder="e.g. Ramesh Patil"
            className="input-field"
          />
        </div>

        <div>
          <label className="label-text" htmlFor="email">Email Address</label>
          <input
            id="email"
            name="email"
            type="email"
            required
            value={form.email}
            onChange={handleChange}
            placeholder="farmer@example.com"
            className="input-field"
          />
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="label-text" htmlFor="phone">Phone (Optional)</label>
            <input
              id="phone"
              name="phone"
              value={form.phone}
              onChange={handleChange}
              placeholder="10-digit mobile"
              className="input-field"
            />
          </div>
          <div>
            <label className="label-text" htmlFor="district">District</label>
            <input
              id="district"
              name="district"
              value={form.district}
              onChange={handleChange}
              placeholder="e.g. Nashik"
              className="input-field"
            />
          </div>
        </div>

        <div>
          <label className="label-text" htmlFor="state">State</label>
          <select id="state" name="state" value={form.state} onChange={handleChange} className="input-field">
            {INDIAN_STATES.map((st) => (
              <option key={st} value={st}>{st}</option>
            ))}
          </select>
        </div>

        <div>
          <label className="label-text" htmlFor="password">Password (min 8 characters)</label>
          <input
            id="password"
            name="password"
            type="password"
            required
            minLength={8}
            value={form.password}
            onChange={handleChange}
            placeholder="Create a strong password"
            className="input-field"
          />
        </div>

        <button type="submit" disabled={submitting} className="w-full btn-primary py-3">
          <UserPlus className="h-4 w-4" />
          {submitting ? 'Creating Account...' : 'Register Account'}
        </button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-600">
        Already have an account?{' '}
        <Link to="/login" className="font-semibold text-brand-700 hover:underline">
          Sign in here
        </Link>
      </p>
    </div>
  );
}
