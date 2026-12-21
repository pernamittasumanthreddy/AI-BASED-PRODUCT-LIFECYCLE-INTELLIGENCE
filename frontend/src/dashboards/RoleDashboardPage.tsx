import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AlertTriangle, ArrowRight, ArrowUpRight, BatteryCharging, Leaf, Recycle, Sparkles, Wrench } from "lucide-react";
import { api, formatCurrency } from "../services/api";
import { useAuth } from "../app/AuthContext";
import {
  ConditionBadge,
  HealthRing,
  LoadingSkeleton,
  RiskBadge,
  StatMetric,
} from "../components/ui";

const PALETTE = ["#1B3B2B", "#CE8457", "#7A9183", "#C4B39A", "#2D5F46", "#995731"];

export default function RoleDashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .get("/analytics/dashboard/")
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, [user?.role]);

  if (loading) return <LoadingSkeleton rows={7} />;
  if (!data) return null;

  // 1. CUSTOMER / PRODUCT OWNER
  if (data.role === "CUSTOMER") {
    return (
      <div className="space-y-8">
        <div className="obsidian-panel p-8 md:p-10 grid md:grid-cols-12 gap-6 items-center relative overflow-hidden">
          <img src="/assets/copper-macro.jpg" alt="" className="absolute inset-0 w-full h-full object-cover opacity-25 pointer-events-none" />
          <div className="md:col-span-8 relative z-10">
            <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-copper-300 mb-2">
              Owner Care Studio
            </p>
            <h1 className="font-display text-4xl md:text-5xl text-white leading-tight">
              Hello, <span className="copper-gradient-text italic">{user?.first_name}</span>
            </h1>
            <p className="text-sm text-[#B4C4BA] mt-2 max-w-xl">
              Live remaining-life estimates, battery state, and repair vs. replace guidance for your registered devices.
            </p>
          </div>
          <div className="md:col-span-4 flex md:justify-end relative z-10">
            <Link to="/app/products" className="editorial-btn-copper">
              Register Product <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatMetric label="My Products" value={data.kpis.my_products_count} accent="sage" sublabel="Registered assets" />
          <StatMetric label="Avg. Health" value={`${data.kpis.avg_health}`} accent="forest" sublabel="Out of 100 composite" />
          <StatMetric label="Avg. Life Left" value={`${data.kpis.avg_rul_months} mo`} accent="copper" sublabel="Local ML forecast" />
          <StatMetric label="Action Needed" value={data.kpis.attention_needed} accent="charcoal" sublabel="Elevated risk assets" />
        </div>

        <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-5">
          {data.products.map((p: any) => (
            <Link
              key={p.id}
              to={`/app/products/${p.id}`}
              className="editorial-surface spotlight-border p-6 flex items-start gap-4 hover:-translate-y-0.5 transition-all group"
            >
              <HealthRing score={p.health_score} size={70} />
              <div className="flex-1 min-w-0">
                <p className="font-mono text-[10px] text-copper-600">{p.product_code}</p>
                <h3 className="font-display text-xl text-[#11241B] dark:text-[#F7F3EC] truncate group-hover:text-copper-600">
                  {p.name}
                </h3>
                <p className="text-xs text-[#5C7365]">{p.category} · {p.stage}</p>
                <div className="flex flex-wrap items-center gap-2 mt-3">
                  <RiskBadge risk={p.risk_level} />
                  <span className="font-mono text-xs">{p.rul_months} mo left</span>
                  {p.battery_health != null && (
                    <span className="inline-flex items-center gap-1 font-mono text-[11px] text-[#1B3B2B] dark:text-sage-200">
                      <BatteryCharging className="w-3.5 h-3.5" /> {p.battery_health}%
                    </span>
                  )}
                </div>
              </div>
            </Link>
          ))}
        </div>

        <div className="grid lg:grid-cols-2 gap-6">
          <div className="editorial-surface p-6">
            <h3 className="font-display text-2xl mb-4">Smart Recommendations</h3>
            <div className="space-y-3">
              {data.recommendations.map((r: any) => (
                <Link key={r.id} to={`/app/products/${r.product_id}`} className="block p-4 rounded-2xl bg-[#EFE9DD]/70 dark:bg-[#0B1410] hover:border-copper-500 border border-transparent transition-colors">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-medium text-sm">{r.product_name}</span>
                    <span className="editorial-badge bg-copper-500 text-white">{r.action_label}</span>
                  </div>
                  <p className="text-xs text-[#5C7365] dark:text-[#A8B8AC] mt-1.5">{r.reason}</p>
                  <p className="font-mono text-[11px] mt-2">
                    Repair {formatCurrency(r.repair_cost_usd)} vs New {formatCurrency(r.replacement_cost_usd)}
                  </p>
                </Link>
              ))}
            </div>
          </div>
          <div className="editorial-surface p-6">
            <h3 className="font-display text-2xl mb-4">Service Timeline</h3>
            <div className="divide-y divide-[#1B3B2B]/10 dark:divide-white/10">
              {data.maintenance_history.map((m: any) => (
                <div key={m.id} className="py-3 flex items-center justify-between gap-3">
                  <div>
                    <p className="text-sm font-medium">{m.title}</p>
                    <p className="text-xs text-[#5C7365]">{m.product_name} · {m.scheduled_date}</p>
                  </div>
                  <span className="font-mono text-xs text-copper-600">{formatCurrency(m.cost_usd)}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 2. MAINTENANCE ENGINEER
  if (data.role === "MAINTENANCE_ENGINEER") {
    return (
      <div className="space-y-8">
        <div className="obsidian-panel p-8 md:p-10 grid md:grid-cols-12 gap-6 items-center relative overflow-hidden">
          <div className="absolute -right-20 -top-20 w-72 h-72 rounded-full bg-copper-500/20 blur-3xl" />
          <div className="md:col-span-8 relative z-10">
            <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-copper-300 mb-2">
              Diagnostics &amp; Field Operations
            </p>
            <h1 className="font-display text-4xl md:text-5xl text-white">
              Repair &amp; Alert <span className="copper-gradient-text italic">Workbench</span>
            </h1>
            <p className="text-sm text-[#B4C4BA] mt-2">
              {data.kpis.critical_products} assets flagged elevated risk · {data.kpis.pending_repairs} active work orders in queue.
            </p>
          </div>
          <div className="md:col-span-4 flex md:justify-end relative z-10">
            <Link to="/app/maintenance" className="editorial-btn-copper">
              <Wrench className="w-4 h-4" /> Open Queue
            </Link>
          </div>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          <StatMetric label="Pending Orders" value={data.kpis.pending_repairs} accent="copper" />
          <StatMetric label="Elevated Risk" value={data.kpis.critical_products} accent="forest" />
          <StatMetric label="Inspections" value={data.kpis.inspections_completed} accent="sage" />
          <StatMetric label="Success Rate" value={`${data.kpis.repair_success_rate_pct}%`} accent="sage" />
          <StatMetric label="Avg Downtime" value={`${data.kpis.avg_downtime_hours}h`} accent="charcoal" />
        </div>

        <div className="grid lg:grid-cols-12 gap-6">
          <div className="lg:col-span-7 editorial-surface p-6">
            <h3 className="font-display text-2xl mb-4 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-copper-500" /> Critical Queue
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="text-[10px] font-mono uppercase tracking-wider text-[#5C7365] border-b border-[#1B3B2B]/15">
                  <tr>
                    <th className="text-left py-2.5">Asset</th>
                    <th className="text-left py-2.5">Health</th>
                    <th className="text-left py-2.5">Risk</th>
                    <th className="text-right py-2.5">Prob.</th>
                    <th className="text-right py-2.5">RUL</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#1B3B2B]/10 dark:divide-white/10">
                  {data.critical_queue.map((p: any) => (
                    <tr key={p.id} className="hover:bg-[#1B3B2B]/5 dark:hover:bg-white/5">
                      <td className="py-3">
                        <Link to={`/app/products/${p.id}`} className="font-medium hover:text-copper-600">{p.name}</Link>
                        <p className="font-mono text-[10px] text-[#5C7365]">{p.product_code}</p>
                      </td>
                      <td className="py-3 font-mono">{p.health_score.toFixed(1)}</td>
                      <td className="py-3"><RiskBadge risk={p.risk_level} /></td>
                      <td className="py-3 text-right font-mono">{(p.failure_probability * 100).toFixed(0)}%</td>
                      <td className="py-3 text-right font-mono">{p.rul_months}m</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="lg:col-span-5 editorial-surface p-6">
            <h3 className="font-display text-2xl mb-4">Repair Volume</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.repair_trend}>
                  <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                  <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#CE8457" radius={[8, 8, 0, 0]} name="Repairs" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 3. SUSTAINABILITY MANAGER
  if (data.role === "SUSTAINABILITY_MANAGER") {
    const ov = data.overview;
    return (
      <div className="space-y-8">
        <div className="copper-panel p-8 md:p-10 grid md:grid-cols-12 gap-6 items-center relative overflow-hidden">
          <div className="absolute -left-16 -bottom-16 w-72 h-72 rounded-full bg-white/15 blur-3xl" />
          <div className="md:col-span-8 relative z-10">
            <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-[#FCE8D6] mb-2">
              Circular Recovery Command
            </p>
            <h1 className="font-display text-4xl md:text-5xl text-white">
              Impact &amp; Recovery Ledger
            </h1>
            <p className="text-sm text-[#FBE8D6]/90 mt-2 max-w-xl">
              Tracking modeled carbon savings, material reclamation yield, refurbishment extensions, and hazardous routing compliance.
            </p>
          </div>
          <div className="md:col-span-4 flex md:justify-end relative z-10">
            <Link to="/app/circularity" className="px-6 py-3 rounded-full bg-[#132A1F] text-white text-sm font-medium inline-flex items-center gap-2 hover:bg-[#1E4030] transition-colors">
              <Recycle className="w-4 h-4" /> Manage Recovery
            </Link>
          </div>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatMetric label="Recovery Rate" value={`${ov.circular_recovery_rate_pct}%`} accent="forest" />
          <StatMetric label="Est. CO₂e Saved" value={`${ov.estimated_co2_saved_kg.toLocaleString()} kg`} accent="sage" sublabel="Modeled estimate" />
          <StatMetric label="Reclaimed Mass" value={`${ov.estimated_material_recovered_kg} kg`} accent="copper" />
          <StatMetric label="Life Extended" value={`${ov.estimated_lifecycle_extension_months} mo`} accent="charcoal" />
        </div>

        <div className="grid lg:grid-cols-12 gap-6">
          <div className="lg:col-span-5 editorial-surface p-6">
            <h3 className="font-display text-2xl mb-4 flex items-center gap-2">
              <Leaf className="w-5 h-5 text-[#2D5F46]" /> Disposition Split
            </h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={data.disposition_chart} dataKey="value" nameKey="name" innerRadius={58} outerRadius={94} paddingAngle={4}>
                    {data.disposition_chart.map((_: any, i: number) => (
                      <Cell key={i} fill={PALETTE[i % PALETTE.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="lg:col-span-7 editorial-surface p-6">
            <h3 className="font-display text-2xl mb-4">Recovery by Facility (kg)</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.facility_recovery} layout="vertical" margin={{ left: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                  <XAxis type="number" tick={{ fontSize: 11 }} />
                  <YAxis dataKey="facility" type="category" width={155} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="recovered_kg" fill="#132A1F" radius={[0, 8, 8, 0]} name="Recovered (kg)" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // 4 & 5. SUPER ADMIN & ORG ADMIN
  const isSuper = data.role === "SUPER_ADMIN";
  return (
    <div className="space-y-7">
      {/* Bold Obsidian Editorial Hero Banner */}
      <div className="obsidian-panel p-8 md:p-10 grid lg:grid-cols-12 gap-8 items-center relative overflow-hidden">
        <img
          src="/assets/copper-macro.jpg"
          alt=""
          className="absolute inset-0 w-full h-full object-cover opacity-28 pointer-events-none"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-[#0A1610]/95 via-[#0E1E16]/70 to-transparent pointer-events-none" />
        <div className="lg:col-span-8 relative z-10">
          <p className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.22em] text-copper-300 mb-2">
            <Sparkles className="w-3.5 h-3.5" />
            {isSuper ? "Super Administrator Studio" : `${user?.organization_name || "Organization"} Studio`}
          </p>
          <h1 className="font-display text-4xl md:text-5xl text-white leading-[1.05]">
            Global Lifecycle <span className="copper-gradient-text italic">Pulse.</span>
          </h1>
          <p className="text-sm text-[#C7D3CB] mt-2.5 max-w-xl">
            Live synthesis across {data.kpis.total_products} serialized assets, local XGBoost RUL forecasts, failure risk posture, and circular recovery yield.
          </p>
        </div>
        <div className="lg:col-span-4 flex flex-wrap lg:justify-end gap-3 relative z-10">
          <Link to="/app/intelligence" className="px-5 py-2.5 rounded-full border border-white/25 text-xs font-medium text-white hover:bg-white/10 transition-colors">
            ML Studio
          </Link>
          <Link to="/app/products" className="editorial-btn-copper text-xs">
            Explore Registry <ArrowUpRight className="w-4 h-4" />
          </Link>
        </div>
      </div>

      {/* Distinct Contrast Metric Quartet */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatMetric label="Tracked Assets" value={data.kpis.total_products} accent="forest" sublabel={isSuper ? `${data.kpis.organizations_count} orgs · ${data.kpis.users_count} users` : "Active inventory"} />
        <StatMetric label="Elevated Risk" value={data.kpis.high_risk_count} accent="copper" sublabel={`${data.kpis.open_maintenance} open work orders`} />
        <StatMetric label="Avg Health Index" value={`${data.kpis.avg_health_score}`} accent="sage" sublabel={`Avg RUL ${data.kpis.avg_rul_months} mo`} />
        <StatMetric label="Circular Recovery" value={`${data.kpis.circular_recovery_rate_pct}%`} accent="charcoal" sublabel={`Est. ${Math.round(data.kpis.estimated_co2_saved_kg).toLocaleString()} kg CO₂e`} />
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-8 editorial-surface p-7">
          <div className="flex items-center justify-between mb-5">
            <h3 className="font-display text-2xl text-[#11241B] dark:text-[#F7F3EC]">Lifecycle Velocity</h3>
            <span className="font-mono text-[10px] uppercase tracking-widest text-[#5C7365]">Last 12 Months</span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.monthly_lifecycle_trends}>
                <defs>
                  <linearGradient id="emeraldCopper" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#CE8457" stopOpacity={0.42} />
                    <stop offset="95%" stopColor="#1B3B2B" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.18} />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Area type="monotone" dataKey="events" stroke="#B86F43" strokeWidth={2.5} fill="url(#emeraldCopper)" name="Events" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-4 obsidian-panel p-7">
          <h3 className="font-display text-2xl text-white mb-4">Risk Posture</h3>
          <div className="h-52">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={data.risk_distribution} dataKey="count" nameKey="risk" innerRadius={52} outerRadius={84} paddingAngle={4}>
                  {data.risk_distribution.map((entry: any, i: number) => (
                    <Cell
                      key={i}
                      fill={
                        entry.risk === "LOW"
                          ? "#3D805E"
                          : entry.risk === "MEDIUM"
                          ? "#C4B39A"
                          : entry.risk === "HIGH"
                          ? "#CE8457"
                          : "#C94A3F"
                      }
                    />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-2 pt-3 border-t border-white/10 text-xs font-mono">
            {data.risk_distribution.map((r: any) => (
              <div key={r.risk} className="flex justify-between text-[#C7D3CB]">
                <span>{r.risk}</span>
                <strong className="text-white">{r.count}</strong>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-6 editorial-surface p-7">
          <h3 className="font-display text-2xl mb-4">Category Health vs. RUL</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.category_performance}>
                <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.18} />
                <XAxis dataKey="category" tick={{ fontSize: 10 }} interval={0} angle={-18} textAnchor="end" height={58} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="avg_health" fill="#132A1F" radius={[6, 6, 0, 0]} name="Avg Health" />
                <Bar dataKey="avg_rul" fill="#CE8457" radius={[6, 6, 0, 0]} name="Avg RUL (mo)" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-6 editorial-surface p-7">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-display text-2xl">Highest Failure-Risk Watchlist</h3>
            <Link to="/app/products" className="text-xs font-mono text-copper-600 hover:underline">All Assets →</Link>
          </div>
          <div className="divide-y divide-[#1B3B2B]/10 dark:divide-white/10">
            {data.high_risk_products.map((p: any) => (
              <Link
                key={p.id}
                to={`/app/products/${p.id}`}
                className="flex items-center justify-between py-2.5 px-2 rounded-xl hover:bg-[#1B3B2B]/5 dark:hover:bg-white/5 transition-colors"
              >
                <div className="min-w-0">
                  <p className="text-sm font-medium truncate">{p.name}</p>
                  <p className="font-mono text-[10px] text-[#5C7365]">{p.product_code} · {p.category}</p>
                </div>
                <div className="flex items-center gap-2.5 shrink-0">
                  <ConditionBadge condition={p.health_score >= 70 ? "GOOD" : p.health_score >= 50 ? "MODERATE" : p.health_score >= 30 ? "POOR" : "CRITICAL"} />
                  <RiskBadge risk={p.risk_level} />
                  <span className="font-mono text-xs font-semibold w-10 text-right">{(p.failure_probability * 100).toFixed(0)}%</span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
