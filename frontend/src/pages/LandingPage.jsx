import React from 'react';
import { motion } from 'framer-motion';
import {
  ArrowRight,
  Camera,
  Cpu,
  FileText,
  Layers,
  Ruler,
  Scissors,
  ShieldCheck,
  UserCheck,
} from 'lucide-react';

const MALE_STYLES = [
  { name: 'Formal Shirts', styles: 'Classic, Spread, Mandarin, French Cuff' },
  { name: 'Casual Shirts', styles: 'Oxford, Camp Collar, Cuban, Denim' },
  { name: 'T-Shirts & Polos', styles: 'Crew Neck, V-Neck, Polo, Henley' },
  { name: 'Formal Trousers & Pants', styles: 'Flat Front, Single/Double Pleat' },
  { name: 'Jeans & Chinos', styles: 'Slim Tapered, Straight, Relaxed' },
  { name: 'Blazers & Ethnic Wear', styles: 'Two-Button Suit, Kurta, Sherwani' },
];

const FEMALE_STYLES = [
  { name: 'Blouses & Tops', styles: 'Princess Cut, Boat Neck, Sweetheart, Peplum' },
  { name: 'Women\'s Shirts', styles: 'Tailored Button-Down, Mandarin, Wrap' },
  { name: 'Kurtis & Tunics', styles: 'A-Line, Straight, Anarkali, Angrakha' },
  { name: 'Dresses & Gowns', styles: 'Shift, Wrap Dress, Fit & Flare, Maxi' },
  { name: 'Trousers, Pants & Jeans', styles: 'High-Waist, Wide-Leg Palazzo, Cigarette' },
  { name: 'Skirts & Traditional', styles: 'A-Line Midi, Pencil, Lehenga, Salwar Suit' },
];

