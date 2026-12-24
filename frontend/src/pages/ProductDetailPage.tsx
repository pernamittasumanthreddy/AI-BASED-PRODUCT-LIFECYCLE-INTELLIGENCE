import React, { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  ArrowLeft,
  Cpu,
  GitBranch,
  Layers,
  Plus,
  QrCode,
  RefreshCw,
  Scale,
  Wrench,
} from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, extractErrorMessage, formatCurrency } from "../services/api";
import { useToast } from "../app/ToastContext";
import { LIFECYCLE_STAGES, type Material, type PaginatedResponse, type Product } from "../types";
import { WarrantyBadge } from "../components/WarrantyBadge";
import {
  ConditionBadge,
  HealthRing,
  LoadingSkeleton,
  Modal,
  RiskBadge,
} from "../components/ui";

export default function ProductDetailPage() {
  const { id } = useParams();
  const { notify } = useToast();
  const [product, setProduct] = useState<Product | null>(null);
  const [intel, setIntel] = useState<any>(null);
  const [materials, setMaterials] = useState<Material[]>([]);
  const [tab, setTab] = useState<"overview" | "lifecycle" | "components" | "usage" | "maintenance">("overview");
  const [loading, setLoading] = useState(true);
  const [evaluating, setEvaluating] = useState(false);

  const [eventModal, setEventModal] = useState(false);
  const [compModal, setCompModal] = useState(false);
  const [usageModal, setUsageModal] = useState(false);
  const [repairModal, setRepairModal] = useState(false);

  const [eventForm, setEventForm] = useState({ stage: "MAINTENANCE", title: "", description: "", location: "", cost_usd: "0" });
  const [compForm, setCompForm] = useState({ name: "", component_type: "PCB", part_number: "", material: "", health_score: "90", replacement_cost_usd: "120", is_hazardous: false });
  const [usageForm, setUsageForm] = useState({ daily_usage_hours: "6.5", operating_cycles: "450", usage_intensity: "MODERATE", avg_temperature_c: "40", battery_health_pct: "84", physical_condition: "GOOD", reported_issues: "" });
  const [repairForm, setRepairForm] = useState({ fault_summary: "", root_cause: "", action_taken: "", severity: "MODERATE", repair_cost_usd: "145", downtime_hours: "6" });

  const loadData = useCallback(async () => {
    if (!id) return;
    setLoading(true);
    try {
      const [pRes, iRes, mRes] = await Promise.all([
        api.get<Product>(`/products/items/${id}/`),
        api.get(`/intelligence/product/${id}/`),
        api.get<PaginatedResponse<Material>>("/catalog/materials/?page_size=50"),
      ]);
      setProduct(pRes.data);
      setIntel(iRes.data);
      setMaterials(mRes.data.results);
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setLoading(false);
    }
  }, [id, notify]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleRunIntelligence = async () => {
    if (!id) return;
    setEvaluating(true);
    try {
      await api.post(`/intelligence/product/${id}/`);
      notify("Health score, ML lifespan forecast, failure risk, and recommendation refreshed.", "success");
      loadData();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setEvaluating(false);
    }
  };

  const handleAddEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/products/lifecycle-events/", { product: id, ...eventForm });
      notify("Lifecycle event appended to product timeline.", "success");
      setEventModal(false);
      loadData();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  const handleAddComponent = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/products/components/", {
        product: id,
        ...compForm,
        material: compForm.material || null,
      });
      notify("Component registered.", "success");
      setCompModal(false);
      loadData();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  const handleAddUsage = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/operations/usage/", { product: id, ...usageForm });
      notify("Usage log recorded and ML intelligence recalculated.", "success");
      setUsageModal(false);
      loadData();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  const handleAddRepair = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/operations/repairs/", { product: id, ...repairForm });
      notify("Repair logged and lifecycle timeline updated.", "success");
      setRepairModal(false);
      loadData();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  if (loading || !product) return <LoadingSkeleton rows={8} />;

  const breakdownEntries = intel?.health?.factor_breakdown
    ? Object.entries(intel.health.factor_breakdown) as Array<[string, any]>
    : [];
  const rec = intel?.recommendation;
  const costChart = rec
    ? [
        { option: "Repair", cost: Number(rec.repair_cost_usd) },
        { option: "Refurbish", cost: Number(rec.refurbish_cost_usd) },
        { option: "Replace", cost: Number(rec.replacement_cost_usd) },
      ]
    : [];

  return (
    <div className="space-y-6">
      <Link to="/app/products" className="inline-flex items-center gap-1.5 text-xs font-mono text-sage-500 hover:text-copper-600">
        <ArrowLeft className="w-3.5 h-3.5" /> Back to Product Registry
      </Link>

      {/* Product Passport Header */}
      <div className="editorial-surface p-6 md:p-8 grid lg:grid-cols-12 gap-6 items-center">
        <div className="lg:col-span-7 flex flex-col sm:flex-row sm:items-center gap-6">
          <HealthRing score={Number(product.current_health_score)} size={96} />
          <div>
            <div className="flex flex-wrap items-center gap-2 mb-1.5">
              <span className="font-mono text-xs text-copper-600">{product.product_code}</span>
              <ConditionBadge condition={product.current_condition} />
              <RiskBadge risk={product.failure_risk_level} />
            </div>
            <h1 className="font-display text-3xl md:text-4xl text-forest-900 dark:text-ivory-50">{product.name}</h1>
            <p className="text-sm text-charcoal-600 dark:text-sage-300 mt-1">
              {product.category_name} · Built by <strong>{product.manufacturer_name}</strong> ({product.manufacturing_location || "Global"}) · SN: <code className="font-mono">{product.serial_number}</code>
            </p>
            <div className="flex flex-wrap gap-x-5 gap-y-1 text-xs font-mono text-sage-500 mt-3">
              <span>Age: {product.age_months} mo</span>
              <span>RUL Forecast: <strong className="text-forest-700 dark:text-ivory-100">{product.remaining_useful_life_months} mo</strong></span>
              <span>Stage: {product.lifecycle_status_display}</span>
              <WarrantyBadge expiryDate={product.warranty_expiry} />
            </div>
          </div>
        </div>

        <div className="lg:col-span-5 flex flex-wrap sm:flex-nowrap items-center justify-end gap-4">
          <div className="text-center">
            <img
              src={`/api/products/items/${product.id}/qrcode/`}
              alt={`QR Code for ${product.product_code}`}
              className="w-24 h-24 rounded-xl border border-beige-300 dark:border-charcoal-700 bg-ivory-100 p-1"
            />
            <span className="inline-flex items-center gap-1 font-mono text-[9px] uppercase text-sage-500 mt-1">
              <QrCode className="w-3 h-3" /> Local QR Tag
            </span>
          </div>
          <div className="flex flex-col gap-2">
            <button onClick={handleRunIntelligence} disabled={evaluating} className="editorial-btn-copper text-xs">
              <RefreshCw className={`w-3.5 h-3.5 ${evaluating ? "animate-spin" : ""}`} />
              {evaluating ? "Evaluating..." : "Run Local ML"}
            </button>
            <button onClick={() => setEventModal(true)} className="editorial-btn-outline text-xs">
              <Plus className="w-3.5 h-3.5" /> Add Lifecycle Event
            </button>
            <a href={`/api/products/items/${product.id}/export_lifecycle_csv/`} className="editorial-btn-outline text-xs text-center">
              Export Lifecycle CSV
            </a>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-beige-300/70 dark:border-charcoal-800 pb-3">
        {[
          { key: "overview", label: "Intelligence & Health", icon: Cpu },
          { key: "lifecycle", label: `Lifecycle Timeline (${product.lifecycle_events?.length || 0})`, icon: GitBranch },
          { key: "components", label: `Components (${product.components?.length || 0})`, icon: Layers },
          { key: "usage", label: "Usage Monitoring", icon: Activity },
          { key: "maintenance", label: "Repairs & Service", icon: Wrench },
        ].map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key as any)}
            className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-medium transition-colors ${
              tab === t.key
                ? "bg-forest-700 text-ivory-50"
                : "text-charcoal-600 dark:text-sage-200 hover:bg-beige-200/70 dark:hover:bg-charcoal-800"
            }`}
          >
            <t.icon className="w-3.5 h-3.5" /> {t.label}
          </button>
        ))}
      </div>

      {/* TAB: OVERVIEW */}
      {tab === "overview" && (
        <div className="grid lg:grid-cols-12 gap-6">
          <div className="lg:col-span-7 editorial-surface p-6">
            <h2 className="font-display text-2xl text-forest-900 dark:text-ivory-50 mb-1">
              Transparent Health Score Breakdown
            </h2>
            <p className="text-xs text-sage-500 mb-5">{intel?.health?.methodology}</p>
            <div className="space-y-3.5">
              {breakdownEntries.map(([key, item]) => (
                <div key={key}>
                  <div className="flex items-center justify-between text-xs mb-1">
                    <span className="font-medium">{item.label} <span className="text-sage-500">({item.weight_pct}% weight)</span></span>
                    <span className="font-mono">{item.score} / 100 (+{item.weighted_contribution})</span>
                  </div>
                  <div className="h-2 rounded-full bg-beige-200 dark:bg-charcoal-800 overflow-hidden">
                    <div
                      className={`h-full rounded-full ${item.score >= 70 ? "bg-forest-600" : item.score >= 45 ? "bg-copper-500" : "bg-red-600"}`}
                      style={{ width: `${Math.min(100, item.score)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="lg:col-span-5 space-y-6">
            {rec && (
              <div className="editorial-surface p-6 border-t-4 border-t-copper-500">
                <p className="font-mono text-[10px] uppercase tracking-widest text-copper-600 flex items-center gap-1.5">
                  <Scale className="w-3.5 h-3.5" /> Recommended Action
                </p>
                <h3 className="font-display text-3xl text-forest-900 dark:text-ivory-50 mt-1">{rec.action_label}</h3>
                <ul className="mt-3 space-y-1.5 text-xs text-charcoal-600 dark:text-sage-200">
                  {(rec.reasons || []).map((r: string, i: number) => (
                    <li key={i}>• {r}</li>
                  ))}
                </ul>
                <div className="h-44 mt-4">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={costChart}>
                      <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.25} />
                      <XAxis dataKey="option" tick={{ fontSize: 11 }} />
                      <YAxis tick={{ fontSize: 10 }} />
                      <Tooltip />
                      <Bar dataKey="cost" fill="#1B3B2B" radius={[6, 6, 0, 0]} name="Est. Cost (USD)" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <p className="text-[11px] text-sage-500 mt-2">
                  Est. avoided embodied carbon: <strong>{rec.estimated_co2_avoided_kg} kg CO₂e</strong>. {rec.environmental_note}
                </p>
              </div>
            )}

            {intel?.risk && (
              <div className="editorial-surface p-6">
                <h3 className="font-display text-xl mb-2">ML Failure Risk Explanation</h3>
                <p className="text-xs text-sage-500 mb-3">
                  Model: {intel.risk.classifier_name} ({intel.risk.model_version}) · Priority: <strong>{intel.risk.inspection_priority}</strong>
                </p>
                <p className="text-sm text-charcoal-700 dark:text-sage-200 mb-4">{intel.risk.preventive_action}</p>
                <div className="space-y-2">
                  {(intel.risk.contributing_factors || []).map((f: any) => (
                    <div key={f.factor} className="flex items-center justify-between text-xs py-1.5 border-b border-beige-200/70 dark:border-charcoal-800">
                      <span>{f.factor}</span>
                      <span className={`font-mono ${f.impact === "negative" ? "text-copper-600" : "text-forest-600 dark:text-sage-300"}`}>
                        {f.value}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB: LIFECYCLE TIMELINE */}
      {tab === "lifecycle" && (
        <div className="editorial-surface p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="font-display text-2xl">Historical Lifecycle Timeline</h2>
            <button onClick={() => setEventModal(true)} className="editorial-btn-primary text-xs">
              <Plus className="w-3.5 h-3.5" /> Record Stage Event
            </button>
          </div>
          <div className="relative pl-6 border-l-2 border-forest-700/25 dark:border-sage-400/30 space-y-6">
            {(product.lifecycle_events || []).map((ev) => (
              <div key={ev.id} className="relative">
                <span className="absolute -left-[31px] top-1.5 w-3.5 h-3.5 rounded-full bg-copper-500 ring-4 ring-ivory-50 dark:ring-charcoal-900" />
                <div className="flex flex-wrap items-center gap-2 text-xs font-mono">
                  <span className="text-copper-600 font-semibold">{ev.stage_display}</span>
                  <span className="text-sage-500">{ev.event_date}</span>
                  {Number(ev.cost_usd) > 0 && <span className="text-forest-700 dark:text-sage-200">{formatCurrency(ev.cost_usd)}</span>}
                </div>
                <p className="font-medium text-sm mt-0.5">{ev.title}</p>
                {ev.description && <p className="text-xs text-charcoal-600 dark:text-sage-300 mt-1">{ev.description}</p>}
                <p className="text-[11px] text-sage-500 mt-1">{ev.location} · Recorded by {ev.recorded_by_name}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB: COMPONENTS */}
      {tab === "components" && (
        <div className="editorial-surface p-6">
          <div className="flex items-center justify-between mb-5">
            <h2 className="font-display text-2xl">Components, Dependencies & Material Hazards</h2>
            <button onClick={() => setCompModal(true)} className="editorial-btn-primary text-xs">
              <Plus className="w-3.5 h-3.5" /> Add Component
            </button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-[11px] font-mono uppercase text-sage-500 border-b border-beige-200 dark:border-charcoal-700">
                <tr>
                  <th className="text-left py-2">Component</th>
                  <th className="text-left py-2">Material</th>
                  <th className="text-left py-2">Depends On</th>
                  <th className="text-center py-2">Health</th>
                  <th className="text-right py-2">Replace Cost</th>
                  <th className="text-left py-2">Flags</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {(product.components || []).map((c) => (
                  <tr key={c.id}>
                    <td className="py-3">
                      <p className="font-medium">{c.name}</p>
                      <p className="font-mono text-[10px] text-sage-500">{c.component_type} · {c.part_number}</p>
                    </td>
                    <td className="py-3 text-xs">{c.material_name || "—"}</td>
                    <td className="py-3 text-xs text-sage-500">{c.depends_on_name || "Root"}</td>
                    <td className="py-3 text-center"><HealthRing score={Number(c.health_score)} size={36} /></td>
                    <td className="py-3 text-right font-mono text-xs">{formatCurrency(c.replacement_cost_usd)}</td>
                    <td className="py-3">
                      <div className="flex flex-wrap gap-1.5">
                        {c.is_hazardous && (
                          <span className="editorial-badge bg-red-100 text-red-900 text-[10px]">
                            <AlertTriangle className="w-3 h-3" /> Hazardous
                          </span>
                        )}
                        {c.is_recyclable && <span className="editorial-badge bg-forest-100 text-forest-800 text-[10px]">Recyclable</span>}
                        {c.is_reusable && <span className="editorial-badge bg-sage-100 text-forest-700 text-[10px]">Reusable</span>}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB: USAGE */}
      {tab === "usage" && (
        <div className="editorial-surface p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-display text-2xl">Usage & Telemetry Logs</h2>
              <p className="text-xs text-sage-500">Logged manually or via CSV import (no live hardware sensor claim). Every submission updates ML features.</p>
            </div>
            <button onClick={() => setUsageModal(true)} className="editorial-btn-primary text-xs">
              <Plus className="w-3.5 h-3.5" /> Submit Usage Update
            </button>
          </div>
          <div className="grid sm:grid-cols-3 gap-4 pt-2">
            <div className="p-4 rounded-xl bg-ivory-200/50 dark:bg-charcoal-800">
              <p className="text-[11px] font-mono uppercase text-sage-500">Usage Intensity</p>
              <p className="font-display text-2xl mt-1">{product.usage_intensity}</p>
            </div>
            <div className="p-4 rounded-xl bg-ivory-200/50 dark:bg-charcoal-800">
              <p className="text-[11px] font-mono uppercase text-sage-500">Battery Health</p>
              <p className="font-display text-2xl mt-1">{product.latest_battery_health_pct ? `${product.latest_battery_health_pct}%` : "N/A"}</p>
            </div>
            <div className="p-4 rounded-xl bg-ivory-200/50 dark:bg-charcoal-800">
              <p className="text-[11px] font-mono uppercase text-sage-500">Predicted Lifespan Total</p>
              <p className="font-display text-2xl mt-1">{intel?.lifespan?.predicted_total_lifespan_months || "—"} mo</p>
            </div>
          </div>
        </div>
      )}

      {/* TAB: MAINTENANCE */}
      {tab === "maintenance" && (
        <div className="editorial-surface p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-display text-2xl">Repairs & Service Actions</h2>
            <button onClick={() => setRepairModal(true)} className="editorial-btn-copper text-xs">
              <Plus className="w-3.5 h-3.5" /> Log Repair Record
            </button>
          </div>
          <p className="text-sm text-charcoal-600 dark:text-sage-300">
            Recording a repair automatically appends a REPAIR lifecycle event and recomputes product health, ML remaining lifespan, and replacement recommendations.
          </p>
        </div>
      )}

      {/* Modals */}
      <Modal open={eventModal} onClose={() => setEventModal(false)} title="Record Lifecycle Event">
        <form onSubmit={handleAddEvent} className="space-y-4">
          <div>
            <label className="editorial-label">Stage</label>
            <select className="editorial-input" value={eventForm.stage} onChange={(e) => setEventForm({ ...eventForm, stage: e.target.value })}>
              {LIFECYCLE_STAGES.map((s) => <option key={s.key} value={s.key}>{s.label}</option>)}
            </select>
          </div>
          <div>
            <label className="editorial-label">Title</label>
            <input className="editorial-input" required value={eventForm.title} onChange={(e) => setEventForm({ ...eventForm, title: e.target.value })} placeholder="Scheduled calibration completed" />
          </div>
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="editorial-label">Location</label>
              <input className="editorial-input" value={eventForm.location} onChange={(e) => setEventForm({ ...eventForm, location: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Cost (USD)</label>
              <input type="number" step="0.01" className="editorial-input" value={eventForm.cost_usd} onChange={(e) => setEventForm({ ...eventForm, cost_usd: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="editorial-label">Description</label>
            <textarea rows={3} className="editorial-input" value={eventForm.description} onChange={(e) => setEventForm({ ...eventForm, description: e.target.value })} />
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setEventModal(false)} className="editorial-btn-outline">Cancel</button>
            <button type="submit" className="editorial-btn-primary">Save Event</button>
          </div>
        </form>
      </Modal>

      <Modal open={compModal} onClose={() => setCompModal(false)} title="Add Component">
        <form onSubmit={handleAddComponent} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="editorial-label">Component Name</label>
              <input className="editorial-input" required value={compForm.name} onChange={(e) => setCompForm({ ...compForm, name: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Type</label>
              <input className="editorial-input" required value={compForm.component_type} onChange={(e) => setCompForm({ ...compForm, component_type: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Material</label>
              <select className="editorial-input" value={compForm.material} onChange={(e) => setCompForm({ ...compForm, material: e.target.value })}>
                <option value="">Select material</option>
                {materials.map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
              </select>
            </div>
            <div>
              <label className="editorial-label">Health Score (0–100)</label>
              <input type="number" min="0" max="100" className="editorial-input" value={compForm.health_score} onChange={(e) => setCompForm({ ...compForm, health_score: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Replacement Cost (USD)</label>
              <input type="number" step="0.01" className="editorial-input" value={compForm.replacement_cost_usd} onChange={(e) => setCompForm({ ...compForm, replacement_cost_usd: e.target.value })} />
            </div>
            <label className="flex items-center gap-2 text-sm pt-6">
              <input type="checkbox" checked={compForm.is_hazardous} onChange={(e) => setCompForm({ ...compForm, is_hazardous: e.target.checked })} className="accent-copper-500" />
              Contains Hazardous Material
            </label>
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setCompModal(false)} className="editorial-btn-outline">Cancel</button>
            <button type="submit" className="editorial-btn-primary">Add Component</button>
          </div>
        </form>
      </Modal>

      <Modal open={usageModal} onClose={() => setUsageModal(false)} title="Submit Usage Update">
        <form onSubmit={handleAddUsage} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="editorial-label">Daily Usage Hours</label>
              <input type="number" step="0.1" max="24" className="editorial-input" required value={usageForm.daily_usage_hours} onChange={(e) => setUsageForm({ ...usageForm, daily_usage_hours: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Operating Cycles</label>
              <input type="number" className="editorial-input" required value={usageForm.operating_cycles} onChange={(e) => setUsageForm({ ...usageForm, operating_cycles: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Usage Intensity</label>
              <select className="editorial-input" value={usageForm.usage_intensity} onChange={(e) => setUsageForm({ ...usageForm, usage_intensity: e.target.value })}>
                <option value="LIGHT">Light</option>
                <option value="MODERATE">Moderate</option>
                <option value="HEAVY">Heavy</option>
                <option value="CONTINUOUS">Continuous</option>
              </select>
            </div>
            <div>
              <label className="editorial-label">Avg Temperature (°C)</label>
              <input type="number" step="0.1" className="editorial-input" value={usageForm.avg_temperature_c} onChange={(e) => setUsageForm({ ...usageForm, avg_temperature_c: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Battery Health (%)</label>
              <input type="number" max="100" className="editorial-input" value={usageForm.battery_health_pct} onChange={(e) => setUsageForm({ ...usageForm, battery_health_pct: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Physical Condition</label>
              <select className="editorial-input" value={usageForm.physical_condition} onChange={(e) => setUsageForm({ ...usageForm, physical_condition: e.target.value })}>
                {["EXCELLENT", "GOOD", "MODERATE", "POOR", "CRITICAL"].map((g) => <option key={g} value={g}>{g}</option>)}
              </select>
            </div>
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setUsageModal(false)} className="editorial-btn-outline">Cancel</button>
            <button type="submit" className="editorial-btn-primary">Submit & Recalculate</button>
          </div>
        </form>
      </Modal>

      <Modal open={repairModal} onClose={() => setRepairModal(false)} title="Log Repair Record">
        <form onSubmit={handleAddRepair} className="space-y-4">
          <div>
            <label className="editorial-label">Fault Summary</label>
            <input className="editorial-input" required value={repairForm.fault_summary} onChange={(e) => setRepairForm({ ...repairForm, fault_summary: e.target.value })} />
          </div>
          <div>
            <label className="editorial-label">Action Taken</label>
            <textarea rows={2} className="editorial-input" required value={repairForm.action_taken} onChange={(e) => setRepairForm({ ...repairForm, action_taken: e.target.value })} />
          </div>
          <div className="grid sm:grid-cols-3 gap-4">
            <div>
              <label className="editorial-label">Severity</label>
              <select className="editorial-input" value={repairForm.severity} onChange={(e) => setRepairForm({ ...repairForm, severity: e.target.value })}>
                {["MINOR", "MODERATE", "MAJOR", "CRITICAL"].map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <div>
              <label className="editorial-label">Cost (USD)</label>
              <input type="number" step="0.01" className="editorial-input" value={repairForm.repair_cost_usd} onChange={(e) => setRepairForm({ ...repairForm, repair_cost_usd: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Downtime (h)</label>
              <input type="number" step="0.5" className="editorial-input" value={repairForm.downtime_hours} onChange={(e) => setRepairForm({ ...repairForm, downtime_hours: e.target.value })} />
            </div>
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setRepairModal(false)} className="editorial-btn-outline">Cancel</button>
            <button type="submit" className="editorial-btn-copper">Save Repair</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
