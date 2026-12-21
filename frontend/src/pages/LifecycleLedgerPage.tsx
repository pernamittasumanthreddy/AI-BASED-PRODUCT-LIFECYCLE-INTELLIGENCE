import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import { LIFECYCLE_STAGES, type PaginatedResponse, type ProductLifecycleEvent } from "../types";
import { LoadingSkeleton, PageHeader } from "../components/ui";

export default function LifecycleLedgerPage() {
  const [events, setEvents] = useState<ProductLifecycleEvent[]>([]);
  const [stage, setStage] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const params: Record<string, string | number> = { page_size: 60 };
    if (stage) params.stage = stage;
    api
      .get<PaginatedResponse<ProductLifecycleEvent>>("/products/lifecycle-events/", { params })
      .then((res) => setEvents(res.data.results))
      .finally(() => setLoading(false));
  }, [stage]);

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Module 02 · Chain of Custody"
        title="Global 13-Stage Lifecycle Ledger"
        description="Chronological audit log capturing sourcing, manufacturing, ownership, service, refurbishment, and end-of-life transitions."
        actions={
          <select value={stage} onChange={(e) => setStage(e.target.value)} className="editorial-input w-56">
            <option value="">All 13 Stages</option>
            {LIFECYCLE_STAGES.map((s) => (
              <option key={s.key} value={s.key}>{s.label}</option>
            ))}
          </select>
        }
      />

      {loading ? (
        <LoadingSkeleton rows={7} />
      ) : (
        <div className="editorial-surface p-6">
          <div className="relative pl-6 border-l-2 border-forest-700/20 dark:border-sage-400/30 space-y-5">
            {events.map((ev) => (
              <div key={ev.id} className="relative pb-4 border-b border-beige-200/60 dark:border-charcoal-800 last:border-b-0">
                <span className="absolute -left-[31px] top-1.5 w-3 h-3 rounded-full bg-copper-500 ring-4 ring-ivory-50 dark:ring-charcoal-900" />
                <div className="flex flex-wrap items-center gap-2 text-xs font-mono">
                  <span className="editorial-badge bg-forest-50 text-forest-800 dark:bg-forest-900 dark:text-sage-200">
                    {ev.stage_display}
                  </span>
                  <Link to={`/app/products/${ev.product}`} className="text-copper-600 hover:underline font-semibold">
                    {ev.product_code}
                  </Link>
                  <span className="text-sage-500">{ev.event_date}</span>
                </div>
                <p className="font-medium text-sm mt-1">{ev.title} — <span className="text-sage-500 font-normal">{ev.product_name}</span></p>
                {ev.description && <p className="text-xs text-charcoal-600 dark:text-sage-300 mt-0.5">{ev.description}</p>}
                <p className="text-[11px] text-sage-500 mt-1">{ev.location || "Facility"} · By {ev.recorded_by_name}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
