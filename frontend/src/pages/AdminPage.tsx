import React, { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { api, extractErrorMessage } from "../services/api";
import { useAuth } from "../app/AuthContext";
import { useToast } from "../app/ToastContext";
import type { Organization, PaginatedResponse, ProductCategory, User } from "../types";
import { LoadingSkeleton, Modal, PageHeader } from "../components/ui";

export default function AdminPage() {
  const { user } = useAuth();
  const { notify } = useToast();
  const [tab, setTab] = useState<"categories" | "users" | "orgs" | "audit">("categories");
  const [categories, setCategories] = useState<ProductCategory[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [orgs, setOrgs] = useState<Organization[]>([]);
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [catModal, setCatModal] = useState(false);

  const [catForm, setCatForm] = useState({
    name: "",
    slug: "",
    code: "",
    expected_lifespan_months: "60",
    avg_replacement_cost: "750",
    avg_embodied_co2_kg: "180",
    supports_battery_health: false,
  });

  const load = async () => {
    setLoading(true);
    try {
      const [cRes, uRes, oRes, lRes] = await Promise.all([
        api.get<PaginatedResponse<ProductCategory>>("/catalog/categories/?page_size=50"),
        api.get<PaginatedResponse<User>>("/auth/users/?page_size=50"),
        api.get<PaginatedResponse<Organization>>("/auth/organizations/?page_size=30"),
        api.get<PaginatedResponse<any>>("/audit/logs/?page_size=50"),
      ]);
      setCategories(cRes.data.results);
      setUsers(uRes.data.results);
      setOrgs(oRes.data.results);
      setLogs(lRes.data.results);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleAddCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/catalog/categories/", {
        ...catForm,
        slug: catForm.slug || catForm.name.toLowerCase().replace(/\s+/g, "-"),
        code: catForm.code.toUpperCase(),
      });
      notify("Product category added dynamically.", "success");
      setCatModal(false);
      setCatForm({ name: "", slug: "", code: "", expected_lifespan_months: "60", avg_replacement_cost: "750", avg_embodied_co2_kg: "180", supports_battery_health: false });
      load();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="System Governance"
        title="Administration & Audit Trail"
        description="Dynamically introduce new product categories, manage organizations and role assignments, and inspect immutable audit logs."
        actions={
          <button onClick={() => setCatModal(true)} className="editorial-btn-primary">
            <Plus className="w-4 h-4" /> Add Product Category
          </button>
        }
      />

      <div className="flex flex-wrap gap-2">
        {[
          { k: "categories", l: `Categories (${categories.length})` },
          { k: "users", l: `Users (${users.length})` },
          { k: "orgs", l: `Organizations (${orgs.length})` },
          { k: "audit", l: `Audit Trail (${logs.length})` },
        ].map((t) => (
          <button
            key={t.k}
            onClick={() => setTab(t.k as any)}
            className={`px-4 py-2 rounded-full text-xs font-medium ${tab === t.k ? "bg-forest-700 text-ivory-50" : "editorial-surface"}`}
          >
            {t.l}
          </button>
        ))}
      </div>

      {loading ? (
        <LoadingSkeleton rows={6} />
      ) : (
        <div className="editorial-surface overflow-x-auto">
          {tab === "categories" && (
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
                <tr>
                  <th className="text-left px-4 py-3">Category</th>
                  <th className="text-left px-4 py-3">Code</th>
                  <th className="text-right px-4 py-3">Expected Life</th>
                  <th className="text-right px-4 py-3">Embodied CO₂e</th>
                  <th className="text-right px-4 py-3">Products</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {categories.map((c) => (
                  <tr key={c.id}>
                    <td className="px-4 py-3 font-medium">{c.name}</td>
                    <td className="px-4 py-3 font-mono text-xs text-copper-600">{c.code}</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{c.expected_lifespan_months} mo</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{c.avg_embodied_co2_kg} kg</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{c.product_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {tab === "users" && (
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
                <tr>
                  <th className="text-left px-4 py-3">Name / Email</th>
                  <th className="text-left px-4 py-3">Role</th>
                  <th className="text-left px-4 py-3">Organization</th>
                  <th className="text-left px-4 py-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {users.map((u) => (
                  <tr key={u.id}>
                    <td className="px-4 py-3">
                      <p className="font-medium">{u.full_name}</p>
                      <p className="font-mono text-[10px] text-sage-500">{u.email}</p>
                    </td>
                    <td className="px-4 py-3"><span className="editorial-badge bg-forest-50 text-forest-800">{u.role_display}</span></td>
                    <td className="px-4 py-3 text-xs">{u.organization_name || "Global"}</td>
                    <td className="px-4 py-3 text-xs">{u.is_active ? "Active" : "Disabled"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {tab === "orgs" && (
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
                <tr>
                  <th className="text-left px-4 py-3">Organization</th>
                  <th className="text-left px-4 py-3">Industry / Region</th>
                  <th className="text-right px-4 py-3">Target</th>
                  <th className="text-right px-4 py-3">Members</th>
                  <th className="text-right px-4 py-3">Products</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {orgs.map((o) => (
                  <tr key={o.id}>
                    <td className="px-4 py-3 font-medium">{o.name}</td>
                    <td className="px-4 py-3 text-xs">{o.industry} · {o.city}, {o.country}</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{o.sustainability_target_pct}%</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{o.member_count}</td>
                    <td className="px-4 py-3 text-right font-mono text-xs">{o.product_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {tab === "audit" && (
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800 text-[11px] font-mono uppercase text-sage-500">
                <tr>
                  <th className="text-left px-4 py-3">Action</th>
                  <th className="text-left px-4 py-3">Actor</th>
                  <th className="text-left px-4 py-3">Summary</th>
                  <th className="text-left px-4 py-3">Timestamp</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {logs.map((l) => (
                  <tr key={l.id}>
                    <td className="px-4 py-2.5 font-mono text-xs text-copper-600">{l.action}</td>
                    <td className="px-4 py-2.5 text-xs">{l.actor_email || "System"}</td>
                    <td className="px-4 py-2.5 text-xs">{l.summary}</td>
                    <td className="px-4 py-2.5 font-mono text-[10px] text-sage-500">{new Date(l.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      <Modal open={catModal} onClose={() => setCatModal(false)} title="Create Dynamic Product Category" subtitle={user?.role === "SUPER_ADMIN" || user?.role === "ORG_ADMIN" ? "Immediately available for registration, analytics, and reports." : ""}>
        <form onSubmit={handleAddCategory} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="editorial-label">Category Name</label>
              <input className="editorial-input" required value={catForm.name} onChange={(e) => setCatForm({ ...catForm, name: e.target.value })} placeholder="Solar Inverters" />
            </div>
            <div>
              <label className="editorial-label">Short Code</label>
              <input className="editorial-input font-mono" required maxLength={6} value={catForm.code} onChange={(e) => setCatForm({ ...catForm, code: e.target.value })} placeholder="SOL" />
            </div>
            <div>
              <label className="editorial-label">Expected Lifespan (mo)</label>
              <input type="number" className="editorial-input" value={catForm.expected_lifespan_months} onChange={(e) => setCatForm({ ...catForm, expected_lifespan_months: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Avg Replacement Cost (USD)</label>
              <input type="number" className="editorial-input" value={catForm.avg_replacement_cost} onChange={(e) => setCatForm({ ...catForm, avg_replacement_cost: e.target.value })} />
            </div>
          </div>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={catForm.supports_battery_health} onChange={(e) => setCatForm({ ...catForm, supports_battery_health: e.target.checked })} className="accent-copper-500" />
            Supports Battery Health Tracking
          </label>
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setCatModal(false)} className="editorial-btn-outline">Cancel</button>
            <button type="submit" className="editorial-btn-primary">Create Category</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
