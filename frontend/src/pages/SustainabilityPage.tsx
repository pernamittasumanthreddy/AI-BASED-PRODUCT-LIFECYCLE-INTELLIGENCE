import { useEffect, useState } from "react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Info } from "lucide-react";
import { api, formatCurrency } from "../services/api";
import type { PaginatedResponse } from "../types";
import { LoadingSkeleton, PageHeader, StatMetric } from "../components/ui";

export default function SustainabilityPage() {
  const [overview, setOverview] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get("/circularity/sustainability/overview/"),
      api.get<PaginatedResponse<any>>("/circularity/sustainability/?page_size=24"),
    ])
      .then(([oRes, hRes]) => {
        setOverview(oRes.data);
        setHistory(hRes.data.results);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading || !overview) return <LoadingSkeleton rows={6} />;

  return (
    <div className="space-y-8">
      <PageHeader
        eyebrow="Module 12 · Environmental Impact"
        title="Sustainability Analytics & Methodology"
        description="Estimated waste reduction, material recovery, lifecycle extension, and carbon savings computed locally with explicit assumptions."
      />

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatMetric label="Circular Recovery Rate" value={`${overview.circular_recovery_rate_pct}%`} />
        <StatMetric label="Est. Waste Avoided" value={`${overview.estimated_waste_avoided_kg} kg`} accent="sage" />
        <StatMetric label="Est. CO₂e Avoided" value={`${overview.estimated_co2_saved_kg.toLocaleString()} kg`} accent="copper" />
        <StatMetric label="Recovery Value" value={formatCurrency(overview.estimated_recovery_value_usd)} accent="charcoal" />
      </div>

      <div className="editorial-surface p-6">
        <h2 className="font-display text-2xl mb-4">Monthly Estimated CO₂e Savings Trajectory (kg)</h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={history}>
              <defs>
                <linearGradient id="co2Grad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#2D5F46" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#2D5F46" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.3} />
              <XAxis dataKey="period_label" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Area type="monotone" dataKey="estimated_co2_saved_kg" stroke="#1B3B2B" strokeWidth={2.5} fill="url(#co2Grad)" name="Est. CO₂e Saved (kg)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="editorial-surface p-6 bg-forest-50/70 dark:bg-forest-900/25 border-forest-200 dark:border-forest-800">
        <h3 className="font-display text-xl flex items-center gap-2 text-forest-900 dark:text-ivory-50 mb-3">
          <Info className="w-5 h-5 text-copper-500" /> Calculation Assumptions & Disclosure
        </h3>
        <ul className="space-y-2 text-sm text-charcoal-700 dark:text-sage-200">
          {(overview.methodology_assumptions || []).map((a: string, i: number) => (
            <li key={i}>• {a}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}
