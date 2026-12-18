import { Sprout } from 'lucide-react';

export default function BrandLogo({ dark = false, size = 'md' }) {
  const iconBox = size === 'lg' ? 'h-11 w-11 rounded-2xl' : 'h-9 w-9 rounded-xl';
  const iconSize = size === 'lg' ? 'h-6 w-6' : 'h-5 w-5';
  const textClass = size === 'lg' ? 'text-2xl' : 'text-xl';

  return (
    <div className="inline-flex items-center gap-2.5 select-none">
      <div
        className={`${iconBox} bg-brand-700 text-white flex items-center justify-center shadow-sm`}
      >
        <Sprout className={iconSize} />
      </div>
      <div className="leading-none">
        <span
          className={`${textClass} font-display font-extrabold tracking-tight ${
            dark ? 'text-white' : 'text-slate-900'
          }`}
        >
          Fasal<span className={dark ? 'text-brand-300' : 'text-brand-700'}>IQ</span>
        </span>
        <span
          className={`block text-[10px] font-semibold uppercase tracking-widest mt-0.5 ${
            dark ? 'text-brand-200/80' : 'text-slate-500'
          }`}
        >
          Smart Agri Intelligence
        </span>
      </div>
    </div>
  );
}
