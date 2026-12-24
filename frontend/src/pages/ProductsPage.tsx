import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Download, Plus, Search, Trash2, Upload, Eye, Box } from "lucide-react";
import { api, extractErrorMessage, formatCurrency } from "../services/api";
import { useToast } from "../app/ToastContext";
import { useDebounce } from "../hooks/useDebounce";
import {
  LIFECYCLE_STAGES,
  type Manufacturer,
  type PaginatedResponse,
  type Product,
  type ProductCategory,
} from "../types";
import {
  ConditionBadge,
  EmptyState,
  HealthRing,
  LoadingSkeleton,
  Modal,
  PageHeader,
  RiskBadge,
} from "../components/ui";

export default function ProductsPage() {
  const { notify } = useToast();
  const [items, setItems] = useState<Product[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebounce(search, 280);
  const [categoryFilter, setCategoryFilter] = useState("");
  const [stageFilter, setStageFilter] = useState("");
  const [riskFilter, setRiskFilter] = useState("");

  const [categories, setCategories] = useState<ProductCategory[]>([]);
  const [manufacturers, setManufacturers] = useState<Manufacturer[]>([]);
  const [createOpen, setCreateOpen] = useState(false);
  const [importOpen, setImportOpen] = useState(false);
  const [csvFile, setCsvFile] = useState<File | null>(null);
  const [saving, setSaving] = useState(false);

  const [form, setForm] = useState({
    name: "",
    category: "",
    manufacturer: "",
    model_number: "",
    serial_number: "",
    manufacturing_location: "",
    manufacturing_date: "2024-06-15",
    purchase_date: "2024-08-01",
    warranty_expiry: "2027-08-01",
    purchase_price_usd: "1100",
    estimated_replacement_cost_usd: "1250",
    weight_kg: "1.8",
    usage_intensity: "MODERATE",
    lifecycle_status: "ACTIVE_USAGE",
    notes: "",
  });

  useEffect(() => {
    Promise.all([
      api.get<PaginatedResponse<ProductCategory>>("/catalog/categories/?page_size=50"),
      api.get<PaginatedResponse<Manufacturer>>("/catalog/manufacturers/?page_size=50"),
    ]).then(([cRes, mRes]) => {
      setCategories(cRes.data.results);
      setManufacturers(mRes.data.results);
      if (cRes.data.results.length && !form.category) {
        setForm((prev) => ({ ...prev, category: cRes.data.results[0].id }));
      }
      if (mRes.data.results.length && !form.manufacturer) {
        setForm((prev) => ({ ...prev, manufacturer: mRes.data.results[0].id }));
      }
    });
  }, []);

  const fetchProducts = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, string | number> = { page, page_size: 14 };
      if (debouncedSearch.trim()) params.search = debouncedSearch.trim();
      if (categoryFilter) params.category = categoryFilter;
      if (stageFilter) params.lifecycle_status = stageFilter;
      if (riskFilter) params.failure_risk_level = riskFilter;
      const res = await api.get<PaginatedResponse<Product>>("/products/items/", { params });
      setItems(res.data.results);
      setTotal(res.data.count);
      setTotalPages(res.data.total_pages);
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setLoading(false);
    }
  }, [page, debouncedSearch, categoryFilter, stageFilter, riskFilter, notify]);

  useEffect(() => {
    fetchProducts();
  }, [fetchProducts]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.post("/products/items/", form);
      notify("Product registered and evaluated by local ML models.", "success");
      setCreateOpen(false);
      setForm((prev) => ({ ...prev, name: "", model_number: "", serial_number: "", notes: "" }));
      fetchProducts();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (product: Product) => {
    if (!window.confirm(`Archive product ${product.product_code} (${product.name})?`)) return;
    try {
      await api.delete(`/products/items/${product.id}/`);
      notify(`${product.product_code} archived safely.`, "info");
      fetchProducts();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  const handleExportCsv = async () => {
    try {
      const res = await api.get("/products/items/export_csv/", { responseType: "blob" });
      const url = URL.createObjectURL(res.data);
      const a = document.createElement("a");
      a.href = url;
      a.download = "products_lifecycle_export.csv";
      a.click();
      URL.revokeObjectURL(url);
      notify("CSV export downloaded.", "success");
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    }
  };

  const handleImportCsv = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!csvFile) return;
    const fd = new FormData();
    fd.append("file", csvFile);
    setSaving(true);
    try {
      const res = await api.post("/products/items/import_csv/", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      notify(`Imported ${res.data.created} products (${res.data.errors?.length || 0} skipped).`, "success");
      setImportOpen(false);
      setCsvFile(null);
      fetchProducts();
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <PageHeader
        eyebrow="Module 01 · Product Registry"
        title="Product Inventory & Passports"
        description={`${total} serialized assets tracked with QR identifiers, origin metadata, health scores, and ML-predicted remaining lifespan.`}
        actions={
          <>
            <button onClick={() => setImportOpen(true)} className="editorial-btn-outline">
              <Upload className="w-4 h-4" /> Import CSV
            </button>
            <button onClick={handleExportCsv} className="editorial-btn-outline">
              <Download className="w-4 h-4" /> Export CSV
            </button>
            <button onClick={() => setCreateOpen(true)} className="editorial-btn-primary">
              <Plus className="w-4 h-4" /> Register Product
            </button>
          </>
        }
      />

      {/* Filter Bar */}
      <div className="editorial-surface p-4 mb-6 grid sm:grid-cols-2 lg:grid-cols-5 gap-3">
        <div className="lg:col-span-2 relative">
          <Search className="w-4 h-4 text-sage-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
            placeholder="Search name, serial, model, code..."
            className="editorial-input pl-10"
          />
        </div>
        <select value={categoryFilter} onChange={(e) => { setCategoryFilter(e.target.value); setPage(1); }} className="editorial-input">
          <option value="">All Categories</option>
          {categories.map((c) => (
            <option key={c.id} value={c.id}>{c.name}</option>
          ))}
        </select>
        <select value={stageFilter} onChange={(e) => { setStageFilter(e.target.value); setPage(1); }} className="editorial-input">
          <option value="">All Lifecycle Stages</option>
          {LIFECYCLE_STAGES.map((s) => (
            <option key={s.key} value={s.key}>{s.label}</option>
          ))}
        </select>
        <select value={riskFilter} onChange={(e) => { setRiskFilter(e.target.value); setPage(1); }} className="editorial-input">
          <option value="">All Risk Levels</option>
          {["LOW", "MEDIUM", "HIGH", "CRITICAL"].map((r) => (
            <option key={r} value={r}>{r} Risk</option>
          ))}
        </select>
      </div>

      {loading ? (
        <LoadingSkeleton rows={7} />
      ) : items.length === 0 ? (
        <EmptyState
          icon={<Box className="w-6 h-6" />}
          title="No matching products found"
          description="Try clearing your filters or register a new serialized product."
          action={<button onClick={() => setCreateOpen(true)} className="editorial-btn-primary">Register Product</button>}
        />
      ) : (
        <div className="editorial-surface overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-ivory-200/60 dark:bg-charcoal-800/80 text-[11px] font-mono uppercase tracking-wider text-sage-500 dark:text-sage-300">
                <tr>
                  <th className="text-left px-4 py-3">Product</th>
                  <th className="text-left px-4 py-3">Category / Origin</th>
                  <th className="text-left px-4 py-3">Stage</th>
                  <th className="text-center px-4 py-3">Health</th>
                  <th className="text-right px-4 py-3">RUL</th>
                  <th className="text-left px-4 py-3">Failure Risk</th>
                  <th className="text-right px-4 py-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-beige-200/70 dark:divide-charcoal-800">
                {items.map((p) => (
                  <tr key={p.id} className="hover:bg-ivory-200/35 dark:hover:bg-charcoal-800/40 transition-colors">
                    <td className="px-4 py-3">
                      <Link to={`/app/products/${p.id}`} className="font-medium text-forest-900 dark:text-ivory-50 hover:text-copper-600">
                        {p.name}
                      </Link>
                      <p className="font-mono text-[10px] text-sage-500">{p.product_code} · SN: {p.serial_number}</p>
                    </td>
                    <td className="px-4 py-3">
                      <p className="text-xs font-medium">{p.category_name}</p>
                      <p className="text-[11px] text-sage-500">{p.manufacturer_name}</p>
                    </td>
                    <td className="px-4 py-3">
                      <span className="text-xs">{p.lifecycle_status_display}</span>
                      {p.is_refurbished && (
                        <span className="ml-2 editorial-badge bg-forest-100 text-forest-800 text-[10px]">Refurb</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-center">
                      <div className="inline-flex items-center gap-2">
                        <HealthRing score={Number(p.current_health_score)} size={38} />
                        <ConditionBadge condition={p.current_condition} />
                      </div>
                    </td>
                    <td className="px-4 py-3 text-right font-mono text-xs whitespace-nowrap">
                      {p.remaining_useful_life_months} mo
                      <p className="text-[10px] text-sage-500">Est. {formatCurrency(p.estimated_replacement_cost_usd)}</p>
                    </td>
                    <td className="px-4 py-3">
                      <RiskBadge risk={p.failure_risk_level} />
                      <p className="font-mono text-[10px] text-sage-500 mt-0.5">
                        {(Number(p.failure_probability) * 100).toFixed(0)}% prob.
                      </p>
                    </td>
                    <td className="px-4 py-3 text-right whitespace-nowrap">
                      <Link
                        to={`/app/products/${p.id}`}
                        className="inline-flex p-2 rounded-lg hover:bg-forest-50 dark:hover:bg-forest-900/50 text-forest-700 dark:text-sage-200"
                        title="Open Product Profile"
                      >
                        <Eye className="w-4 h-4" />
                      </Link>
                      <button
                        onClick={() => handleDelete(p)}
                        className="inline-flex p-2 rounded-lg hover:bg-copper-100 dark:hover:bg-copper-700/30 text-copper-600"
                        title="Archive Product"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="px-4 py-3 border-t border-beige-200 dark:border-charcoal-800 flex items-center justify-between text-xs">
            <span className="font-mono text-sage-500">Page {page} of {totalPages} · {total} records</span>
            <div className="flex gap-2">
              <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="editorial-btn-outline py-1 px-3 text-xs disabled:opacity-40">
                Previous
              </button>
              <button disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)} className="editorial-btn-outline py-1 px-3 text-xs disabled:opacity-40">
                Next
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Register Product Modal */}
      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="Register Serialized Product" subtitle="Automatically creates assembly event, ownership record, QR label, and initial ML forecast.">
        <form onSubmit={handleCreate} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="editorial-label">Product Name</label>
              <input className="editorial-input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="TerraBook Pro 14" />
            </div>
            <div>
              <label className="editorial-label">Category</label>
              <select className="editorial-input" required value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <div>
              <label className="editorial-label">Manufacturer</label>
              <select className="editorial-input" required value={form.manufacturer} onChange={(e) => setForm({ ...form, manufacturer: e.target.value })}>
                {manufacturers.map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
              </select>
            </div>
            <div>
              <label className="editorial-label">Model Number</label>
              <input className="editorial-input" required value={form.model_number} onChange={(e) => setForm({ ...form, model_number: e.target.value })} placeholder="TB-14-2025" />
            </div>
            <div>
              <label className="editorial-label">Serial Number (Unique)</label>
              <input className="editorial-input font-mono" required value={form.serial_number} onChange={(e) => setForm({ ...form, serial_number: e.target.value })} placeholder="SN-LPT-2026-9901" />
            </div>
            <div>
              <label className="editorial-label">Manufacturing Location</label>
              <input className="editorial-input" value={form.manufacturing_location} onChange={(e) => setForm({ ...form, manufacturing_location: e.target.value })} placeholder="Gothenburg, Sweden" />
            </div>
            <div>
              <label className="editorial-label">Manufacturing Date</label>
              <input type="date" className="editorial-input" required value={form.manufacturing_date} onChange={(e) => setForm({ ...form, manufacturing_date: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Purchase Date</label>
              <input type="date" className="editorial-input" value={form.purchase_date} onChange={(e) => setForm({ ...form, purchase_date: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Purchase Price (USD)</label>
              <input type="number" step="0.01" className="editorial-input" value={form.purchase_price_usd} onChange={(e) => setForm({ ...form, purchase_price_usd: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Usage Intensity</label>
              <select className="editorial-input" value={form.usage_intensity} onChange={(e) => setForm({ ...form, usage_intensity: e.target.value })}>
                <option value="LIGHT">Light</option>
                <option value="MODERATE">Moderate</option>
                <option value="HEAVY">Heavy</option>
                <option value="CONTINUOUS">Continuous / Industrial</option>
              </select>
            </div>
          </div>
          <div>
            <label className="editorial-label">Notes</label>
            <textarea rows={2} className="editorial-input" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="editorial-btn-outline">Cancel</button>
            <button type="submit" disabled={saving} className="editorial-btn-primary">
              {saving ? "Registering..." : "Register & Evaluate"}
            </button>
          </div>
        </form>
      </Modal>

      {/* Bulk CSV Import Modal */}
      <Modal open={importOpen} onClose={() => setImportOpen(false)} title="Bulk Import Products via CSV" subtitle="Columns: name, serial_number, category, manufacturer, model_number, manufacturing_date, purchase_date, purchase_price_usd">
        <form onSubmit={handleImportCsv} className="space-y-4">
          <input
            type="file"
            accept=".csv"
            required
            onChange={(e) => setCsvFile(e.target.files?.[0] || null)}
            className="editorial-input"
          />
          <div className="flex justify-end gap-3">
            <button type="button" onClick={() => setImportOpen(false)} className="editorial-btn-outline">Cancel</button>
            <button type="submit" disabled={saving || !csvFile} className="editorial-btn-primary">
              {saving ? "Importing..." : "Upload & Import"}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
