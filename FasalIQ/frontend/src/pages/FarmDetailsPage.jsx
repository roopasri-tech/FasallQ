import { useEffect, useState } from 'react';
import { Droplets, Edit2, MapPin, Plus, Trash2, X } from 'lucide-react';
import { farmerService } from '../services/farmerService';
import { AlertBanner, EmptyState, LoadingSpinner, PageHeader } from '../components/ui/CommonUI';
import { INDIAN_STATES, IRRIGATION_SOURCES, SOIL_TYPES, WATER_LEVELS } from '../utils/constants';
import { extractApiError, formatINR } from '../utils/formatters';

const EMPTY_FORM = {
  farm_name: '',
  location: '',
  state: 'Maharashtra',
  land_area_acres: '',
  soil_type: 'Black',
  soil_ph: '',
  water_availability: 'Medium',
  irrigation_source: 'Drip Irrigation',
  default_budget_inr: '',
  previous_crop: '',
  notes: '',
};

export default function FarmDetailsPage() {
  const [farms, setFarms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState({ type: '', text: '' });

  const loadFarms = async () => {
    try {
      const data = await farmerService.listFarms();
      setFarms(data);
    } catch (err) {
      setMsg({ type: 'error', text: extractApiError(err) });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFarms();
  }, []);

  const openAdd = () => {
    setEditingId(null);
    setForm(EMPTY_FORM);
    setShowForm(true);
  };

  const openEdit = (farm) => {
    setEditingId(farm.id);
    setForm({
      farm_name: farm.farm_name,
      location: farm.location,
      state: farm.state,
      land_area_acres: String(farm.land_area_acres),
      soil_type: farm.soil_type,
      soil_ph: farm.soil_ph ?? '',
      water_availability: farm.water_availability,
      irrigation_source: farm.irrigation_source,
      default_budget_inr: farm.default_budget_inr ?? '',
      previous_crop: farm.previous_crop || '',
      notes: farm.notes || '',
    });
    setShowForm(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMsg({ type: '', text: '' });
    const payload = {
      ...form,
      land_area_acres: Number(form.land_area_acres),
      soil_ph: form.soil_ph === '' ? null : Number(form.soil_ph),
      default_budget_inr: form.default_budget_inr === '' ? null : Number(form.default_budget_inr),
    };
    try {
      if (editingId) {
        await farmerService.updateFarm(editingId, payload);
        setMsg({ type: 'success', text: 'Farm plot updated.' });
      } else {
        await farmerService.createFarm(payload);
        setMsg({ type: 'success', text: 'New farm plot added.' });
      }
      setShowForm(false);
      await loadFarms();
    } catch (err) {
      setMsg({ type: 'error', text: extractApiError(err) });
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Remove this farm plot?')) return;
    try {
      await farmerService.deleteFarm(id);
      setMsg({ type: 'success', text: 'Farm plot deleted.' });
      await loadFarms();
    } catch (err) {
      setMsg({ type: 'error', text: extractApiError(err) });
    }
  };

  if (loading) return <LoadingSpinner label="Loading your farm plots..." />;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Farm Details"
        subtitle="Manage your plots, soil types, pH, irrigation setup, and seasonal budgets."
        actions={
          <button type="button" onClick={openAdd} className="btn-primary">
            <Plus className="h-4 w-4" />
            Add Farm Plot
          </button>
        }
      />

      {msg.text && <AlertBanner type={msg.type} message={msg.text} onClose={() => setMsg({ type: '', text: '' })} />}

      {showForm && (
        <form onSubmit={handleSubmit} className="card p-6 space-y-4 border-brand-200">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-slate-900">
              {editingId ? 'Edit Farm Plot' : 'Add New Farm Plot'}
            </h2>
            <button type="button" onClick={() => setShowForm(false)} className="text-slate-400 hover:text-slate-700">
              <X className="h-5 w-5" />
            </button>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <div>
              <label className="label-text">Farm / Plot Name</label>
              <input required value={form.farm_name} onChange={(e) => setForm({ ...form, farm_name: e.target.value })} placeholder="e.g. North Field Plot" className="input-field" />
            </div>
            <div>
              <label className="label-text">Village / Location</label>
              <input required value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} placeholder="e.g. Niphad, Nashik" className="input-field" />
            </div>
            <div>
              <label className="label-text">State</label>
              <select value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} className="input-field">
                {INDIAN_STATES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <div>
              <label className="label-text">Land Area (Acres)</label>
              <input required type="number" step="0.1" min="0.1" value={form.land_area_acres} onChange={(e) => setForm({ ...form, land_area_acres: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Soil Type</label>
              <select value={form.soil_type} onChange={(e) => setForm({ ...form, soil_type: e.target.value })} className="input-field">
                {SOIL_TYPES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <div>
              <label className="label-text">Soil pH (Optional)</label>
              <input type="number" step="0.1" min="3" max="10" value={form.soil_ph} onChange={(e) => setForm({ ...form, soil_ph: e.target.value })} placeholder="e.g. 6.8" className="input-field" />
            </div>
            <div>
              <label className="label-text">Water Availability</label>
              <select value={form.water_availability} onChange={(e) => setForm({ ...form, water_availability: e.target.value })} className="input-field">
                {WATER_LEVELS.map((w) => <option key={w} value={w}>{w}</option>)}
              </select>
            </div>
            <div>
              <label className="label-text">Irrigation Source</label>
              <select value={form.irrigation_source} onChange={(e) => setForm({ ...form, irrigation_source: e.target.value })} className="input-field">
                {IRRIGATION_SOURCES.map((i) => <option key={i} value={i}>{i}</option>)}
              </select>
            </div>
            <div>
              <label className="label-text">Default Budget (₹)</label>
              <input type="number" min="0" value={form.default_budget_inr} onChange={(e) => setForm({ ...form, default_budget_inr: e.target.value })} placeholder="e.g. 75000" className="input-field" />
            </div>
            <div>
              <label className="label-text">Previous Crop Grown</label>
              <input value={form.previous_crop} onChange={(e) => setForm({ ...form, previous_crop: e.target.value })} placeholder="e.g. Soybean" className="input-field" />
            </div>
            <div className="sm:col-span-2">
              <label className="label-text">Notes</label>
              <input value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} placeholder="Drainage, slope, or rotation observations" className="input-field" />
            </div>
          </div>
          <div className="flex justify-end gap-2.5">
            <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">Cancel</button>
            <button type="submit" disabled={saving} className="btn-primary">
              {saving ? 'Saving...' : editingId ? 'Update Plot' : 'Save Farm Plot'}
            </button>
          </div>
        </form>
      )}

      {farms.length === 0 ? (
        <EmptyState
          icon={MapPin}
          title="No farm plots registered yet"
          description="Add your first farm plot so FasalIQ can pre-fill soil, water, and budget values during AI recommendations."
          action={
            <button type="button" onClick={openAdd} className="btn-primary">
              <Plus className="h-4 w-4" />
              Add Your First Farm
            </button>
          }
        />
      ) : (
        <div className="grid md:grid-cols-2 gap-5">
          {farms.map((farm) => (
            <div key={farm.id} className="card-hover p-6 space-y-4">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <h3 className="text-lg font-bold text-slate-900">{farm.farm_name}</h3>
                  <p className="text-xs text-slate-500 flex items-center gap-1 mt-0.5">
                    <MapPin className="h-3.5 w-3.5" />
                    {farm.location}, {farm.state}
                  </p>
                </div>
                <div className="flex gap-1.5">
                  <button type="button" onClick={() => openEdit(farm)} className="p-2 rounded-lg text-slate-500 hover:bg-slate-100 hover:text-brand-700" aria-label="Edit farm">
                    <Edit2 className="h-4 w-4" />
                  </button>
                  <button type="button" onClick={() => handleDelete(farm.id)} className="p-2 rounded-lg text-slate-500 hover:bg-rose-50 hover:text-rose-600" aria-label="Delete farm">
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3 text-xs">
                <div className="rounded-xl bg-slate-50 p-3">
                  <p className="text-slate-500">Area</p>
                  <p className="font-bold text-slate-900 mt-0.5">{farm.land_area_acres} Acres</p>
                </div>
                <div className="rounded-xl bg-slate-50 p-3">
                  <p className="text-slate-500">Soil / pH</p>
                  <p className="font-bold text-slate-900 mt-0.5">{farm.soil_type}{farm.soil_ph ? ` (${farm.soil_ph})` : ''}</p>
                </div>
                <div className="rounded-xl bg-brand-50 p-3">
                  <p className="text-brand-700 flex items-center gap-1"><Droplets className="h-3 w-3" /> Water</p>
                  <p className="font-bold text-brand-900 mt-0.5">{farm.water_availability}</p>
                </div>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-600 pt-2 border-t border-slate-100">
                <span>Irrigation: <strong>{farm.irrigation_source}</strong></span>
                {farm.default_budget_inr && <span>Budget: <strong>{formatINR(farm.default_budget_inr)}</strong></span>}
                {farm.previous_crop && <span>Prev Crop: <strong>{farm.previous_crop}</strong></span>}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