export default function LandingPage({ onStartMeasurement, onOpenDashboard }) {
  return (
    <div className="min-h-screen bg-[#060B19] text-slate-100">
      {/* HERO SECTION */}
      <section className="relative overflow-hidden border-b border-slate-800/70">
        <div className="pointer-events-none absolute -left-40 -top-40 h-96 w-96 rounded-full bg-cyan-600/15 blur-3xl" />
        <div className="pointer-events-none absolute -right-40 top-20 h-96 w-96 rounded-full bg-blue-600/15 blur-3xl" />

        <div className="mx-auto grid max-w-7xl items-center gap-12 px-4 pt-24 pb-14 sm:px-6 lg:grid-cols-12 lg:px-8 lg:pt-28 lg:pb-20">
          <motion.div
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45 }}
            className="lg:col-span-6"
          >
            <h1 className="font-display text-4xl font-extrabold leading-tight tracking-tight text-white sm:text-5xl lg:text-[54px]">
              Your Perfect Fit Starts{' '}
              <span className="bg-gradient-to-r from-cyan-300 via-blue-400 to-violet-400 bg-clip-text text-transparent">
                With Precision.
              </span>
            </h1>

            <p className="mt-5 max-w-xl text-base leading-relaxed text-slate-300 sm:text-lg">
              Transform body photographs into intelligent tailoring measurements, personalized clothing
              recommendations, and optimized fabric estimates.
            </p>

            <div className="mt-8 flex flex-wrap items-center gap-4">
              <button
                type="button"
                onClick={onStartMeasurement}
                className="inline-flex cursor-pointer items-center gap-2.5 rounded-2xl bg-gradient-to-r from-cyan-500 to-blue-600 px-7 py-3.5 text-base font-semibold text-white shadow-xl shadow-cyan-500/25 transition hover:from-cyan-400 hover:to-blue-500"
              >
                Start Body Measurement
                <ArrowRight className="h-5 w-5" />
              </button>
            </div>

            <div className="mt-10 grid grid-cols-2 gap-3 sm:grid-cols-4">
              {[
                { icon: Cpu, label: 'CV + BodyM ML' },
                { icon: Layers, label: '3D Wireframe Body' },
                { icon: Scissors, label: 'Pattern Fabric Engine' },
                { icon: FileText, label: 'PDF Report' },
              ].map((item) => (
                <div
                  key={item.label}
                  className="glass-card flex items-center gap-2.5 rounded-xl px-3 py-2.5 text-xs font-medium text-slate-200"
                >
                  <item.icon className="h-4 w-4 shrink-0 text-cyan-400" />
                  <span>{item.label}</span>
                </div>
              ))}
            </div>
          </motion.div>

          {/* Static Combined Male & Female Wireframe Image (Home Page Only) */}
          <motion.div
            initial={{ opacity: 0, scale: 0.96 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="relative flex items-center justify-center lg:col-span-6"
          >
            <img
              src="/hero-wireframe-duo.png"
              alt="SmartTailor 360 Male and Female Wireframe Bodies"
              className="max-h-[420px] sm:max-h-[490px] w-auto object-contain drop-shadow-[0_0_32px_rgba(53,214,232,0.25)] select-none"
              draggable={false}
            />
          </motion.div>
        </div>
      </section>

      {/* FEATURES */}
      <section id="features" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="text-center">
          <h2 className="font-display text-3xl font-bold text-white sm:text-4xl">
            Engineered for Tailoring Accuracy & Transparency
          </h2>
          <p className="mx-auto mt-3 max-w-2xl text-sm text-slate-400 sm:text-base">
            Combines MediaPipe Pose landmarks, OpenCV silhouette geometry, and an XGBoost model trained on Amazon BodyM.
          </p>
        </div>

        <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {[
            {
              icon: Camera,
              title: 'CV Quality Gatekeeper',
              desc: 'Checks blur, lighting, contrast, full-body visibility, and pose orientation before estimation—never silently accepting bad photos.',
            },
            {
              icon: Ruler,
              title: 'Height-Calibrated Extraction + ML',
              desc: 'Extracts direct geometric widths from front/side silhouettes and fuses them with our Amazon BodyM regression model.',
            },
            {
              icon: Layers,
              title: '3D Holographic Body',
              desc: 'Inspect glowing circumference loops and directional length lines around a vertically rotating wireframe body.',
            },
            {
              icon: Scissors,
              title: 'Pattern-Geometry Fabric Engine',
              desc: 'Calculates panel widths, fit ease, seam/cutting allowances, and 2D fabric-width strip packing for 44" and 58" bolts.',
            },
            {
              icon: FileText,
              title: '4-Page Illustrated PDF',
              desc: 'Downloads a dynamic ReportLab PDF featuring holographic body diagrams, measurement tables, and fabric totals.',
            },
            {
              icon: ShieldCheck,
              title: 'Privacy-First Processing',
              desc: 'Requires explicit consent before upload. Raw photos are auto-purged after analysis unless you opt to save your profile.',
            },
          ].map((f) => (
            <div key={f.title} className="glass-card rounded-2xl p-6 transition hover:border-cyan-500/40">
              <div className="mb-4 inline-flex h-11 w-11 items-center justify-center rounded-xl bg-cyan-500/15 text-cyan-400">
                <f.icon className="h-5 w-5" />
              </div>
              <h3 className="text-lg font-bold text-white">{f.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-400">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* HOW IT WORKS */}
      <section id="how-it-works" className="border-y border-slate-800/70 bg-slate-950/50 py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <h2 className="font-display text-3xl font-bold text-white">How SmartTailor 360 Works</h2>
            <p className="mt-2 text-sm text-slate-400">From two photographs to a tailor-ready specification in minutes.</p>
          </div>

          <div className="mt-10 grid gap-5 md:grid-cols-5">
            {[
              { step: '01', title: 'Profile & Info', desc: 'Select Male/Female profile and enter height, weight & age.' },
              { step: '02', title: 'Upload Photos', desc: 'Provide front & side full-body photos with explicit consent.' },
              { step: '03', title: 'CV + ML Analysis', desc: 'Quality checks, pose landmarks, and Amazon BodyM ML fusion.' },
              { step: '04', title: '3D & Garments', desc: 'Explore 3D wireframe loops and customize shirts, pants, kurtis & more.' },
              { step: '05', title: 'Fabric & PDF', desc: 'Calculate fabric meters and download your 4-page PDF report.' },
            ].map((s) => (
              <div key={s.step} className="glass-card rounded-2xl p-5">
                <div className="text-xs font-bold tracking-wider text-cyan-400">STEP {s.step}</div>
                <h3 className="mt-2 text-base font-bold text-white">{s.title}</h3>
                <p className="mt-1.5 text-xs leading-relaxed text-slate-400">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* SUPPORTED CATEGORIES & INTERACTIVE STYLE CARDS */}
      <section id="categories" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="text-center mb-10">
          <h2 className="font-display text-3xl font-bold text-white">
            All Clothing Categories & Styles
          </h2>
          <p className="mt-2 text-sm text-slate-400">
            Click any style below to start measuring and estimating fabric for Male/Boys or Female/Girls.
          </p>
        </div>

        <div className="grid gap-8 lg:grid-cols-2">
          {/* Male / Boys */}
          <div className="glass-card rounded-3xl p-7">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-xl font-bold text-cyan-400">Male / Boys Collection</h3>
              <button
                type="button"
                onClick={onStartMeasurement}
                className="cursor-pointer rounded-xl bg-cyan-500/15 px-3 py-1.5 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/25"
              >
                Measure Now →
              </button>
            </div>
            <div className="mt-5 grid gap-3 sm:grid-cols-2">
              {MALE_STYLES.map((item) => (
                <button
                  key={item.name}
                  type="button"
                  onClick={onStartMeasurement}
                  className="cursor-pointer rounded-2xl border border-slate-800 bg-slate-900/60 p-4 text-left transition hover:border-cyan-500/50 hover:bg-slate-900"
                >
                  <div className="text-sm font-bold text-white">{item.name}</div>
                  <div className="mt-1 text-xs text-slate-400">{item.styles}</div>
                </button>
              ))}
            </div>
          </div>

          {/* Female / Girls */}
          <div className="glass-card rounded-3xl p-7">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-xl font-bold text-violet-400">Female / Girls Collection</h3>
              <button
                type="button"
                onClick={onStartMeasurement}
                className="cursor-pointer rounded-xl bg-violet-500/15 px-3 py-1.5 text-xs font-semibold text-violet-300 hover:bg-violet-500/25"
              >
                Measure Now →
              </button>
            </div>
            <div className="mt-5 grid gap-3 sm:grid-cols-2">
              {FEMALE_STYLES.map((item) => (
                <button
                  key={item.name}
                  type="button"
                  onClick={onStartMeasurement}
                  className="cursor-pointer rounded-2xl border border-slate-800 bg-slate-900/60 p-4 text-left transition hover:border-violet-500/50 hover:bg-slate-900"
                >
                  <div className="text-sm font-bold text-white">{item.name}</div>
                  <div className="mt-1 text-xs text-slate-400">{item.styles}</div>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Benefits */}
        <div className="mt-8 glass-card rounded-3xl p-7">
          <h3 className="font-display text-2xl font-bold text-white">Built for Customers & Tailors</h3>
          <div className="mt-5 grid gap-5 md:grid-cols-2">
            <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
              <div className="flex items-center gap-2 font-semibold text-white">
                <UserCheck className="h-5 w-5 text-cyan-400" />
                For Customers
              </div>
              <p className="mt-1.5 text-sm text-slate-400">
                Know exactly how many meters of fabric to buy before visiting the shop, visualize your fit in 3D,
                and share a clean measurement sheet remotely.
              </p>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
              <div className="flex items-center gap-2 font-semibold text-white">
                <Scissors className="h-5 w-5 text-violet-400" />
                For Tailoring Studios
              </div>
              <p className="mt-1.5 text-sm text-slate-400">
                Receive standardized upper & lower body tables, transparent fit-ease breakdowns,
                and clear method tags for every measurement.
              </p>
            </div>
          </div>
          <div className="mt-6 flex flex-wrap gap-3">
            <button
              type="button"
              onClick={onStartMeasurement}
              className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-cyan-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-cyan-500"
            >
              Start Body Measurement
              <ArrowRight className="h-4 w-4" />
            </button>
            <button
              type="button"
              onClick={onOpenDashboard}
              className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-slate-700 px-5 py-2.5 text-sm font-semibold text-slate-200 transition hover:bg-slate-800"
            >
              View Saved Reports
            </button>
          </div>
        </div>
      </section>

      <footer className="border-t border-slate-800/80 bg-[#040711] py-8">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-4 px-4 text-xs text-slate-400 sm:flex-row sm:items-center sm:px-6 lg:px-8">
          <p className="max-w-2xl">
            Privacy & Accuracy Statement: Photographs are processed strictly with explicit consent and automatically
            deleted after analysis unless you opt to save your profile.
          </p>
          <div className="shrink-0 text-slate-500">
            FastAPI • OpenCV • MediaPipe • Amazon BodyM ML • Three.js • ReportLab
          </div>
        </div>
      </footer>
    </div>
  );
}
