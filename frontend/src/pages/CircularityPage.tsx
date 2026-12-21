import React, { useEffect, useState } from "react";
import { AlertTriangle, Plus, Recycle, ShieldCheck } from "lucide-react";
import { api, extractErrorMessage, formatCurrency } from "../services/api";
import { useToast } from "../app/ToastContext";
import type { PaginatedResponse, Product } from "../types";
import { LoadingSkeleton, Modal, PageHeader } from "../components/ui";

export default function CircularityPage() {
  const { notify } = useToast();
  const [tab, setTab] = useState<"refurb" | "recycling" | "facilities">("refurb");
  const [refurbs, setRefurbs] = useState<any[]>([]);
  const [recycles, setRecycles] = useState<any[]>([]);
  const [facilities, setFacilities] = useState<any[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [recModal, setRecModal] = useState(false);

  const [recForm, setRecForm] = useState({
    product: "",
    facility: "",
    disposition_type: "COMPONENT_HARVEST",
    total_weight_kg: "2.2",
    recovered_material_kg: "1.9",
    reusable_components_count: "2",
    estimated_co2_saved_kg: "85",
    hazardous_handling_verified: false,
    certificate_reference: "CERT-LOCAL-2026",
  });

  const load = async () => {
    setLoading(true);
    try {
      const [rf, rc, fc, pr] = await Promise.all([
        api.get<PaginatedResponse<any>>("/circularity/refurbishments/?page_size=50"),
        api.get<PaginatedResponse<any>>("/circularity/recycling/?page_size=50"),
        api.get<PaginatedResponse<any>>("/circularity/facilities/?page_size=30"),
        api.get<PaginatedResponse<Product>>("/products/items/?page_size=100"),
      ]);
      setRefurbs(rf.data.results);
      setRecycles(rc.data.results);
      setFacilities(fc.data.results);
      setProducts(pr.data.results);
      if (pr.data.results.length && !recForm.product) {
        setRecForm((prev) => ({ ...prev, product: pr.data.results[0].id }));
      }
      if (fc.data.results.length && !recForm.facility) {
        setRecForm((prev) => ({ ...prev, facility: fc.data.results[0].id }));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleLogRecycling = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/circularity/recycling/", recForm);
      notify("Recycling record created and lifecycle updated.", "success");
      setRecModal(false);
      load();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Modules 10 & 11 · Circular Operations"
        title="Refurbishment & Recycling Intelligence"
        description="Manage refurbishment certifications, material recovery pipelines, and hazardous-material safety routing across certified facilities."
        actions={
          <button onClick={() => setRecModal(true)} className="editorial-btn-primary">
            <Plus className="w-4 h-4" /> Log Recycling Intake
          </button>
        }
      />

      <div className="flex flex-wrap gap-2">
        {[
          { k: "refurb", l: `Refurbishments (${refurbs.length})` },
          { k: "recycling", l: `Recycling Records (${recycles.length})` },
          { k: "facilities", l: `Certified Facilities (${facilities.length})` },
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
      ) : tab === "facilities" ? (
        <div className="grid md:grid-cols-2 gap-5">
          {facilities.map((f) => (
            <div key={f.id} className="editorial-surface p-6">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-display text-xl text-forest-900 dark:text-ivory-50">{f.name}</h3>
                  <p className="text-xs text-sage-500">{f.city}, {f.country} · {f.certification}</p>
                </div>
                <span className="font-mono text-sm font-semibold text-forest-700 dark:text-sage-200">{f.material_recovery_rate_pct}%</span>
              </div>
              <div className="flex flex-wrap gap-2 mt-4">
                {f.accepts_hazardous && (
                  <span className="editorial-badge bg-copper-100 text-copper-700">
                    <ShieldCheck className="w-3 h-3" /> Hazardous Certified
                  </span>
                )}
                {f.accepts_batteries && <span className="editorial-badge bg-forest-100 text-forest-800">Battery Recovery</span>}
                <span className="editorial-badge bg-sage-100 text-forest-700">{f.record_count} batches</span>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="editorial-surface overflow-x-auto">
          {tab === "refurb" ? (
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
                <tr>
                  <th className="text-left px-4 py-3">Product</th>
                  <th className="text-left px-4 py-3">Status / Grade</th>
                  <th className="text-right px-4 py-3">Est. Cost</th>
                  <th className="text-right px-4 py-3">Lifespan Gain</th>
                  <th className="text-right px-4 py-3">Reuse Score</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {refurbs.map((r) => (
                  <tr key={r.id}>
                    <td className="px-4 py-3">
                      <p className="font-medium">{r.product_name}</p>
                      <p className="font-mono text-[10px] text-sage-500">{r.product_code} · {r.category_name}</p>
                    </td>
                    <td className="px-4 py-3">
                      <span className="editorial-badge bg-forest-100 text-forest-800">{r.status}</span>
                      <span className="ml-2 font-mono text-xs">{r.certification_grade}</span>
                    </td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{formatCurrency(r.estimated_cost_usd)}</td>
                    <td className="px-4 py-3 text-right font-mono text-xs text-forest-700 dark:text-sage-200">+{r.predicted_lifespan_gain_months} mo</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{r.reuse_suitability_score}/100</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
                <tr>
                  <th className="text-left px-4 py-3">Product / Cert</th>
                  <th className="text-left px-4 py-3">Facility</th>
                  <th className="text-left px-4 py-3">Hazard Check</th>
                  <th className="text-right px-4 py-3">Recovered</th>
                  <th className="text-right px-4 py-3">Est. CO₂e Saved</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {recycles.map((r) => (
                  <tr key={r.id}>
                    <td className="px-4 py-3">
                      <p className="font-medium">{r.product_code} · {r.product_name}</p>
                      <p className="font-mono text-[10px] text-sage-500">{r.certificate_reference}</p>
                    </td>
                    <td className="px-4 py-3 text-xs">{r.facility_name}</td>
                    <td className="px-4 py-3">
                      {r.contains_hazardous_materials ? (
                        <span className="editorial-badge bg-copper-100 text-copper-700">
                          <AlertTriangle className="w-3 h-3" /> {r.hazardous_handling_verified ? "Verified Safe" : "Pending"}
                        </span>
                      ) : (
                        <span className="editorial-badge bg-sage-100 text-forest-700">
                          <Recycle className="w-3 h-3" /> Standard
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{r.recovered_material_kg} kg</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{r.estimated_co2_saved_kg} kg</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      <Modal open={recModal} onClose={() => setRecModal(false)} title="Log Certified Recycling Record" subtitle="Backend blocks non-certified facilities for products containing hazardous materials.">
        <form onSubmit={handleLogRecycling} className="space-y-4">
          <div>
            <label className="editorial-label">Product</label>
            <select className="editorial-input" value={recForm.product} onChange={(e) => setRecForm({ ...recForm, product: e.target.value })}>
              {products.map((p) => <option key={p.id} value={p.id}>{p.product_code} — {p.name}</option>)}
            </select>
          </div>
          <div>
            <label className="editorial-label">Recycling Facility</label>
            <select className="editorial-input" value={recForm.facility} onChange={(e) => setRecForm({ ...recForm, facility: e.target.value })}>
              {facilities.map((f) => (
                <option key={f.id} value={f.id}>
                  {f.name} ({f.accepts_hazardous ? "Hazardous Certified" : "Non-Hazardous Only"})
                </option>
              ))}
            </select>
          </div>
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="editorial-label">Disposition Type</label>
              <select className="editorial-input" value={recForm.disposition_type} onChange={(e) => setRecForm({ ...recForm, disposition_type: e.target.value })}>
                <option value="RECYCLED">Material Recycling</option>
                <option value="COMPONENT_HARVEST">Component Harvesting</option>
                <option value="HAZARDOUS_TREATMENT">Hazardous Treatment</option>
                <option value="CONTROLLED_DISPOSAL">Controlled Disposal</option>
              </select>
            </div>
            <div>
              <label className="editorial-label">Recovered Material (kg)</label>
              <input type="number" step="0.1" className="editorial-input" value={recForm.recovered_material_kg} onChange={(e) => setRecForm({ ...recForm, recovered_material_kg: e.target.value })} />
            </div>
          </div>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={recForm.hazardous_handling_verified} onChange={(e) => setRecForm({ ...recForm, hazardous_handling_verified: e.target.checked })} className="accent-copper-500" />
            Hazardous material compliance & manifest verified
          </label>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setRecModal(false)} className="editorial-btn-outline">Cancel</button>
            <button type="submit" className="editorial-btn-primary">Submit Record</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
