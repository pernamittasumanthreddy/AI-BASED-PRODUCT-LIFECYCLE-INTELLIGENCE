import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CheckCircle2, Plus } from "lucide-react";
import { api, extractErrorMessage, formatCurrency } from "../services/api";
import { useToast } from "../app/ToastContext";
import type { PaginatedResponse, Product } from "../types";
import { LoadingSkeleton, Modal, PageHeader, RiskBadge } from "../components/ui";

export default function MaintenancePage() {
  const { notify } = useToast();
  const [tab, setTab] = useState<"maintenance" | "repairs" | "inspections">("maintenance");
  const [maint, setMaint] = useState<any[]>([]);
  const [repairs, setRepairs] = useState<any[]>([]);
  const [inspections, setInspections] = useState<any[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);

  const [form, setForm] = useState({
    product: "",
    title: "",
    maintenance_type: "PREVENTIVE",
    priority: "MEDIUM",
    scheduled_date: new Date().toISOString().slice(0, 10),
    cost_usd: "120",
    description: "",
  });

  const loadAll = async () => {
    setLoading(true);
    try {
      const [mRes, rRes, iRes, pRes] = await Promise.all([
        api.get<PaginatedResponse<any>>("/operations/maintenance/?page_size=40"),
        api.get<PaginatedResponse<any>>("/operations/repairs/?page_size=40"),
        api.get<PaginatedResponse<any>>("/operations/inspections/?page_size=40"),
        api.get<PaginatedResponse<Product>>("/products/items/?page_size=100"),
      ]);
      setMaint(mRes.data.results);
      setRepairs(rRes.data.results);
      setInspections(iRes.data.results);
      setProducts(pRes.data.results);
      if (pRes.data.results.length && !form.product) {
        setForm((prev) => ({ ...prev, product: pRes.data.results[0].id }));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleSchedule = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/operations/maintenance/", form);
      notify("Maintenance order scheduled.", "success");
      setModalOpen(false);
      setForm((prev) => ({ ...prev, title: "", description: "" }));
      loadAll();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  const markCompleted = async (id: string) => {
    try {
      await api.patch(`/operations/maintenance/${id}/`, {
        status: "COMPLETED",
        completed_date: new Date().toISOString().slice(0, 10),
      });
      notify("Maintenance completed; lifecycle timeline and ML health updated.", "success");
      loadAll();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Module 05 · Operations"
        title="Maintenance, Repairs & Inspections"
        description="Schedule preventive service, track fault repairs and downtime, and review technical inspection records."
        actions={
          <button onClick={() => setModalOpen(true)} className="editorial-btn-primary">
            <Plus className="w-4 h-4" /> Schedule Maintenance
          </button>
        }
      />

      <div className="flex gap-2">
        {[
          { k: "maintenance", l: `Work Orders (${maint.length})` },
          { k: "repairs", l: `Repair History (${repairs.length})` },
          { k: "inspections", l: `Inspections (${inspections.length})` },
        ].map((t) => (
          <button
            key={t.k}
            onClick={() => setTab(t.k as any)}
            className={`px-4 py-2 rounded-full text-xs font-medium ${tab === t.k ? "bg-forest-700 text-ivory-50" : "bg-ivory-50 dark:bg-charcoal-900 border border-beige-300 dark:border-charcoal-700"}`}
          >
            {t.l}
          </button>
        ))}
      </div>

      {loading ? (
        <LoadingSkeleton rows={6} />
      ) : (
        <div className="editorial-surface overflow-x-auto">
          {tab === "maintenance" && (
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
                <tr>
                  <th className="text-left px-4 py-3">Work Order</th>
                  <th className="text-left px-4 py-3">Product</th>
                  <th className="text-left px-4 py-3">Priority</th>
                  <th className="text-left px-4 py-3">Status</th>
                  <th className="text-left px-4 py-3">Scheduled</th>
                  <th className="text-right px-4 py-3">Cost</th>
                  <th className="text-right px-4 py-3">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {maint.map((m) => (
                  <tr key={m.id}>
                    <td className="px-4 py-3">
                      <p className="font-medium">{m.title}</p>
                      <p className="text-[11px] text-sage-500">{m.maintenance_type} · {m.engineer_name}</p>
                    </td>
                    <td className="px-4 py-3">
                      <Link to={`/app/products/${m.product}`} className="text-xs font-mono text-copper-600 hover:underline">
                        {m.product_code}
                      </Link>
                      <p className="text-xs">{m.product_name}</p>
                    </td>
                    <td className="px-4 py-3"><RiskBadge risk={m.priority} /></td>
                    <td className="px-4 py-3 font-mono text-xs">{m.status}</td>
                    <td className="px-4 py-3 font-mono text-xs">{m.scheduled_date}</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{formatCurrency(m.cost_usd)}</td>
                    <td className="px-4 py-3 text-right">
                      {m.status !== "COMPLETED" && (
                        <button onClick={() => markCompleted(m.id)} className="inline-flex items-center gap-1 text-xs font-medium text-forest-700 hover:text-copper-600">
                          <CheckCircle2 className="w-4 h-4" /> Complete
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {tab === "repairs" && (
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
                <tr>
                  <th className="text-left px-4 py-3">Fault Summary</th>
                  <th className="text-left px-4 py-3">Product</th>
                  <th className="text-left px-4 py-3">Severity</th>
                  <th className="text-left px-4 py-3">Date</th>
                  <th className="text-right px-4 py-3">Downtime</th>
                  <th className="text-right px-4 py-3">Cost</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {repairs.map((r) => (
                  <tr key={r.id}>
                    <td className="px-4 py-3">
                      <p className="font-medium">{r.fault_summary}</p>
                      <p className="text-xs text-sage-500">{r.action_taken}</p>
                    </td>
                    <td className="px-4 py-3 font-mono text-xs">{r.product_code}</td>
                    <td className="px-4 py-3"><RiskBadge risk={r.severity === "MAJOR" ? "HIGH" : r.severity === "MINOR" ? "LOW" : r.severity} /></td>
                    <td className="px-4 py-3 font-mono text-xs">{r.repair_date}</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{r.downtime_hours}h</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{formatCurrency(r.repair_cost_usd)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {tab === "inspections" && (
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
                <tr>
                  <th className="text-left px-4 py-3">Product</th>
                  <th className="text-left px-4 py-3">Date</th>
                  <th className="text-center px-4 py-3">Structural</th>
                  <th className="text-center px-4 py-3">Electrical</th>
                  <th className="text-center px-4 py-3">Thermal</th>
                  <th className="text-left px-4 py-3">Safety</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {inspections.map((i) => (
                  <tr key={i.id}>
                    <td className="px-4 py-3 font-medium">{i.product_code} · {i.product_name}</td>
                    <td className="px-4 py-3 font-mono text-xs">{i.inspection_date}</td>
                    <td className="px-4 py-3 text-center font-mono text-xs">{i.structural_score}</td>
                    <td className="px-4 py-3 text-center font-mono text-xs">{i.electrical_score}</td>
                    <td className="px-4 py-3 text-center font-mono text-xs">{i.thermal_score}</td>
                    <td className="px-4 py-3">
                      <span className={`editorial-badge ${i.safety_passed ? "bg-forest-100 text-forest-800" : "bg-red-100 text-red-900"}`}>
                        {i.safety_passed ? "Passed" : "Flagged"}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Schedule Maintenance Order">
        <form onSubmit={handleSchedule} className="space-y-4">
          <div>
            <label className="editorial-label">Product</label>
            <select className="editorial-input" required value={form.product} onChange={(e) => setForm({ ...form, product: e.target.value })}>
              {products.map((p) => <option key={p.id} value={p.id}>{p.product_code} — {p.name}</option>)}
            </select>
          </div>
          <div>
            <label className="editorial-label">Title</label>
            <input className="editorial-input" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="Thermal assembly clean & fan check" />
          </div>
          <div className="grid sm:grid-cols-3 gap-4">
            <div>
              <label className="editorial-label">Type</label>
              <select className="editorial-input" value={form.maintenance_type} onChange={(e) => setForm({ ...form, maintenance_type: e.target.value })}>
                {["PREVENTIVE", "CORRECTIVE", "CALIBRATION", "CLEANING", "FIRMWARE", "INSPECTION"].map((t) => <option key={t}>{t}</option>)}
              </select>
            </div>
            <div>
              <label className="editorial-label">Priority</label>
              <select className="editorial-input" value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })}>
                {["LOW", "MEDIUM", "HIGH", "CRITICAL"].map((p) => <option key={p}>{p}</option>)}
              </select>
            </div>
            <div>
              <label className="editorial-label">Scheduled Date</label>
              <input type="date" className="editorial-input" value={form.scheduled_date} onChange={(e) => setForm({ ...form, scheduled_date: e.target.value })} />
            </div>
          </div>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setModalOpen(false)} className="editorial-btn-outline">Cancel</button>
            <button type="submit" className="editorial-btn-primary">Create Order</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
