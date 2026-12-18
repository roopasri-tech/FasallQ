import { Link, Outlet } from 'react-router-dom';
import { ShieldCheck, Sprout, TrendingUp } from 'lucide-react';
import BrandLogo from '../components/BrandLogo';

export default function AuthLayout() {
  return (
    <div className="min-h-screen grid lg:grid-cols-2 bg-earth-50">
      <div className="hidden lg:flex flex-col justify-between bg-gradient-to-br from-brand-900 via-brand-800 to-emerald-900 p-12 text-white">
        <Link to="/">
          <BrandLogo dark size="lg" />
        </Link>

        <div className="max-w-md space-y-6">
          <h1 className="text-3xl font-extrabold leading-tight">
            Plan every season with data, not guesswork.
          </h1>
          <p className="text-brand-100 text-sm leading-relaxed">
            FasalIQ combines soil &amp; water suitability rules, machine learning, and mandi market intelligence to reduce oversupply losses and support sustainable farming decisions.
          </p>
          <div className="space-y-4 pt-2">
            {[
              { icon: Sprout, text: 'Top-5 AI crop recommendations tailored to your land & budget' },
              { icon: TrendingUp, text: 'Historical price trends, arrivals & seasonal demand analysis' },
              { icon: ShieldCheck, text: 'Oversupply risk alerts with low-risk crop alternatives' },
            ].map(({ icon: Icon, text }) => (
              <div key={text} className="flex items-start gap-3">
                <div className="h-8 w-8 rounded-lg bg-white/10 flex items-center justify-center shrink-0">
                  <Icon className="h-4 w-4 text-brand-300" />
                </div>
                <p className="text-sm text-brand-50 leading-snug pt-1">{text}</p>
              </div>
            ))}
          </div>
        </div>

        <p className="text-xs text-brand-200/75">
          Note: Market analytics use clearly-labeled SAMPLE_DEMO_DATA until live AGMARKNET feeds are connected.
        </p>
      </div>

      <div className="flex flex-col items-center justify-center p-6 sm:p-10">
        <div className="w-full max-w-md">
          <div className="mb-8 flex justify-center lg:hidden">
            <Link to="/">
              <BrandLogo size="lg" />
            </Link>
          </div>
          <Outlet />
        </div>
      </div>
    </div>
  );
}
