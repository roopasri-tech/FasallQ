import { useEffect, useState } from 'react';
import { Save, UserCircle } from 'lucide-react';
import { farmerService } from '../services/farmerService';
import { AlertBanner, LoadingSpinner, PageHeader } from '../components/ui/CommonUI';
import { FARMING_TYPES, INDIAN_STATES } from '../utils/constants';
import { extractApiError } from '../utils/formatters';

export default function FarmerProfilePage() {
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    village: '',
    district: '',
    state: '',
    preferred_language: 'English',
    experience_years: 0,
    farming_type: 'Conventional',
    bio: '',
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });

  useEffect(() => {
    farmerService
      .getProfile()
      .then((data) => {
        setForm({
          full_name: data.full_name || '',
          email: data.email || '',
          phone: data.phone || '',
          village: data.village || '',
          district: data.district || '',
          state: data.state || 'Maharashtra',
          preferred_language: data.preferred_language || 'English',
          experience_years: data.experience_years ?? 0,
          farming_type: data.farming_type || 'Conventional',
          bio: data.bio || '',
        });
      })
      .catch((err) => setMessage({ type: 'error', text: extractApiError(err) }))
      .finally(() => setLoading(false));
  }, []);

  const handleChange = (e) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMessage({ type: '', text: '' });
    try {
      await farmerService.updateProfile({
        full_name: form.full_name,
        phone: form.phone,
        village: form.village,
        district: form.district,
        state: form.state,
        preferred_language: form.preferred_language,
        experience_years: Number(form.experience_years) || 0,
        farming_type: form.farming_type,
        bio: form.bio,
      });
      setMessage({ type: 'success', text: 'Farmer profile updated successfully.' });
    } catch (err) {
      setMessage({ type: 'error', text: extractApiError(err) });
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <LoadingSpinner label="Loading profile..." />;

  return (
    <div className="max-w-3xl space-y-6">
      <PageHeader
        title="Farmer Profile"
        subtitle="Keep your personal and regional details up to date for better crop planning context."
      />

      {message.text && (
        <AlertBanner
          type={message.type}
          message={message.text}
          onClose={() => setMessage({ type: '', text: '' })}
        />
      )}

      <form onSubmit={handleSubmit} className="card p-6 sm:p-8 space-y-5">
        <div className="flex items-center gap-4 pb-5 border-b border-slate-100">
          <div className="h-14 w-14 rounded-2xl bg-brand-100 text-brand-700 flex items-center justify-center">
            <UserCircle className="h-8 w-8" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-900">{form.full_name || 'Farmer'}</h2>
            <p className="text-sm text-slate-500">{form.email}</p>
          </div>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="label-text" htmlFor="full_name">Full Name</label>
            <input id="full_name" name="full_name" required value={form.full_name} onChange={handleChange} className="input-field" />
          </div>
          <div>
            <label className="label-text" htmlFor="phone">Phone Number</label>
            <input id="phone" name="phone" value={form.phone} onChange={handleChange} className="input-field" />
          </div>
          <div>
            <label className="label-text" htmlFor="village">Village / Town</label>
            <input id="village" name="village" value={form.village} onChange={handleChange} className="input-field" />
          </div>
          <div>
            <label className="label-text" htmlFor="district">District</label>
            <input id="district" name="district" value={form.district} onChange={handleChange} className="input-field" />
          </div>
          <div>
            <label className="label-text" htmlFor="state">State</label>
            <select id="state" name="state" value={form.state} onChange={handleChange} className="input-field">
              {INDIAN_STATES.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div>
            <label className="label-text" htmlFor="experience_years">Years of Experience</label>
            <input id="experience_years" name="experience_years" type="number" min="0" max="80" value={form.experience_years} onChange={handleChange} className="input-field" />
          </div>
          <div>
            <label className="label-text" htmlFor="farming_type">Farming Practice</label>
            <select id="farming_type" name="farming_type" value={form.farming_type} onChange={handleChange} className="input-field">
              {FARMING_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div>
            <label className="label-text" htmlFor="preferred_language">Preferred Language</label>
            <select id="preferred_language" name="preferred_language" value={form.preferred_language} onChange={handleChange} className="input-field">
              {['English', 'Hindi', 'Marathi', 'Telugu', 'Kannada', 'Punjabi', 'Gujarati'].map((lang) => (
                <option key={lang} value={lang}>{lang}</option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="label-text" htmlFor="bio">Notes / About Your Farming Goals</label>
          <textarea id="bio" name="bio" rows="3" value={form.bio} onChange={handleChange} className="input-field" placeholder="Describe your soil, crop rotation goals, or market preferences..." />
        </div>

        <div className="pt-2">
          <button type="submit" disabled={saving} className="btn-primary px-6">
            <Save className="h-4 w-4" />
            {saving ? 'Saving...' : 'Save Profile Changes'}
          </button>
        </div>
      </form>
    </div>
  );
}
