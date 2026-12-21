import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Check, Scale, X } from "lucide-react";
import { api, extractErrorMessage, formatCurrency } from "../services/api";
import { useToast } from "../app/ToastContext";
import type { PaginatedResponse } from "../types";
import { LoadingSkeleton, PageHeader } from "../components/ui";

export default function RecommendationsPage() {
  const { notify } = useToast();
  const [recs, setRecs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [actionFilter, setActionFilter] = useState("");

  const load = async () => {
    setLoading(true);
    try {
      const params: Record<string, string | number> = { status: "ACTIVE", page_size: 60 };
      if (actionFilter) params.action = actionFilter;
      const res = await api.get<PaginatedResponse<any>>("/intelligence/recommendations/", { params });
      setRecs(res.data.results);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [actionFilter]);

  const updateStatus = async (id: string, status: "ACCEPTED" | "DISMISSED") => {
    try {
      await api.patch(`/intelligence/recommendations/${id}/`, { status });
      notify(`Recommendation marked as ${status.toLowerCase()}.`, "success");
      load();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Module 09 · Decision Intelligence"
        title="Repair vs. Replace Recommendations"
        description="Transparent financial and carbon-avoidance comparisons guiding whether to continue, maintain, repair, refurbish, replace, or recycle each asset."
        actions={
          <select value={actionFilter} onChange={(e) => setActionFilter(e.target.value)} className="editorial-input w-56">
            <option value="">All Actions</option>
            <option value="CONTINUE_USING">Continue Using</option>
            <option value="SCHEDULE_MAINTENANCE">Schedule Maintenance</option>
            <option value="REPAIR">Repair</option>
            <option value="REPLACE_COMPONENT">Replace Component</option>
            <option value="REFURBISH">Refurbish</option>
            <option value="REPLACE_PRODUCT">Replace Complete Product</option>
            <option value="RECYCLE">Recycle</option>
          </select>
        }
      />

      {loading ? (
        <LoadingSkeleton rows={6} />
      ) : (
        <div className="grid md:grid-cols-2 gap-5">
          {recs.map((r) => (
            <div key={r.id} className="editorial-surface p-6 flex flex-col justify-between gap-4 border-l-4 border-l-copper-500">
              <div>
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <Link to={`/app/products/${r.product}`} className="font-display text-xl text-forest-900 dark:text-ivory-50 hover:text-copper-600">
                      {r.product_name}
                    </Link>
                    <p className="font-mono text-[10px] text-sage-500">{r.product_code} · {r.category_name} · Health {r.health_score} · RUL {r.rul_months} mo</p>
                  </div>
                  <span className="editorial-badge bg-forest-700 text-ivory-50 shrink-0">
                    <Scale className="w-3 h-3" /> {r.action_label}
                  </span>
                </div>

                <ul className="mt-4 space-y-1.5 text-xs text-charcoal-600 dark:text-sage-200">
                  {(r.reasons || []).map((txt: string, i: number) => (
                    <li key={i}>• {txt}</li>
                  ))}
                </ul>

                <div className="grid grid-cols-3 gap-3 mt-4 pt-4 border-t border-beige-200 dark:border-charcoal-800 text-xs">
                  <div>
                    <p className="text-[10px] font-mono uppercase text-sage-500">Repair Est.</p>
                    <p className="font-mono font-semibold text-forest-700 dark:text-sage-200">{formatCurrency(r.repair_cost_usd)}</p>
                  </div>
                  <div>
                    <p className="text-[10px] font-mono uppercase text-sage-500">Refurbish Est.</p>
                    <p className="font-mono font-semibold">{formatCurrency(r.refurbish_cost_usd)}</p>
                  </div>
                  <div>
                    <p className="text-[10px] font-mono uppercase text-sage-500">Replace New</p>
                    <p className="font-mono font-semibold text-copper-600">{formatCurrency(r.replacement_cost_usd)}</p>
                  </div>
                </div>
              </div>

              <div className="flex items-center justify-between pt-2">
                <span className="text-[11px] font-mono text-forest-700 dark:text-sage-300">
                  Est. {r.estimated_co2_avoided_kg} kg CO₂e avoided
                </span>
                <div className="flex gap-2">
                  <button onClick={() => updateStatus(r.id, "ACCEPTED")} className="editorial-btn-primary py-1.5 px-3 text-xs">
                    <Check className="w-3.5 h-3.5" /> Accept
                  </button>
                  <button onClick={() => updateStatus(r.id, "DISMISSED")} className="editorial-btn-outline py-1.5 px-3 text-xs">
                    <X className="w-3.5 h-3.5" /> Dismiss
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
