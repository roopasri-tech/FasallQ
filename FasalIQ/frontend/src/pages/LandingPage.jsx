import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  Calculator,
  Database,
  Droplets,
  Leaf,
  ShieldAlert,
  Sparkles,
  TrendingUp,
} from 'lucide-react';
import DataDisclaimerBanner from '../components/DataDisclaimerBanner';

const FEATURES = [
  {
    icon: Sparkles,
    title: 'AI Crop Recommendations',
    desc: 'Combines a RandomForest ML model with soil, pH, water, season, and budget constraints to rank your top 5 crops with clear explanations.',
  },
  {
    icon: TrendingUp,
    title: 'Historical Price Trends',
    desc: 'Compare min, max, and modal mandi prices across 12 months and multiple APMC markets with interactive charts.',
  },
  {
    icon: Database,
    title: 'Demand & Supply Analysis',
    desc: 'Track market arrival tonnes against estimated demand to identify surplus buildup before sowing your next crop.',
  },
  {
    icon: ShieldAlert,
    title: 'Oversupply Risk Alerts',
    desc: 'Low, medium, and high risk flags driven by price volatility and arrival-to-demand pressure, complete with lower-risk alternatives.',
  },
  {
    icon: Calculator,
    title: 'Profit Calculator',
    desc: 'Itemize seed, fertilizer, labor, irrigation, and machinery expenses to calculate net profit, profit per acre, ROI, and break-even price.',
  },
  {
    icon: Leaf,
    title: 'Sustainable Planning',
    desc: 'Sustainability ratings promote water-efficient crop rotation, nitrogen-fixing pulses, and diversified farming income.',
  },
];

const STEPS = [
  { step: '01', title: 'Add Your Farm Profile', desc: 'Specify location, acreage, soil type, optional pH, water availability, and seasonal budget.' },
  { step: '02', title: 'Run Hybrid AI Analysis', desc: 'Our ML model and agronomic engine evaluate 15+ crops alongside market arrival and demand signals.' },
  { step: '03', title: 'Compare Profit & Risk', desc: 'Review expected returns, oversupply risk alerts, and low-risk crop alternatives before planting.' },
  { step: '04', title: 'Save & Track Plans', desc: 'Store profit calculations and recommendations in your PostgreSQL-backed history for every season.' },
];

