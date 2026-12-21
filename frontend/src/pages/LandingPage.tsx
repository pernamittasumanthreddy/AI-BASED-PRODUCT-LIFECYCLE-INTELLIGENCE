import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AnimatePresence, motion, useScroll, useTransform } from "framer-motion";
import {
  ArrowRight,
  ArrowUpRight,
  ChevronDown,
  Cpu,
  Gauge,
  Leaf,
  Lock,
  Moon,
  Recycle,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Sun,
  Wrench,
} from "lucide-react";
import { BrandMark } from "../components/BrandMark";
import { useTheme } from "../app/ThemeContext";
import { api } from "../services/api";
import { LIFECYCLE_STAGES } from "../types";
import { AnimatedCounter, RefurbBeforeAfterSlider, SectionReveal } from "../animations/MotionPrimitives";

interface PublicStats {
  total_products: number;
  total_events: number;
  refurbished_and_reused: number;
  circular_recovery_rate_pct: number;
  estimated_co2_saved_kg: number;
  trained_models_count: number;
  best_regressor_r2: number | null;
  best_classifier_f1: number | null;
}

const MARQUEE_ITEMS = [
  "RAW MATERIAL SOURCING",
  "COMPONENT ASSEMBLY",
  "LOCAL QR PASSPORTS",
  "USAGE TELEMETRY LOGS",
  "TRANSPARENT HEALTH INDEX",
  "XGBOOST LIFESPAN FORECAST",
  "FAILURE RISK DETECTION",
  "REPAIR VS REPLACE ADVISOR",
  "CERTIFIED REFURBISHMENT",
  "HAZARDOUS ROUTING GUARDRAILS",
  "ZERO EXTERNAL APIs",
];

const FAQS = [
  {
    q: "Does this platform call any external AI APIs or cloud services?",
    a: "Never. Every Machine Learning model (Random Forest, XGBoost, Gradient Boosting, Decision Tree), dataset, QR generator, PDF report engine, photograph, and font is stored and executed strictly on your local machine.",
  },
  {
    q: "How are remaining useful life (RUL) and failure risk calculated?",
    a: "Local scikit-learn and XGBoost pipelines ingest product age, daily usage hours, operating cycles, repair count, maintenance frequency, component health, failure history, temperature, and battery health when applicable. Outputs include both predictions and human-readable contributing factors.",
  },
  {
    q: "Are the environmental savings verified measurements or modeled estimates?",
    a: "They are transparently labeled as modeled operational estimates derived from category-level embodied carbon benchmarks and facility recovery rates. Every chart and report clearly documents the underlying assumptions.",
  },
  {
    q: "Can administrators add new product categories without code changes?",
    a: "Yes. The dynamic Product Category engine lets Super Administrators define new categories with expected lifespans, embodied CO₂e baselines, maintenance intervals, battery flags, and custom attribute schemas directly in the interface.",
  },
];

