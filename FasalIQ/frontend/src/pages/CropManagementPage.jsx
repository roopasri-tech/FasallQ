import { useEffect, useState } from 'react';
import { Edit2, Plus, Trash2, X } from 'lucide-react';
import { cropService } from '../services/cropService';
import { AlertBanner, LoadingSpinner, PageHeader } from '../components/ui/CommonUI';
import { CROP_CATEGORIES, WATER_LEVELS } from '../utils/constants';
import { extractApiError, formatINR } from '../utils/formatters';

const EMPTY_CROP = {
  name: '',
  category: 'Cereal',
  seasons: 'Kharif,Rabi',
  suitable_soils: 'Loamy,Alluvial',
  ideal_ph_min: 6.0,
  ideal_ph_max: 7.5,
  water_requirement: 'Medium',
  duration_days: 120,
  avg_yield_quintal_per_acre: 10,
  avg_cost_per_acre_inr: 15000,
  baseline_price_per_quintal_inr: 2500,
  sustainability_score: 7.5,
  suitable_states: 'All',
  description: '',
  is_active: true,
};

export default function CropManagementPage() {
  const [crops, setCrops] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(EMPTY_CROP);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState({ type: '', text: '' });

  const loadCrops = async () => {
    setLoading(true);
    try {
      const data = await cropService.list({ include_inactive: true });
      setCrops(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCrops();
  }, []);

  const openAdd = () => {
    setEditingId(null);
    setForm(EMPTY_CROP);
    setShowForm(true);
  };

  const openEdit = (crop) => {
    setEditingId(crop.id);
    setForm({
      name: crop.name,
      category: crop.category,
      seasons: crop.seasons,
      suitable_soils: crop.suitable_soils,
      ideal_ph_min: crop.ideal_ph_min,
      ideal_ph_max: crop.ideal_ph_max,
      water_requirement: crop.water_requirement,
      duration_days: crop.duration_days,
      avg_yield_quintal_per_acre: crop.avg_yield_quintal_per_acre,
      avg_cost_per_acre_inr: crop.avg_cost_per_acre_inr,
      baseline_price_per_quintal_inr: crop.baseline_price_per_quintal_inr,
      sustainability_score: crop.sustainability_score,
      suitable_states: crop.suitable_states,
      description: crop.description || '',
      is_active: crop.is_active,
    });
    setShowForm(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMsg({ type: '', text: '' });
    const payload = {
      ...form,
      ideal_ph_min: Number(form.ideal_ph_min),
      ideal_ph_max: Number(form.ideal_ph_max),
      duration_days: Number(form.duration_days),
      avg_yield_quintal_per_acre: Number(form.avg_yield_quintal_per_acre),
      avg_cost_per_acre_inr: Number(form.avg_cost_per_acre_inr),
      baseline_price_per_quintal_inr: Number(form.baseline_price_per_quintal_inr),
      sustainability_score: Number(form.sustainability_score),
    };
    try {
      if (editingId) {
        await cropService.update(editingId, payload);
        setMsg({ type: 'success', text: 'Crop updated successfully.' });
      } else {
        await cropService.create(payload);
        setMsg({ type: 'success', text: 'New crop added to catalog.' });
      }
      setShowForm(false);
      await loadCrops();
    } catch (err) {
      setMsg({ type: 'error', text: extractApiError(err) });
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id, name) => {
    if (!window.confirm(`Delete crop "${name}" and its linked market records?`)) return;
    try {
      await cropService.remove(id);
      setMsg({ type: 'success', text: `Deleted crop "${name}".` });
      await loadCrops();
    } catch (err) {
      setMsg({ type: 'error', text: extractApiError(err) });
    }
  };

  if (loading) return <LoadingSpinner label="Loading crop master catalog..." />;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Crop Management"
        subtitle="Create, update, or retire crops used by FasalIQ's recommendation engine and market analytics."
        actions={
          <button type="button" onClick={openAdd} className="btn-primary">
            <Plus className="h-4 w-4" />
            Add New Crop
          </button>
        }
      />

      {msg.text && <AlertBanner type={msg.type} message={msg.text} onClose={() => setMsg({ type: '', text: '' })} />}

      {showForm && (
        <form onSubmit={handleSubmit} className="card p-6 space-y-4 border-brand-200">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900">{editingId ? 'Edit Crop' : 'Create New Crop'}</h2>
            <button type="button" onClick={() => setShowForm(false)} className="text-slate-400 hover:text-slate-700"><X className="h-5 w-5" /></button>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div>
              <label className="label-text">Crop Name</label>
              <input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Category</label>
              <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="input-field">
                {CROP_CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="label-text">Seasons (comma-separated)</label>
              <input required value={form.seasons} onChange={(e) => setForm({ ...form, seasons: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Water Requirement</label>
              <select value={form.water_requirement} onChange={(e) => setForm({ ...form, water_requirement: e.target.value })} className="input-field">
                {WATER_LEVELS.map((w) => <option key={w} value={w}>{w}</option>)}
              </select>
            </div>
            <div className="lg:col-span-2">
              <label className="label-text">Suitable Soils (comma-separated)</label>
              <input required value={form.suitable_soils} onChange={(e) => setForm({ ...form, suitable_soils: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Ideal pH Min</label>
              <input type="number" step="0.1" value={form.ideal_ph_min} onChange={(e) => setForm({ ...form, ideal_ph_min: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Ideal pH Max</label>
              <input type="number" step="0.1" value={form.ideal_ph_max} onChange={(e) => setForm({ ...form, ideal_ph_max: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Avg Yield (qtl/acre)</label>
              <input type="number" step="0.1" required value={form.avg_yield_quintal_per_acre} onChange={(e) => setForm({ ...form, avg_yield_quintal_per_acre: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Avg Cost (₹/acre)</label>
              <input type="number" required value={form.avg_cost_per_acre_inr} onChange={(e) => setForm({ ...form, avg_cost_per_acre_inr: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Baseline Price (₹/qtl)</label>
              <input type="number" required value={form.baseline_price_per_quintal_inr} onChange={(e) => setForm({ ...form, baseline_price_per_quintal_inr: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Sustainability (1–10)</label>
              <input type="number" step="0.1" min="1" max="10" value={form.sustainability_score} onChange={(e) => setForm({ ...form, sustainability_score: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Duration (Days)</label>
              <input type="number" value={form.duration_days} onChange={(e) => setForm({ ...form, duration_days: e.target.value })} className="input-field" />
            </div>
            <div className="lg:col-span-3">
              <label className="label-text">Suitable States</label>
              <input value={form.suitable_states} onChange={(e) => setForm({ ...form, suitable_states: e.target.value })} className="input-field" />
            </div>
            <div className="sm:col-span-2 lg:col-span-4">
              <label className="label-text">Description</label>
              <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="input-field" />
            </div>
          </div>
          <div className="flex justify-end gap-2">
            <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={saving} className="btn-primary">{saving ? 'Saving...' : editingId ? 'Update Crop' : 'Create Crop'}</button>
          </div>
        </form>
      )}

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
              <tr>
                <th className="px-5 py-3">Crop</th>
                <th className="px-4 py-3">Seasons</th>
                <th className="px-4 py-3">Water</th>
                <th className="px-4 py-3 text-right">Avg Yield</th>
                <th className="px-4 py-3 text-right">Cost / Acre</th>
                <th className="px-4 py-3 text-right">Base Price</th>
                <th className="px-4 py-3 text-center">Sustainability</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {crops.map((c) => (
                <tr key={c.id} className="hover:bg-slate-50/70">
                  <td className="px-5 py-3">
                    <p className="font-bold text-slate-900">{c.name}</p>
                    <p className="text-slate-500">{c.category} • pH {c.ideal_ph_min}–{c.ideal_ph_max}</p>
                  </td>
                  <td className="px-4 py-3 text-slate-600">{c.seasons}</td>
                  <td className="px-4 py-3">{c.water_requirement}</td>
                  <td className="px-4 py-3 text-right">{c.avg_yield_quintal_per_acre} qtl</td>
                  <td className="px-4 py-3 text-right">{formatINR(c.avg_cost_per_acre_inr)}</td>
                  <td className="px-4 py-3 text-right font-semibold">{formatINR(c.baseline_price_per_quintal_inr)}</td>
                  <td className="px-4 py-3 text-center font-semibold text-emerald-700">{c.sustainability_score}/10</td>
                  <td className="px-4 py-3 text-right whitespace-nowrap">
                    <button type="button" onClick={() => openEdit(c)} className="p-1.5 text-slate-500 hover:text-brand-700" aria-label="Edit crop">
                      <Edit2 className="h-4 w-4 inline" />
                    </button>
                    <button type="button" onClick={() => handleDelete(c.id, c.name)} className="p-1.5 text-slate-500 hover:text-rose-600" aria-label="Delete crop">
                      <Trash2 className="h-4 w-4 inline" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
