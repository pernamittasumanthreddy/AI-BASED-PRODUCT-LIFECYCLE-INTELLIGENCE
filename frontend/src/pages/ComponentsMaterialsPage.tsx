import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AlertTriangle } from "lucide-react";
import { api, formatCurrency } from "../services/api";
import type { Material, PaginatedResponse, ProductComponent } from "../types";
import { HealthRing, LoadingSkeleton, PageHeader } from "../components/ui";

export default function ComponentsMaterialsPage() {
  const [tab, setTab] = useState<"components" | "materials">("materials");
  const [materials, setMaterials] = useState<Material[]>([]);
  const [components, setComponents] = useState<ProductComponent[]>([]);
  const [hazardOnly, setHazardOnly] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      api.get<PaginatedResponse<Material>>("/catalog/materials/?page_size=60"),
      api.get<PaginatedResponse<ProductComponent>>(`/products/components/?page_size=60${hazardOnly ? "&is_hazardous=true" : ""}`),
    ])
      .then(([mRes, cRes]) => {
        setMaterials(mRes.data.results);
        setComponents(cRes.data.results);
      })
      .finally(() => setLoading(false));
  }, [hazardOnly]);

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Module 03 · Bill of Materials Intelligence"
        title="Components & Material Composition"
        description="Inspect recyclability classes, CO₂e recovery factors, component dependency links, and hazardous substance flags."
        actions={
          <label className="inline-flex items-center gap-2 text-xs font-medium px-4 py-2 rounded-full editorial-surface cursor-pointer">
            <input type="checkbox" checked={hazardOnly} onChange={(e) => setHazardOnly(e.target.checked)} className="accent-copper-500" />
            Hazardous Components Only
          </label>
        }
      />

      <div className="flex gap-2">
        <button onClick={() => setTab("materials")} className={`px-4 py-2 rounded-full text-xs font-medium ${tab === "materials" ? "bg-forest-700 text-ivory-50" : "editorial-surface"}`}>
          Material Library ({materials.length})
        </button>
        <button onClick={() => setTab("components")} className={`px-4 py-2 rounded-full text-xs font-medium ${tab === "components" ? "bg-forest-700 text-ivory-50" : "editorial-surface"}`}>
          Tracked Components ({components.length})
        </button>
      </div>

      {loading ? (
        <LoadingSkeleton rows={6} />
      ) : tab === "materials" ? (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
          {materials.map((m) => (
            <div key={m.id} className="editorial-surface p-5 flex flex-col justify-between">
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <p className="font-mono text-[10px] text-copper-600">{m.code} · {m.material_class}</p>
                    <h3 className="font-display text-lg text-forest-900 dark:text-ivory-50">{m.name}</h3>
                  </div>
                  {m.is_hazardous && (
                    <span className="editorial-badge bg-red-100 text-red-900 text-[10px] shrink-0">
                      <AlertTriangle className="w-3 h-3" /> Hazard
                    </span>
                  )}
                </div>
                {m.hazard_classification && (
                  <p className="text-xs text-copper-700 dark:text-copper-300 mt-2">{m.hazard_classification}</p>
                )}
                <p className="text-xs text-charcoal-600 dark:text-sage-300 mt-2">{m.handling_guidelines}</p>
              </div>
              <div className="grid grid-cols-3 gap-2 pt-4 mt-4 border-t border-beige-200 dark:border-charcoal-800 text-[11px] font-mono">
                <div><span className="text-sage-500 block">Recovery</span>{m.recovery_rate_pct}%</div>
                <div><span className="text-sage-500 block">CO₂ Saved</span>{m.co2_saved_per_kg_recycled}/kg</div>
                <div><span className="text-sage-500 block">Value</span>${m.recovery_value_per_kg_usd}/kg</div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="editorial-surface overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
              <tr>
                <th className="text-left px-4 py-3">Component</th>
                <th className="text-left px-4 py-3">Parent Asset</th>
                <th className="text-left px-4 py-3">Material</th>
                <th className="text-center px-4 py-3">Health</th>
                <th className="text-right px-4 py-3">Cost</th>
                <th className="text-left px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
              {components.map((c) => (
                <tr key={c.id}>
                  <td className="px-4 py-3">
                    <p className="font-medium">{c.name}</p>
                    <p className="font-mono text-[10px] text-sage-500">{c.component_type} · {c.part_number}</p>
                  </td>
                  <td className="px-4 py-3">
                    <Link to={`/app/products/${c.product}`} className="font-mono text-xs text-copper-600 hover:underline">
                      {c.product_code}
                    </Link>
                  </td>
                  <td className="px-4 py-3 text-xs">{c.material_name || "—"}</td>
                  <td className="px-4 py-3 text-center"><HealthRing score={Number(c.health_score)} size={36} /></td>
                  <td className="px-4 py-3 text-right font-mono text-xs">{formatCurrency(c.replacement_cost_usd)}</td>
                  <td className="px-4 py-3">
                    {c.is_hazardous ? (
                      <span className="editorial-badge bg-red-100 text-red-900 text-[10px]">Hazardous</span>
                    ) : (
                      <span className="editorial-badge bg-sage-100 text-forest-700 text-[10px]">{c.status}</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