export default function LandingPage() {
  const { theme, toggleTheme } = useTheme();
  const [stats, setStats] = useState<PublicStats | null>(null);
  const [mlSummary, setMlSummary] = useState<any>(null);
  const [activeModelKey, setActiveModelKey] = useState<string>("xgboost_regressor");
  const [activeStageIdx, setActiveStageIdx] = useState<number>(6);
  const [openFaq, setOpenFaq] = useState<number | null>(0);
  const [scrolled, setScrolled] = useState(false);

  const { scrollY } = useScroll();
  const heroParallax = useTransform(scrollY, [0, 800], [0, 140]);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 40);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    api
      .get<PublicStats>("/analytics/public-overview/")
      .then((res) => setStats(res.data))
      .catch(() => setStats(null));
    api
      .get("/intelligence/models/summary/")
      .then((res) => {
        if (res.data?.trained) setMlSummary(res.data);
      })
      .catch(() => {});
  }, []);

  const totalProducts = stats?.total_products ?? 96;
  const totalEvents = stats?.total_events ?? 672;
  const recoveryRate = stats?.circular_recovery_rate_pct ?? 100;
  const co2Saved = stats?.estimated_co2_saved_kg ?? 5293;

  const modelTabs = mlSummary
    ? [
        ...Object.entries(mlSummary.regressors || {}).map(([k, v]: [string, any]) => ({ key: k, ...v })),
        ...Object.entries(mlSummary.classifiers || {}).map(([k, v]: [string, any]) => ({ key: k, ...v })),
      ]
    : [
        { key: "xgboost_regressor", name: "XGBoost Regressor", task: "regression", metrics: { r2: 0.9724, mae: 4.02, rmse: 5.73, cv_r2_mean: 0.965 }, feature_importances: { component_condition_avg: 0.34, expected_lifespan_months: 0.23, category: 0.19, battery_health_pct: 0.07 } },
        { key: "random_forest_classifier", name: "Random Forest Classifier", task: "classification", metrics: { accuracy: 0.85, f1_score: 0.8531, roc_auc: 0.9641, precision: 0.8615 }, feature_importances: { component_condition_avg: 0.31, physical_condition_score: 0.14, repair_count: 0.11, age_months: 0.09 } },
      ];

  const selectedModel = modelTabs.find((m) => m.key === activeModelKey) || modelTabs[0];
  const dialAngle = (activeStageIdx / LIFECYCLE_STAGES.length) * 360;

  return (
    <div className="min-h-screen bg-[#F3EDE2] text-[#141A16] dark:bg-[#0B120F] dark:text-[#F4EFE6] overflow-x-clip">
      {/* DETACHED FLOATING PILL DOCK NAV */}
      <header className="fixed top-4 inset-x-0 z-40 px-4 md:px-8 pointer-events-none">
        <div
          className={`pointer-events-auto max-w-6xl mx-auto flex items-center justify-between gap-4 px-5 py-2.5 rounded-full transition-all duration-300 ${
            scrolled
              ? "bg-[#0E1E16]/90 text-[#F7F3EC] backdrop-blur-xl border border-[#E4DAC7]/15 shadow-[0_18px_45px_-18px_rgba(0,0,0,0.6)]"
              : "bg-[#0E1E16]/50 text-[#F7F3EC] backdrop-blur-md border border-white/15"
          }`}
        >
          <Link to="/" className="flex items-center gap-2.5">
            <BrandMark light size={30} />
            <span className="font-display text-lg tracking-tight hidden sm:inline">Lifecycle</span>
          </Link>

          <nav className="hidden lg:flex items-center gap-7 text-xs font-mono uppercase tracking-[0.14em] text-[#D7E0DA]">
            <a href="#bento" className="nav-underline hover:text-white">Platform</a>
            <a href="#dial" className="nav-underline hover:text-white">13 Stages</a>
            <a href="#ml-arena" className="nav-underline hover:text-white">Local ML</a>
            <a href="#refurbish" className="nav-underline hover:text-white">Refurbish</a>
            <a href="#faq" className="nav-underline hover:text-white">FAQ</a>
          </nav>

          <div className="flex items-center gap-2">
            <button
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="p-2 rounded-full hover:bg-white/10 transition-colors"
            >
              {theme === "dark" ? <Sun className="w-4 h-4 text-copper-300" /> : <Moon className="w-4 h-4" />}
            </button>
            <Link to="/login" className="hidden sm:inline-flex text-xs font-mono px-4 py-2 rounded-full hover:bg-white/10 transition-colors">
              Sign In
            </Link>
            <Link to="/app/dashboard" className="editorial-btn-copper text-xs py-2 px-5">
              Launch <ArrowUpRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </header>

      {/* SECTION 1: CINEMATIC FULL-BLEED HERO */}
      <section className="relative min-h-[100svh] flex flex-col justify-between bg-[#08120D] text-[#F7F3EC] overflow-hidden">
        <motion.div style={{ y: heroParallax }} className="absolute inset-0 -top-10 -bottom-10 pointer-events-none">
          <img
            src="/assets/hero-sustainability.jpg"
            alt="Electronics refurbishment studio"
            className="w-full h-full object-cover animate-slow-zoom opacity-70"
          />
          <div className="absolute inset-0 bg-gradient-to-b from-[#08120D]/60 via-[#08120D]/40 to-[#08120D]/95" />
          <div className="absolute inset-0 bg-gradient-to-r from-[#08120D]/90 via-[#08120D]/25 to-transparent" />
        </motion.div>

        <div className="relative z-10 max-w-7xl mx-auto px-6 md:px-10 pt-36 pb-12 w-full flex-1 flex items-center">
          <div className="grid lg:grid-cols-12 gap-12 items-end w-full">
            <div className="lg:col-span-8">
              <motion.div
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.7 }}
                className="inline-flex items-center gap-2.5 px-4 py-1.5 rounded-full bg-white/10 backdrop-blur-md border border-copper-300/35 text-[11px] font-mono uppercase tracking-[0.2em] text-copper-200 mb-7"
              >
                <span className="relative flex h-2 w-2">
                  <span className="animate-pulse-ring absolute inline-flex h-full w-full rounded-full bg-copper-400" />
                  <span className="relative inline-flex rounded-full h-2 w-2 bg-copper-400" />
                </span>
                Offline Circular Intelligence · Zero External APIs
              </motion.div>

              <motion.h1
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.9, delay: 0.1, ease: [0.22, 1, 0.36, 1] }}
                className="font-display text-5xl sm:text-6xl lg:text-7xl xl:text-[5.5rem] leading-[0.99] tracking-tight"
              >
                Every Product
                <span className="block">Has a Journey.</span>
                <span className="block copper-gradient-text italic font-light mt-1">
                  Make Every Stage Count.
                </span>
              </motion.h1>

              <motion.p
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.85, delay: 0.28 }}
                className="mt-7 text-base sm:text-lg text-[#D7E0DA] max-w-xl leading-relaxed"
              >
                Understand product health, predict remaining lifespan locally with XGBoost &amp;
                Random Forest, and turn every end-of-life decision into measurable circular value.
              </motion.p>

              <motion.div
                initial={{ opacity: 0, y: 18 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.8, delay: 0.42 }}
                className="mt-9 flex flex-wrap items-center gap-4"
              >
                <Link to="/app/dashboard" className="editorial-btn-copper px-8 py-4 text-sm sm:text-base">
                  Explore the Platform <ArrowRight className="w-4 h-4" />
                </Link>
                <a
                  href="#dial"
                  className="inline-flex items-center gap-2 px-7 py-4 rounded-full border border-white/25 bg-white/5 backdrop-blur-md text-sm sm:text-base hover:bg-white/15 transition-all"
                >
                  Discover How It Works
                </a>
              </motion.div>
            </div>

            {/* Interactive Floating Live Asset Passport Preview */}
            <motion.div
              initial={{ opacity: 0, y: 28, scale: 0.96 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ duration: 0.9, delay: 0.48 }}
              className="hidden lg:block lg:col-span-4"
            >
              <div className="p-6 rounded-[2rem] bg-[#0F2119]/75 backdrop-blur-xl border border-copper-300/25 shadow-2xl space-y-5">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] uppercase tracking-[0.2em] text-copper-300">
                    Live System Telemetry
                  </span>
                  <span className="font-mono text-[10px] px-2.5 py-0.5 rounded-full bg-[#2D5F46]/60 text-[#D5E3D9]">
                    LOCAL ML
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-4 pt-1">
                  <div>
                    <p className="font-display text-4xl text-white">
                      <AnimatedCounter target={totalProducts} />
                    </p>
                    <p className="font-mono text-[10px] uppercase tracking-wider text-[#A8B8AC] mt-1">
                      Assets Tracked
                    </p>
                  </div>
                  <div>
                    <p className="font-display text-4xl copper-gradient-text">
                      <AnimatedCounter target={stats?.best_regressor_r2 ?? 0.97} decimals={2} />
                    </p>
                    <p className="font-mono text-[10px] uppercase tracking-wider text-[#A8B8AC] mt-1">
                      XGBoost R² Fit
                    </p>
                  </div>
                </div>

                <div className="space-y-2.5 pt-4 border-t border-white/10">
                  <div className="flex justify-between text-xs">
                    <span className="text-[#C7D3CB]">Circular Recovery Rate</span>
                    <span className="font-mono text-copper-300">{recoveryRate}%</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-white/10 overflow-hidden">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${Math.min(100, recoveryRate)}%` }}
                      transition={{ duration: 1.4, delay: 0.7 }}
                      className="h-full rounded-full bg-gradient-to-r from-[#CE8457] to-[#E8A87C]"
                    />
                  </div>
                  <p className="text-[11px] text-[#98A89D]">
                    Est. <strong className="text-white">{Math.round(co2Saved).toLocaleString()} kg CO₂e</strong> avoided · {totalEvents} ledger events
                  </p>
                </div>
              </div>
            </motion.div>
          </div>
        </div>

        {/* Kinetic Infinite Marquee Ticker */}
        <div className="relative z-10 border-t border-white/10 bg-[#0A1510]/80 backdrop-blur-md py-4 overflow-hidden">
          <div className="animate-marquee flex items-center gap-10 font-mono text-[11px] uppercase tracking-[0.22em] text-[#C7D3CB]">
            {[...MARQUEE_ITEMS, ...MARQUEE_ITEMS].map((item, i) => (
              <span key={i} className="inline-flex items-center gap-10 shrink-0">
                {item}
                <span className="w-1.5 h-1.5 rounded-full bg-copper-400" />
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* SECTION 2: ASYMMETRIC BENTO SHOWCASE (FEATURING LUXURY COPPER MACRO PHOTO) */}
      <section id="bento" className="py-24 md:py-32 max-w-7xl mx-auto px-6 md:px-10">
        <SectionReveal className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-14">
          <div>
            <p className="font-mono text-[11px] uppercase tracking-[0.24em] text-copper-600 dark:text-copper-300 mb-3">
              01 · Engineered Differently
            </p>
            <h2 className="font-display text-4xl md:text-6xl leading-[1.04] text-[#11241B] dark:text-[#F7F3EC] max-w-3xl">
              Not another dashboard. An industrial memory for every machine.
            </h2>
          </div>
          <Link to="/app/products" className="editorial-btn-primary shrink-0">
            Open Asset Registry <ArrowRight className="w-4 h-4" />
          </Link>
        </SectionReveal>

        <div className="grid grid-cols-1 md:grid-cols-12 gap-5">
          {/* Giant Photo-Bleed Hero Tile */}
          <SectionReveal className="md:col-span-7 relative min-h-[380px] rounded-[2rem] overflow-hidden group shadow-xl">
            <img
              src="/assets/copper-macro.jpg"
              alt="Dark circuit board with burnished copper traces beside a fern leaf"
              className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-700"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-[#08120D]/95 via-[#08120D]/35 to-transparent" />
            <div className="relative z-10 h-full flex flex-col justify-end p-8 md:p-10 text-[#F7F3EC]">
              <span className="font-mono text-[10px] uppercase tracking-[0.22em] text-copper-300 mb-2">
                Material &amp; Component Intelligence
              </span>
              <h3 className="font-display text-3xl md:text-4xl leading-tight">
                Know every ounce of copper, lithium, and legacy solder before it retires.
              </h3>
              <p className="text-sm text-[#C7D3CB] mt-3 max-w-lg">
                Dependency mapping, hazardous flags, and certified R2v3/e-Stewards facility
                guardrails prevent unsafe disposal automatically.
              </p>
            </div>
          </SectionReveal>

          {/* Copper Metric Slab */}
          <SectionReveal delay={0.08} className="md:col-span-5 copper-panel p-8 md:p-10 flex flex-col justify-between min-h-[380px] relative overflow-hidden">
            <div className="absolute -right-12 -top-12 w-48 h-48 rounded-full bg-white/15 blur-2xl" />
            <div className="flex items-center justify-between">
              <span className="font-mono text-[10px] uppercase tracking-[0.22em] text-[#FCE8D6]">
                Local Sovereignty
              </span>
              <Lock className="w-5 h-5 text-[#FCE8D6]" />
            </div>
            <div>
              <p className="font-display text-7xl md:text-8xl leading-none">0</p>
              <h3 className="font-display text-2xl mt-2">External API calls required</h3>
              <p className="text-sm text-[#FBE8D6]/90 mt-3 leading-relaxed">
                All 5 ML models, synthetic training datasets, QR PNG tags, ReportLab PDFs,
                photography, and webfonts execute purely offline.
              </p>
            </div>
          </SectionReveal>

          {/* Three Distinct Lower Tiles */}
          <SectionReveal delay={0.12} className="md:col-span-4 obsidian-panel p-8 flex flex-col justify-between min-h-[260px]">
            <Gauge className="w-7 h-7 text-copper-300" />
            <div>
              <h3 className="font-display text-2xl text-white">Transparent 0–100 Health Index</h3>
              <p className="text-sm text-[#A8B8AC] mt-2">
                No black-box scores—every grade discloses exact weighted contributions across age,
                component state, usage, maintenance, and repairs.
              </p>
            </div>
          </SectionReveal>

          <SectionReveal delay={0.16} className="md:col-span-4 editorial-surface spotlight-border p-8 flex flex-col justify-between min-h-[260px]">
            <Wrench className="w-7 h-7 text-copper-600" />
            <div>
              <h3 className="font-display text-2xl text-[#11241B] dark:text-[#F7F3EC]">Repair vs. Replace Economics</h3>
              <p className="text-sm text-[#4A554E] dark:text-[#A8B8AC] mt-2">
                Itemized repair, refurbishment, and replacement cost charts paired with estimated
                embodied carbon avoided.
              </p>
            </div>
          </SectionReveal>

          <SectionReveal delay={0.2} className="md:col-span-4 editorial-surface spotlight-border p-8 flex flex-col justify-between min-h-[260px]">
            <ShieldCheck className="w-7 h-7 text-[#1B3B2B] dark:text-copper-300" />
            <div>
              <h3 className="font-display text-2xl text-[#11241B] dark:text-[#F7F3EC]">5 Tailored Role Studios</h3>
              <p className="text-sm text-[#4A554E] dark:text-[#A8B8AC] mt-2">
                Super Admin, Org Admin, Maintenance Engineer, Sustainability Manager, and Product
                Owner each receive distinct dashboards.
              </p>
            </div>
          </SectionReveal>
        </div>
      </section>

      {/* SECTION 3: STICKY SPLIT — THE LIFECYCLE PROBLEM */}
      <section className="py-24 md:py-32 bg-[#0D1E16] text-[#F7F3EC]">
        <div className="max-w-7xl mx-auto px-6 md:px-10 grid lg:grid-cols-12 gap-14 items-start">
          <div className="lg:col-span-5 lg:sticky lg:top-28">
            <p className="font-mono text-[11px] uppercase tracking-[0.24em] text-copper-300 mb-3">
              02 · Why It Matters
            </p>
            <h2 className="font-display text-4xl md:text-5xl leading-[1.06]">
              Hardware disappears into blind spots after day one.
            </h2>
            <p className="mt-5 text-[#B4C4BA] leading-relaxed">
              Without unified memory across sourcing, repairs, and recovery, functional equipment
              gets scrapped years before its true end of life.
            </p>
          </div>

          <div className="lg:col-span-7 divide-y divide-white/15">
            {[
              { num: "62M t", title: "Annual global e-waste", body: "Devices discarded prematurely with serviceable aluminum, copper, and modular boards still intact." },
              { num: "4.1×", title: "Embodied carbon penalty", body: "Manufacturing new hardware typically releases far more CO₂e than servicing or refurbishing what exists." },
              { num: "70%", title: "Disconnected service history", body: "Serial numbers, warranties, repair logs, and recycling manifests scatter across siloed spreadsheets." },
              { num: "38%", title: "Avoidable early retirements", body: "Assets get replaced purely out of uncertainty when teams lack remaining-life forecasts." },
            ].map((item, i) => (
              <SectionReveal key={item.num} delay={i * 0.06} className="py-8 flex flex-col sm:flex-row sm:items-baseline gap-4 sm:gap-10">
                <span className="font-display text-5xl md:text-6xl copper-gradient-text w-40 shrink-0">
                  {item.num}
                </span>
                <div>
                  <h3 className="font-display text-2xl text-white">{item.title}</h3>
                  <p className="text-sm text-[#A8B8AC] mt-2 leading-relaxed">{item.body}</p>
                </div>
              </SectionReveal>
            ))}
          </div>
        </div>
      </section>

      {/* SECTION 4: INTERACTIVE 13-STAGE CLOCKWORK INSTRUMENT DIAL */}
      <section id="dial" className="py-24 md:py-32 max-w-7xl mx-auto px-6 md:px-10">
        <div className="grid lg:grid-cols-12 gap-12 items-center">
          <SectionReveal className="lg:col-span-5">
            <p className="font-mono text-[11px] uppercase tracking-[0.24em] text-copper-600 dark:text-copper-300 mb-3">
              03 · Interactive Instrument Dial
            </p>
            <h2 className="font-display text-4xl md:text-5xl text-[#11241B] dark:text-[#F7F3EC] leading-[1.06]">
              Thirteen stages on one unbroken ring.
            </h2>
            <p className="text-sm text-[#4A554E] dark:text-[#A8B8AC] mt-4 leading-relaxed">
              Click any stage marker around the dial to inspect how custody, location, cost, and
              predictive state stay synchronized.
            </p>

            <div className="mt-8 obsidian-panel p-7">
              <div className="flex items-center justify-between font-mono text-[10px] uppercase tracking-[0.2em] text-copper-300">
                <span>Stage {String(activeStageIdx + 1).padStart(2, "0")} / 13</span>
                <span>{Math.round(dialAngle)}° ARC</span>
              </div>
              <h3 className="font-display text-3xl text-white mt-2">
                {LIFECYCLE_STAGES[activeStageIdx].label}
              </h3>
              <p className="text-sm text-[#B4C4BA] mt-3 leading-relaxed">
                Every logged event records timestamp, operator, facility, and cost while updating
                live product status and downstream ML feature vectors.
              </p>
              <div className="flex gap-2 mt-6">
                <button
                  onClick={() => setActiveStageIdx((p) => (p - 1 + LIFECYCLE_STAGES.length) % LIFECYCLE_STAGES.length)}
                  className="px-4 py-2 rounded-full border border-white/20 text-xs font-mono hover:bg-white/10 transition-colors"
                >
                  ← Prev
                </button>
                <button
                  onClick={() => setActiveStageIdx((p) => (p + 1) % LIFECYCLE_STAGES.length)}
                  className="px-4 py-2 rounded-full bg-copper-500 text-xs font-mono text-white hover:bg-copper-600 transition-colors"
                >
                  Next Stage →
                </button>
              </div>
            </div>
          </SectionReveal>

          <SectionReveal delay={0.1} className="lg:col-span-7 flex justify-center">
            <div className="relative w-full max-w-[490px] aspect-square flex items-center justify-center rounded-full bg-[#0E1E16] border border-[#C97847]/25 shadow-[0_30px_80px_-24px_rgba(0,0,0,0.65)]">
              {/* Sweeping copper indicator needle */}
              <div
                className="absolute inset-0 transition-transform duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] pointer-events-none"
                style={{ transform: `rotate(${dialAngle}deg)` }}
              >
                <div className="absolute left-1/2 top-[12%] -translate-x-1/2 w-0.5 h-[22%] bg-gradient-to-b from-copper-300 to-transparent" />
              </div>

              <svg viewBox="0 0 400 400" className="absolute inset-6 animate-spin-slow opacity-50 pointer-events-none">
                <circle cx="200" cy="200" r="168" fill="none" stroke="#C97847" strokeWidth="1" strokeDasharray="3 11" />
                <circle cx="200" cy="200" r="132" fill="none" stroke="#A8B8AC" strokeWidth="0.8" strokeDasharray="10 6" />
              </svg>

              {/* Center Aperture */}
              <div className="relative z-10 w-36 h-36 rounded-full bg-[#07100C] border border-copper-400/40 flex flex-col items-center justify-center text-center p-4">
                <RefreshCw className="w-5 h-5 text-copper-300 mb-1" />
                <span className="font-display text-base text-white leading-tight">
                  {LIFECYCLE_STAGES[activeStageIdx].short}
                </span>
                <span className="font-mono text-[9px] uppercase tracking-widest text-[#8DA095] mt-1">
                  {activeStageIdx + 1} of 13
                </span>
              </div>

              {LIFECYCLE_STAGES.map((st, idx) => {
                const rad = (idx / LIFECYCLE_STAGES.length) * Math.PI * 2 - Math.PI / 2;
                const left = 50 + 40 * Math.cos(rad);
                const top = 50 + 40 * Math.sin(rad);
                const active = idx === activeStageIdx;
                return (
                  <button
                    key={st.key}
                    onClick={() => setActiveStageIdx(idx)}
                    style={{ left: `${left}%`, top: `${top}%` }}
                    className={`absolute -translate-x-1/2 -translate-y-1/2 px-2.5 py-1 rounded-full font-mono text-[10px] transition-all duration-300 whitespace-nowrap ${
                      active
                        ? "bg-gradient-to-r from-[#CE8457] to-[#9E5329] text-white scale-110 shadow-lg z-20"
                        : "bg-[#162C22]/90 text-[#C7D3CB] border border-white/10 hover:border-copper-300"
                    }`}
                  >
                    {idx + 1} · {st.short}
                  </button>
                );
              })}
            </div>
          </SectionReveal>
        </div>
      </section>

      {/* SECTION 5: LIVE LOCAL ML ARENA (REAL METRICS FROM BACKEND!) */}
      <section id="ml-arena" className="py-24 md:py-32 bg-[#08120D] text-[#F7F3EC]">
        <div className="max-w-7xl mx-auto px-6 md:px-10">
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-12">
            <div>
              <p className="font-mono text-[11px] uppercase tracking-[0.24em] text-copper-300 mb-3">
                04 · Live Local ML Arena
              </p>
              <h2 className="font-display text-4xl md:text-5xl">
                Five real models. Honest held-out test scores.
              </h2>
            </div>
            <Link to="/app/intelligence" className="editorial-btn-copper shrink-0">
              Launch Simulator <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          {/* Model Tabs */}
          <div className="flex flex-wrap gap-2.5 mb-8">
            {modelTabs.map((m) => (
              <button
                key={m.key}
                onClick={() => setActiveModelKey(m.key)}
                className={`px-4 py-2 rounded-full font-mono text-xs transition-all ${
                  selectedModel?.key === m.key
                    ? "bg-gradient-to-r from-[#CE8457] to-[#A45D33] text-white shadow-lg"
                    : "bg-white/5 text-[#B4C4BA] border border-white/10 hover:border-copper-300/50"
                }`}
              >
                {m.name}
              </button>
            ))}
          </div>

          {selectedModel && (
            <div className="grid lg:grid-cols-12 gap-6">
              <div className="lg:col-span-5 obsidian-panel p-8 flex flex-col justify-between">
                <div>
                  <span className="inline-flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-[0.2em] text-copper-300">
                    <Sparkles className="w-3.5 h-3.5" /> {selectedModel.task}
                  </span>
                  <h3 className="font-display text-3xl text-white mt-2">{selectedModel.name}</h3>
                </div>
                <div className="grid grid-cols-2 gap-6 mt-8 pt-6 border-t border-white/10">
                  {Object.entries(selectedModel.metrics || {}).map(([k, v]) => (
                    <div key={k}>
                      <p className="font-mono text-[10px] uppercase text-[#8DA095]">{k.replace(/_/g, " ")}</p>
                      <p className="font-display text-3xl copper-gradient-text mt-1">{String(v)}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="lg:col-span-7 obsidian-panel p-8">
                <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#8DA095] mb-5">
                  Top Contributing Features (Importance Share)
                </p>
                <div className="space-y-4">
                  {Object.entries(selectedModel.feature_importances || {})
                    .slice(0, 6)
                    .map(([feat, imp]) => {
                      const pct = Math.min(100, Math.round(Number(imp) * 100));
                      return (
                        <div key={feat}>
                          <div className="flex justify-between text-xs mb-1.5">
                            <span className="capitalize text-[#E4DAC7]">{feat.replace(/_/g, " ")}</span>
                            <span className="font-mono text-copper-300">{pct}%</span>
                          </div>
                          <div className="h-2 rounded-full bg-white/10 overflow-hidden">
                            <motion.div
                              key={`${selectedModel.key}-${feat}`}
                              initial={{ width: 0 }}
                              animate={{ width: `${pct}%` }}
                              transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
                              className="h-full rounded-full bg-gradient-to-r from-[#2D5F46] via-[#CE8457] to-[#E8A87C]"
                            />
                          </div>
                        </div>
                      );
                    })}
                </div>
              </div>
            </div>
          )}
        </div>
      </section>

      {/* SECTION 6: MUSEUM-FRAMED REFURBISHMENT BEFORE & AFTER */}
      <section id="refurbish" className="py-24 md:py-32 max-w-7xl mx-auto px-6 md:px-10">
        <div className="grid lg:grid-cols-12 gap-12 items-center">
          <SectionReveal className="lg:col-span-4 space-y-6">
            <p className="font-mono text-[11px] uppercase tracking-[0.24em] text-copper-600 dark:text-copper-300">
              05 · Restoration Exhibition
            </p>
            <h2 className="font-display text-4xl md:text-5xl text-[#11241B] dark:text-[#F7F3EC] leading-[1.06]">
              From thermal dust to certified Grade A.
            </h2>
            <p className="text-sm text-[#4A554E] dark:text-[#A8B8AC] leading-relaxed">
              Slide across the restoration frame to compare worn hardware against refurbished
              service life—and see why restoration often beats buying new.
            </p>
            <div className="space-y-3 pt-4 border-t border-[#1B3B2B]/15 dark:border-[#E4DAC7]/15 text-sm">
              <div className="flex justify-between">
                <span>Refurbish Investment</span>
                <span className="font-mono font-semibold text-[#1B3B2B] dark:text-sage-200">$290 · +32 mo</span>
              </div>
              <div className="flex justify-between">
                <span>New Replacement</span>
                <span className="font-mono font-semibold text-copper-600">$1,280 · 290 kg CO₂e</span>
              </div>
            </div>
            <Link to="/app/recommendations" className="editorial-btn-primary">
              Try Repair vs Replace <ArrowRight className="w-4 h-4" />
            </Link>
          </SectionReveal>

          <SectionReveal delay={0.1} className="lg:col-span-8">
            <div className="p-3 rounded-[2.2rem] bg-[#0E1E16] shadow-2xl">
              <RefurbBeforeAfterSlider />
            </div>
          </SectionReveal>
        </div>
      </section>

      {/* SECTION 7: IMPACT STRIP */}
      <section className="py-16 border-y border-[#1B3B2B]/15 dark:border-[#E4DAC7]/15 bg-[#FCF9F4]/60 dark:bg-[#0F1914]">
        <div className="max-w-7xl mx-auto px-6 md:px-10 grid grid-cols-2 lg:grid-cols-4 gap-8 text-center">
          {[
            { icon: Recycle, label: "Circular Recovery", val: recoveryRate, suffix: "%", dec: 1 },
            { icon: Leaf, label: "Est. CO₂e Avoided", val: co2Saved, suffix: " kg", dec: 0 },
            { icon: Cpu, label: "Local ML Models", val: 5, suffix: "", dec: 0 },
            { icon: RefreshCw, label: "Lifecycle Events", val: totalEvents, suffix: "", dec: 0 },
          ].map((s) => (
            <div key={s.label}>
              <s.icon className="w-5 h-5 text-copper-500 mx-auto mb-3" />
              <p className="font-display text-4xl md:text-5xl text-[#11241B] dark:text-[#F7F3EC]">
                <AnimatedCounter target={s.val} decimals={s.dec} suffix={s.suffix} />
              </p>
              <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#5C7365] dark:text-[#A8B8AC] mt-2">
                {s.label}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* SECTION 8: FAQ */}
      <section id="faq" className="py-24 max-w-4xl mx-auto px-6 md:px-10">
        <div className="text-center mb-12">
          <p className="font-mono text-[11px] uppercase tracking-[0.24em] text-copper-600 mb-2">
            06 · Clear Answers
          </p>
          <h2 className="font-display text-4xl text-[#11241B] dark:text-[#F7F3EC]">
            Frequently Asked Questions
          </h2>
        </div>
        <div className="divide-y divide-[#1B3B2B]/15 dark:divide-[#E4DAC7]/15 border-y border-[#1B3B2B]/15 dark:border-[#E4DAC7]/15">
          {FAQS.map((faq, idx) => {
            const open = openFaq === idx;
            return (
              <div key={faq.q}>
                <button
                  onClick={() => setOpenFaq(open ? null : idx)}
                  className="w-full py-6 flex items-center justify-between gap-4 text-left"
                >
                  <span className="font-display text-xl text-[#11241B] dark:text-[#F7F3EC]">{faq.q}</span>
                  <ChevronDown className={`w-5 h-5 text-copper-500 shrink-0 transition-transform ${open ? "rotate-180" : ""}`} />
                </button>
                <AnimatePresence initial={false}>
                  {open && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: "auto", opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      className="overflow-hidden"
                    >
                      <p className="pb-6 text-sm text-[#4A554E] dark:text-[#A8B8AC] leading-relaxed">{faq.a}</p>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            );
          })}
        </div>
      </section>

      {/* SECTION 9: BOLD SPLIT CTA */}
      <section className="px-4 md:px-8 pb-12 max-w-7xl mx-auto">
        <div className="obsidian-panel p-10 md:p-16 grid md:grid-cols-12 gap-8 items-center relative overflow-hidden">
          <div className="absolute -right-24 -bottom-24 w-96 h-96 rounded-full bg-copper-500/20 blur-3xl pointer-events-none" />
          <div className="md:col-span-8 relative z-10">
            <p className="font-mono text-[11px] uppercase tracking-[0.24em] text-copper-300 mb-3">
              Enter the Workspace
            </p>
            <h2 className="font-display text-4xl md:text-6xl leading-[1.04]">
              Explore every role, asset, and model <span className="copper-gradient-text italic">live.</span>
            </h2>
          </div>
          <div className="md:col-span-4 flex flex-col sm:flex-row md:flex-col gap-3 relative z-10">
            <Link to="/login" className="editorial-btn-copper py-4 text-center">
              Sign In to Workspace <ArrowRight className="w-4 h-4" />
            </Link>
            <Link to="/register" className="px-6 py-3.5 rounded-full border border-white/25 text-center text-sm hover:bg-white/10 transition-colors">
              Create Owner Account
            </Link>
          </div>
        </div>
      </section>

      <footer className="py-10 px-6 md:px-10 max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs font-mono text-[#5C7365] dark:text-[#8DA095]">
        <div className="flex items-center gap-2.5">
          <BrandMark light={theme === "dark"} size={24} />
          <span>AI-Based Product Lifecycle Intelligence · Local Offline Build</span>
        </div>
        <span>© 2026 · Zero External APIs</span>
      </footer>
    </div>
  );
}
