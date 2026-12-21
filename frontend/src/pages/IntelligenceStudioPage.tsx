import React, { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Cpu, Play, RefreshCw, Sliders } from "lucide-react";
import { api, extractErrorMessage } from "../services/api";
import { useAuth } from "../app/AuthContext";
import { useToast } from "../app/ToastContext";
import { LoadingSkeleton, PageHeader, RiskBadge, StatMetric } from "../components/ui";

const CATEGORIES = [
  "Laptops",
  "Smartphones",
  "Batteries",
  "Computer components",
  "Household appliances",
  "Industrial equipment",
  "Electronic accessories",
  "Office equipment",
];

export default function IntelligenceStudioPage() {
  const { user } = useAuth();
  const { notify } = useToast();
  const [summary, setSummary] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);

  const [sim, setSim] = useState({
    category: "Laptops",
    age_months: 30,
    daily_usage_hours: 8.0,
    usage_intensity_score: 2,
    operating_cycles: 920,
    repair_count: 1,
    maintenance_frequency_per_year: 1.5,
    component_condition_avg: 74,
    failure_history_count: 0,
    avg_temperature_c: 49,
    battery_health_pct: 79,
    physical_condition_score: 78,
  });
  const [simResult, setSimResult] = useState<any>(null);
  const [simulating, setSimulating] = useState(false);

  const loadSummary = async () => {
    setLoading(true);
    try {
      const res = await api.get("/intelligence/models/summary/");
      setSummary(res.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSummary();
  }, []);

  const handleTrain = async () => {
    setTraining(true);
    try {
      const res = await api.post("/intelligence/models/train/", { regenerate_dataset: false });
      setSummary({ trained: true, ...res.data });
      notify("All 5 local ML models retrained and evaluated.", "success");
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setTraining(false);
    }
  };

  const handleSimulate = async (e: React.FormEvent) => {
    e.preventDefault();
    setSimulating(true);
    try {
      const res = await api.post("/intelligence/simulate/", sim);
      setSimResult(res.data);
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setSimulating(false);
    }
  };

  if (loading) return <LoadingSkeleton rows={6} />;

  const regList = summary?.regressors ? Object.values(summary.regressors) as any[] : [];
  const clfList = summary?.classifiers ? Object.values(summary.classifiers) as any[] : [];
  const bestRegKey = summary?.best_regressor;
  const bestClfKey = summary?.best_classifier;
  const featChart = bestRegKey && summary.regressors[bestRegKey]?.feature_importances
    ? Object.entries(summary.regressors[bestRegKey].feature_importances)
        .slice(0, 8)
        .map(([feature, weight]) => ({ feature: feature.replace(/_/g, " "), weight: Number((Number(weight) * 100).toFixed(1)) }))
    : [];

  return (
    <div className="space-y-8">
      <PageHeader
        eyebrow="Modules 07 & 08 · Local Machine Learning"
        title="ML Studio & Failure Risk Simulator"
        description="Real locally trained scikit-learn and XGBoost models evaluated on a held-out test split with zero external APIs. Training data source is explicitly synthetic."
        actions={
          (user?.role === "SUPER_ADMIN" || user?.role === "ORG_ADMIN") && (
            <button onClick={handleTrain} disabled={training} className="editorial-btn-copper">
              <RefreshCw className={`w-4 h-4 ${training ? "animate-spin" : ""}`} />
              {training ? "Training 5 Models..." : "Retrain All Models"}
            </button>
          )
        }
      />

      {summary?.trained && (
        <>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <StatMetric label="Active Version" value={summary.version} sublabel="Saved as local .joblib" />
            <StatMetric label="Best Regressor R²" value={summary.regressors[bestRegKey]?.metrics?.r2 ?? "—"} accent="sage" sublabel={summary.regressors[bestRegKey]?.name} />
            <StatMetric label="Best Classifier F1" value={summary.classifiers[bestClfKey]?.metrics?.f1_score ?? "—"} accent="copper" sublabel={summary.classifiers[bestClfKey]?.name} />
            <StatMetric label="Dataset Source" value="Synthetic" accent="charcoal" sublabel={`${summary.regressors[bestRegKey]?.training_rows} train / ${summary.regressors[bestRegKey]?.test_rows} test`} />
          </div>

          <div className="grid lg:grid-cols-12 gap-6">
            {/* Model Comparison Tables */}
            <div className="lg:col-span-7 space-y-6">
              <div className="editorial-surface p-6">
                <h2 className="font-display text-xl mb-4 flex items-center gap-2">
                  <Cpu className="w-5 h-5 text-forest-700" /> Lifespan / RUL Regressors (Test Metrics)
                </h2>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead className="text-[11px] font-mono uppercase text-sage-500 border-b border-beige-200 dark:border-charcoal-700">
                      <tr>
                        <th className="text-left py-2">Model</th>
                        <th className="text-right py-2">MAE (mo)</th>
                        <th className="text-right py-2">RMSE (mo)</th>
                        <th className="text-right py-2">R²</th>
                        <th className="text-right py-2">CV R²</th>
                        <th className="text-right py-2">Time</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                      {regList.map((m) => {
                        const isBest = m.name === summary.regressors[bestRegKey]?.name;
                        return (
                          <tr key={m.name}>
                            <td className="py-3 font-medium">
                              {m.name} {isBest && <span className="ml-1.5 editorial-badge bg-forest-100 text-forest-800 text-[10px]">Active Best</span>}
                            </td>
                            <td className="py-3 text-right font-mono text-xs">{m.metrics.mae}</td>
                            <td className="py-3 text-right font-mono text-xs">{m.metrics.rmse}</td>
                            <td className="py-3 text-right font-mono text-xs font-semibold text-forest-700 dark:text-sage-200">{m.metrics.r2}</td>
                            <td className="py-3 text-right font-mono text-xs">{m.metrics.cv_r2_mean}</td>
                            <td className="py-3 text-right font-mono text-xs text-sage-500">{m.training_seconds}s</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="editorial-surface p-6">
                <h2 className="font-display text-xl mb-4">Failure Risk Classifiers (Test Metrics)</h2>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead className="text-[11px] font-mono uppercase text-sage-500 border-b border-beige-200 dark:border-charcoal-700">
                      <tr>
                        <th className="text-left py-2">Model</th>
                        <th className="text-right py-2">Accuracy</th>
                        <th className="text-right py-2">Precision</th>
                        <th className="text-right py-2">Recall</th>
                        <th className="text-right py-2">F1</th>
                        <th className="text-right py-2">ROC-AUC</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                      {clfList.map((m) => {
                        const isBest = m.name === summary.classifiers[bestClfKey]?.name;
                        return (
                          <tr key={m.name}>
                            <td className="py-3 font-medium">
                              {m.name} {isBest && <span className="ml-1.5 editorial-badge bg-copper-100 text-copper-700 text-[10px]">Active Best</span>}
                            </td>
                            <td className="py-3 text-right font-mono text-xs">{m.metrics.accuracy}</td>
                            <td className="py-3 text-right font-mono text-xs">{m.metrics.precision}</td>
                            <td className="py-3 text-right font-mono text-xs">{m.metrics.recall}</td>
                            <td className="py-3 text-right font-mono text-xs font-semibold text-copper-600">{m.metrics.f1_score}</td>
                            <td className="py-3 text-right font-mono text-xs">{m.metrics.roc_auc}</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>

            {/* Feature Importance */}
            <div className="lg:col-span-5 editorial-surface p-6">
              <h2 className="font-display text-xl mb-1">Global Feature Importance (%)</h2>
              <p className="text-xs text-sage-500 mb-4">Model: {summary.regressors[bestRegKey]?.name}</p>
              <div className="h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={featChart} layout="vertical" margin={{ left: 24 }}>
                    <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.3} />
                    <XAxis type="number" tick={{ fontSize: 11 }} />
                    <YAxis dataKey="feature" type="category" width={140} tick={{ fontSize: 10 }} />
                    <Tooltip />
                    <Bar dataKey="weight" radius={[0, 6, 6, 0]} name="Importance (%)">
                      {featChart.map((_, i) => (
                        <Cell key={i} fill={i < 2 ? "#B86F43" : "#1B3B2B"} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </>
      )}

      {/* Interactive What-If Simulator */}
      <div className="editorial-surface p-6 md:p-8 border-t-4 border-t-forest-700">
        <div className="flex items-center gap-2 mb-1">
          <Sliders className="w-5 h-5 text-copper-500" />
          <h2 className="font-display text-2xl">Interactive Lifespan & Failure Risk Simulator</h2>
        </div>
        <p className="text-xs text-sage-500 mb-6">Adjust operating parameters to run live local inference across all trained regressors and classifiers.</p>

        <div className="grid lg:grid-cols-12 gap-8">
          <form onSubmit={handleSimulate} className="lg:col-span-7 grid sm:grid-cols-2 md:grid-cols-3 gap-4">
            <div>
              <label className="editorial-label">Category</label>
              <select className="editorial-input" value={sim.category} onChange={(e) => setSim({ ...sim, category: e.target.value })}>
                {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="editorial-label">Age (Months)</label>
              <input type="number" className="editorial-input" value={sim.age_months} onChange={(e) => setSim({ ...sim, age_months: Number(e.target.value) })} />
            </div>
            <div>
              <label className="editorial-label">Daily Usage (hrs)</label>
              <input type="number" step="0.5" className="editorial-input" value={sim.daily_usage_hours} onChange={(e) => setSim({ ...sim, daily_usage_hours: Number(e.target.value) })} />
            </div>
            <div>
              <label className="editorial-label">Intensity (1–4)</label>
              <select className="editorial-input" value={sim.usage_intensity_score} onChange={(e) => setSim({ ...sim, usage_intensity_score: Number(e.target.value) })}>
                <option value={1}>1 — Light</option>
                <option value={2}>2 — Moderate</option>
                <option value={3}>3 — Heavy</option>
                <option value={4}>4 — Continuous</option>
              </select>
            </div>
            <div>
              <label className="editorial-label">Repair Count</label>
              <input type="number" min="0" className="editorial-input" value={sim.repair_count} onChange={(e) => setSim({ ...sim, repair_count: Number(e.target.value) })} />
            </div>
            <div>
              <label className="editorial-label">Maint. / Year</label>
              <input type="number" step="0.5" min="0" className="editorial-input" value={sim.maintenance_frequency_per_year} onChange={(e) => setSim({ ...sim, maintenance_frequency_per_year: Number(e.target.value) })} />
            </div>
            <div>
              <label className="editorial-label">Component Avg (0–100)</label>
              <input type="number" min="0" max="100" className="editorial-input" value={sim.component_condition_avg} onChange={(e) => setSim({ ...sim, component_condition_avg: Number(e.target.value) })} />
            </div>
            <div>
              <label className="editorial-label">Avg Temp (°C)</label>
              <input type="number" className="editorial-input" value={sim.avg_temperature_c} onChange={(e) => setSim({ ...sim, avg_temperature_c: Number(e.target.value) })} />
            </div>
            <div>
              <label className="editorial-label">Battery Health (%)</label>
              <input type="number" min="0" max="100" className="editorial-input" value={sim.battery_health_pct} onChange={(e) => setSim({ ...sim, battery_health_pct: Number(e.target.value) })} />
            </div>
            <div className="sm:col-span-2 md:col-span-3 pt-2">
              <button type="submit" disabled={simulating} className="editorial-btn-primary">
                <Play className="w-4 h-4" />
                {simulating ? "Running Local Inference..." : "Run Prediction Simulation"}
              </button>
            </div>
          </form>

          <div className="lg:col-span-5 p-6 rounded-2xl bg-ivory-200/60 dark:bg-charcoal-800/80 border border-beige-300/70 dark:border-charcoal-700">
            {simResult ? (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] uppercase tracking-widest text-sage-500">Live Simulation Output</span>
                  <RiskBadge risk={simResult.failure_risk_level} />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-xs text-sage-500">Remaining Useful Life</p>
                    <p className="font-display text-3xl text-forest-900 dark:text-ivory-50">{simResult.predicted_remaining_useful_life_months} mo</p>
                  </div>
                  <div>
                    <p className="text-xs text-sage-500">Failure Probability</p>
                    <p className="font-display text-3xl text-copper-600">{(simResult.failure_probability * 100).toFixed(0)}%</p>
                  </div>
                </div>
                <div className="pt-3 border-t border-beige-300 dark:border-charcoal-700">
                  <p className="text-[11px] font-mono uppercase text-sage-500 mb-2">All Regressor Estimates</p>
                  {Object.entries(simResult.all_regressor_estimates || {}).map(([name, val]) => (
                    <div key={name} className="flex justify-between text-xs py-1">
                      <span>{name}</span>
                      <span className="font-mono font-semibold">{String(val)} mo</span>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="h-full flex flex-col items-center justify-center text-center text-sm text-sage-500 py-8">
                <Cpu className="w-8 h-8 mb-2 opacity-50" />
                Click <strong>Run Prediction Simulation</strong> to test any asset configuration locally.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
