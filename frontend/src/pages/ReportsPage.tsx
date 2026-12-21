import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Download, FileSpreadsheet, FileText } from "lucide-react";
import { api, extractErrorMessage } from "../services/api";
import { useToast } from "../app/ToastContext";
import type { PaginatedResponse } from "../types";
import { LoadingSkeleton, PageHeader } from "../components/ui";

const REPORT_TYPES = [
  { key: "LIFECYCLE_SUMMARY", title: "Lifecycle Registry Summary", desc: "Complete asset status, health score, RUL, and risk snapshot." },
  { key: "SUSTAINABILITY", title: "Sustainability & Circularity", desc: "Material recovery, waste avoided, CO₂e estimates, and disclosures." },
  { key: "MAINTENANCE", title: "Maintenance & Repair Costs", desc: "Work order history, priorities, downtime, and financial expenditure." },
  { key: "RISK_ASSESSMENT", title: "Failure Risk & Health", desc: "Assets ranked by ML-predicted failure probability with recommendations." },
  { key: "ML_PERFORMANCE", title: "ML Model Evaluation", desc: "Metrics, dataset counts, versions, and active local model metadata." },
];

export default function ReportsPage() {
  const { notify } = useToast();
  const [analytics, setAnalytics] = useState<any>(null);
  const [reports, setReports] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const [aRes, rRes] = await Promise.all([
        api.get("/analytics/overview/"),
        api.get<PaginatedResponse<any>>("/analytics/reports/?page_size=20"),
      ]);
      setAnalytics(aRes.data);
      setReports(rRes.data.results);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const downloadReport = async (reportType: string, format: "PDF" | "CSV") => {
    setGenerating(`${reportType}-${format}`);
    try {
      const res = await api.post(
        "/analytics/reports/generate/",
        { report_type: reportType, file_format: format },
        { responseType: "blob" }
      );
      const url = URL.createObjectURL(res.data);
      const a = document.createElement("a");
      a.href = url;
      a.download = `PLI_${reportType.toLowerCase()}.${format.toLowerCase()}`;
      a.click();
      URL.revokeObjectURL(url);
      notify(`${format} report generated locally and downloaded.`, "success");
      load();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setGenerating(null);
    }
  };

  if (loading || !analytics) return <LoadingSkeleton rows={6} />;

  return (
    <div className="space-y-8">
      <PageHeader
        eyebrow="Module 13 · Analytics & Exports"
        title="Executive Analytics & PDF / CSV Reports"
        description="Real-time database visualizations paired with local ReportLab PDF generation and CSV export."
      />

      <div className="editorial-surface p-6">
        <h2 className="font-display text-2xl mb-4">Repair vs. Replacement Cost by Category (USD)</h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={analytics.repair_vs_replace}>
              <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.3} />
              <XAxis dataKey="category" tick={{ fontSize: 10 }} angle={-15} textAnchor="end" height={54} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Bar dataKey="avg_repair" fill="#1B3B2B" name="Avg Repair Cost" radius={[5, 5, 0, 0]} />
              <Bar dataKey="avg_replace" fill="#B86F43" name="Avg Replace Cost" radius={[5, 5, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <section>
        <h2 className="font-display text-2xl mb-4">Generate Local Reports</h2>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
          {REPORT_TYPES.map((rt) => (
            <div key={rt.key} className="editorial-surface p-6 flex flex-col justify-between gap-4">
              <div>
                <h3 className="font-display text-xl text-forest-900 dark:text-ivory-50">{rt.title}</h3>
                <p className="text-xs text-charcoal-600 dark:text-sage-300 mt-1.5">{rt.desc}</p>
              </div>
              <div className="flex gap-2">
                <button
                  disabled={generating === `${rt.key}-PDF`}
                  onClick={() => downloadReport(rt.key, "PDF")}
                  className="editorial-btn-primary py-2 px-4 text-xs flex-1"
                >
                  <FileText className="w-3.5 h-3.5" />
                  {generating === `${rt.key}-PDF` ? "Building..." : "Export PDF"}
                </button>
                <button
                  disabled={generating === `${rt.key}-CSV`}
                  onClick={() => downloadReport(rt.key, "CSV")}
                  className="editorial-btn-outline py-2 px-4 text-xs flex-1"
                >
                  <FileSpreadsheet className="w-3.5 h-3.5" /> CSV
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>

      {reports.length > 0 && (
        <div className="editorial-surface p-6">
          <h3 className="font-display text-xl mb-4">Recent Report Generation Log</h3>
          <div className="divide-y divide-beige-200 dark:divide-charcoal-800 text-sm">
            {reports.map((r) => (
              <div key={r.id} className="py-3 flex items-center justify-between gap-3">
                <div>
                  <p className="font-medium flex items-center gap-2">
                    <Download className="w-3.5 h-3.5 text-copper-500" /> {r.title}
                  </p>
                  <p className="font-mono text-[10px] text-sage-500">{r.file_path} · {r.record_count} rows · By {r.generated_by_name}</p>
                </div>
                <span className="editorial-badge bg-forest-50 text-forest-800">{r.file_format}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
