import { useEffect, useState } from 'react';
import { FileSpreadsheet, UploadCloud } from 'lucide-react';
import { adminService } from '../services/adminService';
import { AlertBanner, LoadingSpinner, PageHeader } from '../components/ui/CommonUI';
import { extractApiError, formatDate } from '../utils/formatters';

export default function DatasetUploadPage() {
  const [datasets, setDatasets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [file, setFile] = useState(null);
  const [datasetType, setDatasetType] = useState('market_prices');
  const [sourceLabel, setSourceLabel] = useState('ADMIN_UPLOAD_CSV');
  const [uploading, setUploading] = useState(false);
  const [msg, setMsg] = useState({ type: '', text: '' });
  const [errorsPreview, setErrorsPreview] = useState([]);

  const loadHistory = async () => {
    setLoading(true);
    try {
      const data = await adminService.listDatasets();
      setDatasets(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setMsg({ type: 'error', text: 'Please select a .csv file to upload.' });
      return;
    }
    setUploading(true);
    setMsg({ type: '', text: '' });
    setErrorsPreview([]);
    try {
      const res = await adminService.uploadDataset(file, datasetType, sourceLabel);
      setMsg({ type: res.dataset.imported_count > 0 ? 'success' : 'error', text: res.message });
      setErrorsPreview(res.errors_preview || []);
      setFile(null);
      await loadHistory();
    } catch (err) {
      setMsg({ type: 'error', text: extractApiError(err) });
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Dataset Upload (CSV Import)"
        subtitle="Import verified AGMARKNET exports or custom sample CSV files into PostgreSQL."
      />

      {msg.text && <AlertBanner type={msg.type} message={msg.text} onClose={() => setMsg({ type: '', text: '' })} />}

      <form onSubmit={handleUpload} className="card p-6 space-y-5">
        <div className="grid sm:grid-cols-3 gap-4">
          <div>
            <label className="label-text">Dataset Type</label>
            <select value={datasetType} onChange={(e) => setDatasetType(e.target.value)} className="input-field">
              <option value="market_prices">Market Prices CSV</option>
              <option value="market_arrivals">Market Arrivals CSV</option>
            </select>
          </div>
          <div>
            <label className="label-text">Source Label</label>
            <input value={sourceLabel} onChange={(e) => setSourceLabel(e.target.value)} placeholder="e.g. AGMARKNET_VERIFIED" className="input-field" />
          </div>
          <div>
            <label className="label-text">CSV File (Max 5 MB)</label>
            <input
              type="file"
              accept=".csv,text/csv"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="block w-full text-xs text-slate-600 file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border-0 file:font-semibold file:bg-brand-50 file:text-brand-800 hover:file:bg-brand-100"
            />
          </div>
        </div>

        <div className="rounded-xl bg-slate-50 border border-slate-200 p-4 text-xs text-slate-600 space-y-1">
          <p className="font-bold text-slate-800 flex items-center gap-1.5">
            <FileSpreadsheet className="h-4 w-4 text-brand-700" />
            Required CSV Columns ({datasetType === 'market_prices' ? 'Market Prices' : 'Market Arrivals'}):
          </p>
          {datasetType === 'market_prices' ? (
            <code className="block bg-white border border-slate-200 rounded-lg p-2 mt-1 overflow-x-auto">
              crop_name,market_name,district,state,price_date,season,min_price_inr,max_price_inr,modal_price_inr,demand_index
            </code>
          ) : (
            <code className="block bg-white border border-slate-200 rounded-lg p-2 mt-1 overflow-x-auto">
              crop_name,market_name,district,state,arrival_date,season,arrival_tonnes,estimated_demand_tonnes
            </code>
          )}
          <p className="pt-1 text-slate-500">
            Ready-to-test sample CSV files are included in <code>backend/datasets/</code>.
          </p>
        </div>

        <div className="flex justify-end">
          <button type="submit" disabled={uploading} className="btn-primary px-6">
            <UploadCloud className="h-4 w-4" />
            {uploading ? 'Importing CSV...' : 'Validate & Import CSV'}
          </button>
        </div>

        {errorsPreview.length > 0 && (
          <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-900 space-y-1">
            <p className="font-bold">Skipped Row Details:</p>
            <ul className="list-disc pl-4 space-y-0.5">
              {errorsPreview.map((err, i) => <li key={i}>{err}</li>)}
            </ul>
          </div>
        )}
      </form>

      <div className="card overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100">
          <h2 className="text-base font-bold text-slate-900">Import History</h2>
        </div>
        {loading ? (
          <LoadingSpinner label="Loading upload history..." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
                <tr>
                  <th className="px-5 py-3">Filename</th>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Source</th>
                  <th className="px-4 py-3 text-right">Rows</th>
                  <th className="px-4 py-3 text-right">Imported</th>
                  <th className="px-4 py-3 text-right">Skipped</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {datasets.map((d) => (
                  <tr key={d.id}>
                    <td className="px-5 py-3 font-semibold text-slate-900">{d.filename}</td>
                    <td className="px-4 py-3 text-slate-600">{d.dataset_type}</td>
                    <td className="px-4 py-3 text-slate-500">{d.source_label}</td>
                    <td className="px-4 py-3 text-right">{d.row_count}</td>
                    <td className="px-4 py-3 text-right font-bold text-emerald-700">{d.imported_count}</td>
                    <td className="px-4 py-3 text-right text-amber-700">{d.skipped_count}</td>
                    <td className="px-4 py-3">
                      <span className={`rounded-full px-2 py-0.5 font-semibold capitalize ${
                        d.status === 'completed' ? 'bg-emerald-50 text-emerald-700' :
                        d.status === 'partial' ? 'bg-amber-50 text-amber-700' : 'bg-rose-50 text-rose-700'
                      }`}>
                        {d.status}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-slate-400">{formatDate(d.created_at)}</td>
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
