import { useEffect, useState } from 'react';
import { Plus, Trash2 } from 'lucide-react';
import { cropService } from '../services/cropService';
import { marketService } from '../services/marketService';
import { AlertBanner, LoadingSpinner, PageHeader } from '../components/ui/CommonUI';
import { SEASONS } from '../utils/constants';
import { extractApiError, formatDate, formatINR } from '../utils/formatters';

export default function MarketDataManagementPage() {
  const [crops, setCrops] = useState([]);
  const [markets, setMarkets] = useState([]);
  const [prices, setPrices] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState({ type: '', text: '' });

  const [priceForm, setPriceForm] = useState({
    crop_id: '',
    market_id: '',
    price_date: '2026-01-15',
    season: 'Rabi',
    min_price_inr: '',
    max_price_inr: '',
    modal_price_inr: '',
    demand_index: 60,
    data_source: 'ADMIN_MANUAL_ENTRY',
  });

  const loadMeta = async () => {
    const [c, m] = await Promise.all([cropService.list(), marketService.listMarkets()]);
    setCrops(c);
    setMarkets(m);
    if (c.length > 0 && !priceForm.crop_id) {
      setPriceForm((p) => ({ ...p, crop_id: String(c[0].id) }));
    }
    if (m.length > 0 && !priceForm.market_id) {
      setPriceForm((p) => ({ ...p, market_id: String(m[0].id) }));
    }
  };

  const loadPrices = async (targetPage = page) => {
    setLoading(true);
    try {
      const data = await marketService.listPrices({ page: targetPage, page_size: 20 });
      setPrices(data.items || []);
      setTotal(data.total || 0);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadMeta();
  }, []);

  useEffect(() => {
    loadPrices(page);
  }, [page]);

  const handleAddPrice = async (e) => {
    e.preventDefault();
    setMsg({ type: '', text: '' });
    try {
      await marketService.addPrice({
        ...priceForm,
        crop_id: Number(priceForm.crop_id),
        market_id: Number(priceForm.market_id),
        min_price_inr: Number(priceForm.min_price_inr),
        max_price_inr: Number(priceForm.max_price_inr),
        modal_price_inr: Number(priceForm.modal_price_inr),
        demand_index: Number(priceForm.demand_index),
      });
      setMsg({ type: 'success', text: 'Market price record added.' });
      setPriceForm((p) => ({ ...p, min_price_inr: '', max_price_inr: '', modal_price_inr: '' }));
      loadPrices(1);
      setPage(1);
    } catch (err) {
      setMsg({ type: 'error', text: extractApiError(err) });
    }
  };

  const handleDeletePrice = async (id) => {
    if (!window.confirm('Delete this price record?')) return;
    await marketService.deletePrice(id);
    loadPrices(page);
  };

  const totalPages = Math.max(1, Math.ceil(total / 20));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Market Data Management"
        subtitle="Add verified manual mandi price entries or inspect existing historical records."
      />

      {msg.text && <AlertBanner type={msg.type} message={msg.text} onClose={() => setMsg({ type: '', text: '' })} />}

      <form onSubmit={handleAddPrice} className="card p-6 space-y-4">
        <h2 className="text-base font-bold text-slate-900">Add Market Price Record</h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label className="label-text">Crop</label>
            <select required value={priceForm.crop_id} onChange={(e) => setPriceForm({ ...priceForm, crop_id: e.target.value })} className="input-field">
              {crops.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>
          <div>
            <label className="label-text">Market</label>
            <select required value={priceForm.market_id} onChange={(e) => setPriceForm({ ...priceForm, market_id: e.target.value })} className="input-field">
              {markets.map((m) => <option key={m.id} value={m.id}>{m.name} ({m.state})</option>)}
            </select>
          </div>
          <div>
            <label className="label-text">Date</label>
            <input required type="date" value={priceForm.price_date} onChange={(e) => setPriceForm({ ...priceForm, price_date: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Season</label>
            <select value={priceForm.season} onChange={(e) => setPriceForm({ ...priceForm, season: e.target.value })} className="input-field">
              {SEASONS.map((s) => <option key={s} value={s}>{s}</option>)}
            </select>
          </div>
          <div>
            <label className="label-text">Min Price (₹/qtl)</label>
            <input required type="number" min="1" value={priceForm.min_price_inr} onChange={(e) => setPriceForm({ ...priceForm, min_price_inr: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Max Price (₹/qtl)</label>
            <input required type="number" min="1" value={priceForm.max_price_inr} onChange={(e) => setPriceForm({ ...priceForm, max_price_inr: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Modal Price (₹/qtl)</label>
            <input required type="number" min="1" value={priceForm.modal_price_inr} onChange={(e) => setPriceForm({ ...priceForm, modal_price_inr: e.target.value })} className="input-field" />
          </div>
          <div>
            <label className="label-text">Demand Index (0–100)</label>
            <input type="number" min="0" max="100" value={priceForm.demand_index} onChange={(e) => setPriceForm({ ...priceForm, demand_index: e.target.value })} className="input-field" />
          </div>
        </div>
        <div className="flex justify-end">
          <button type="submit" className="btn-primary">
            <Plus className="h-4 w-4" />
            Add Price Entry
          </button>
        </div>
      </form>

      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-base font-bold text-slate-900">Historical Market Price Records ({total})</h2>
          <div className="flex items-center gap-2 text-xs">
            <button type="button" disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="btn-secondary py-1.5 px-3">Prev</button>
            <span className="text-slate-600">Page {page} / {totalPages}</span>
            <button type="button" disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)} className="btn-secondary py-1.5 px-3">Next</button>
          </div>
        </div>
        {loading ? (
          <LoadingSpinner label="Loading price records..." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
                <tr>
                  <th className="px-5 py-3">Date</th>
                  <th className="px-4 py-3">Crop</th>
                  <th className="px-4 py-3">Market</th>
                  <th className="px-4 py-3">Season</th>
                  <th className="px-4 py-3 text-right">Min</th>
                  <th className="px-4 py-3 text-right">Modal</th>
                  <th className="px-4 py-3 text-right">Max</th>
                  <th className="px-4 py-3">Source</th>
                  <th className="px-4 py-3 text-right">Del</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {prices.map((p) => (
                  <tr key={p.id}>
                    <td className="px-5 py-2.5 text-slate-500 whitespace-nowrap">{formatDate(p.price_date)}</td>
                    <td className="px-4 py-2.5 font-semibold text-slate-900">{p.crop_name}</td>
                    <td className="px-4 py-2.5 text-slate-600">{p.market_name}</td>
                    <td className="px-4 py-2.5">{p.season}</td>
                    <td className="px-4 py-2.5 text-right">{formatINR(p.min_price_inr)}</td>
                    <td className="px-4 py-2.5 text-right font-bold text-brand-700">{formatINR(p.modal_price_inr)}</td>
                    <td className="px-4 py-2.5 text-right">{formatINR(p.max_price_inr)}</td>
                    <td className="px-4 py-2.5 text-[11px] text-slate-500">{p.data_source}</td>
                    <td className="px-4 py-2.5 text-right">
                      <button type="button" onClick={() => handleDeletePrice(p.id)} className="text-slate-400 hover:text-rose-600">
                        <Trash2 className="h-4 w-4 inline" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
