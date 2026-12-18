import { Info } from 'lucide-react';

export default function DataDisclaimerBanner({ message }) {
  return (
    <div className="flex items-start gap-2.5 rounded-xl border border-amber-200 bg-amber-50/90 px-4 py-3 text-xs text-amber-900">
      <Info className="h-4 w-4 text-amber-600 shrink-0 mt-0.5" />
      <p className="leading-relaxed">
        <strong className="font-semibold">Transparency Notice:</strong>{' '}
        {message ||
          'Market prices, arrivals, and AI insights currently use clearly-labeled SAMPLE_DEMO_DATA for academic demonstration and can be replaced with verified AGMARKNET/CSV feeds. Predictions are estimates, not guaranteed future outcomes.'}
      </p>
    </div>
  );
}