export default function LandingPage() {
  return (
    <div>
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-b from-white via-brand-50/60 to-earth-50 border-b border-slate-200/70">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-16 sm:py-24">
          <div className="grid lg:grid-cols-12 gap-12 items-center">
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center gap-2 rounded-full bg-brand-100 border border-brand-200 px-3.5 py-1.5 text-xs font-semibold text-brand-800">
                <SproutBadgeIcon />
                AI-Powered Agricultural Market Intelligence
              </div>
              <h1 className="text-4xl sm:text-5xl font-extrabold text-slate-900 tracking-tight leading-[1.12]">
                Choose the Right Crop{' '}
                <span className="text-brand-700">Before You Sow</span>
              </h1>
              <p className="text-base sm:text-lg text-slate-600 leading-relaxed max-w-2xl">
                FasalIQ helps farmers avoid harvest-time oversupply and falling prices by combining
                historical market data, seasonal demand trends, land &amp; water suitability rules,
                and machine learning recommendations in one platform.
              </p>

              <div className="flex flex-wrap gap-3 pt-2">
                <Link to="/register" className="btn-primary px-6 py-3 text-sm">
                  Start Planning Free
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link to="/market-intelligence" className="btn-secondary px-6 py-3 text-sm">
                  <BarChart3 className="h-4 w-4 text-brand-700" />
                  Explore Market Data
                </Link>
              </div>

              <div className="grid grid-cols-3 gap-4 pt-6 max-w-lg border-t border-slate-200">
                <div>
                  <p className="text-2xl font-extrabold text-brand-800">15+</p>
                  <p className="text-xs text-slate-500 mt-0.5">Major Indian Crops</p>
                </div>
                <div>
                  <p className="text-2xl font-extrabold text-brand-800">8</p>
                  <p className="text-xs text-slate-500 mt-0.5">APMC Sample Markets</p>
                </div>
                <div>
                  <p className="text-2xl font-extrabold text-brand-800">Top 5</p>
                  <p className="text-xs text-slate-500 mt-0.5">Ranked AI Suggestions</p>
                </div>
              </div>
            </div>

            <div className="lg:col-span-5">
              <div className="card p-6 sm:p-7 space-y-5 bg-white shadow-card border-brand-100">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wide text-brand-700">
                      Sample Recommendation Snapshot
                    </p>
                    <h3 className="text-lg font-bold text-slate-900 mt-0.5">Rabi • Black Soil • 5 Acres</h3>
                  </div>
                  <span className="rounded-full bg-brand-50 text-brand-700 border border-brand-200 px-2.5 py-1 text-xs font-bold">
                    Demo Preview
                  </span>
                </div>

                <div className="space-y-3">
                  {[
                    { name: 'Chickpea (Gram)', score: 92, risk: 'Low', profit: '₹1,51,875', color: 'bg-emerald-50 text-emerald-700' },
                    { name: 'Mustard', score: 87, risk: 'Low', profit: '₹1,32,400', color: 'bg-emerald-50 text-emerald-700' },
                    { name: 'Wheat', score: 81, risk: 'Low', profit: '₹1,14,000', color: 'bg-emerald-50 text-emerald-700' },
                  ].map((item, idx) => (
                    <div key={item.name} className="rounded-xl border border-slate-100 bg-slate-50/70 p-3.5 flex items-center justify-between gap-3">
                      <div className="flex items-center gap-3">
                        <span className="h-8 w-8 rounded-lg bg-brand-700 text-white text-xs font-bold flex items-center justify-center">
                          #{idx + 1}
                        </span>
                        <div>
                          <p className="text-sm font-bold text-slate-900">{item.name}</p>
                          <p className="text-xs text-slate-500">Suitability: {item.score}%</p>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="text-sm font-bold text-brand-800">{item.profit}</p>
                        <span className={`inline-block rounded-full px-2 py-0.5 text-[10px] font-semibold ${item.color}`}>
                          {item.risk} Risk
                        </span>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="flex items-center justify-between rounded-xl bg-brand-50 px-4 py-3 text-xs text-brand-900">
                  <span className="flex items-center gap-1.5 font-medium">
                    <Droplets className="h-4 w-4 text-brand-700" />
                    Water-smart diversification ready
                  </span>
                  <Link to="/recommendations" className="font-bold text-brand-800 hover:underline">
                    Try Now →
                  </Link>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-10">
            <DataDisclaimerBanner />
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-16 sm:py-20">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <p className="text-xs font-bold uppercase tracking-widest text-brand-700">Platform Capabilities</p>
          <h2 className="text-3xl font-extrabold text-slate-900 mt-2">
            Built for Smarter, Lower-Risk Cultivation
          </h2>
          <p className="text-sm text-slate-600 mt-3">
            From pre-sowing crop selection to post-harvest mandi comparison, every module runs on real APIs and a PostgreSQL database.
          </p>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {FEATURES.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="card-hover p-6">
              <div className="h-11 w-11 rounded-xl bg-brand-50 text-brand-700 flex items-center justify-center mb-4">
                <Icon className="h-5 w-5" />
              </div>
              <h3 className="text-base font-bold text-slate-900">{title}</h3>
              <p className="mt-2 text-sm text-slate-600 leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="bg-white border-y border-slate-200/80 py-16 sm:py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-xl mx-auto mb-12">
            <p className="text-xs font-bold uppercase tracking-widest text-brand-700">Simple Workflow</p>
            <h2 className="text-3xl font-extrabold text-slate-900 mt-2">How FasalIQ Works</h2>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {STEPS.map((item) => (
              <div key={item.step} className="rounded-2xl border border-slate-200/80 bg-earth-50 p-6">
                <span className="text-2xl font-extrabold text-brand-700/80">{item.step}</span>
                <h3 className="text-base font-bold text-slate-900 mt-3">{item.title}</h3>
                <p className="text-sm text-slate-600 mt-2 leading-relaxed">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-16">
        <div className="rounded-3xl bg-gradient-to-r from-brand-800 to-emerald-800 px-8 py-12 text-center text-white shadow-card">
          <h2 className="text-2xl sm:text-3xl font-extrabold">Ready to Plan a Profitable, Sustainable Season?</h2>
          <p className="mt-3 text-sm sm:text-base text-brand-100 max-w-2xl mx-auto">
            Create your free farmer account to save farm plots, generate personalized top-5 AI crop recommendations, and manage profit calculations.
          </p>
          <div className="mt-7 flex flex-wrap justify-center gap-3">
            <Link to="/register" className="inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3 text-sm font-bold text-brand-800 hover:bg-brand-50 transition">
              Create Farmer Account
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link to="/login" className="inline-flex items-center gap-2 rounded-xl border border-white/40 px-6 py-3 text-sm font-semibold text-white hover:bg-white/10 transition">
              Farmer Login
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}

function SproutBadgeIcon() {
  return <span className="h-2 w-2 rounded-full bg-brand-600" />;
}
