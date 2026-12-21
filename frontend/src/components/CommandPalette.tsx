import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ArrowRight,
  Box,
  Cpu,
  FileText,
  GitBranch,
  Layers,
  LayoutDashboard,
  Leaf,
  Recycle,
  Scale,
  Search,
  Settings,
  Wrench,
  X,
} from "lucide-react";
import { api } from "../services/api";
import type { PaginatedResponse, Product } from "../types";

const QUICK_ROUTES = [
  { to: "/app/dashboard", label: "Dashboard Overview", group: "Navigate", icon: LayoutDashboard },
  { to: "/app/products", label: "Product Registry", group: "Navigate", icon: Box },
  { to: "/app/lifecycle", label: "13-Stage Lifecycle Ledger", group: "Navigate", icon: GitBranch },
  { to: "/app/components", label: "Components & Materials", group: "Navigate", icon: Layers },
  { to: "/app/maintenance", label: "Maintenance & Repairs", group: "Navigate", icon: Wrench },
  { to: "/app/intelligence", label: "ML Studio & Risk Simulator", group: "Navigate", icon: Cpu },
  { to: "/app/recommendations", label: "Repair vs Replace Advisor", group: "Navigate", icon: Scale },
  { to: "/app/circularity", label: "Refurbish & Recycle", group: "Navigate", icon: Recycle },
  { to: "/app/sustainability", label: "Sustainability Analytics", group: "Navigate", icon: Leaf },
  { to: "/app/reports", label: "Analytics & PDF Reports", group: "Navigate", icon: FileText },
  { to: "/app/admin", label: "Administration & Audit", group: "Navigate", icon: Settings },
];

export function CommandPalette({ open, onClose }: { open: boolean; onClose: () => void }) {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [products, setProducts] = useState<Product[]>([]);

  useEffect(() => {
    if (!open) {
      setQuery("");
      return;
    }
    const timer = setTimeout(() => {
      if (query.trim().length >= 2) {
        api
          .get<PaginatedResponse<Product>>("/products/items/", { params: { search: query.trim(), page_size: 5 } })
          .then((r) => setProducts(r.data.results))
          .catch(() => setProducts([]));
      } else {
        setProducts([]);
      }
    }, 180);
    return () => clearTimeout(timer);
  }, [query, open]);

  if (!open) return null;

  const filteredRoutes = QUICK_ROUTES.filter((r) =>
    r.label.toLowerCase().includes(query.trim().toLowerCase())
  );

  const go = (path: string) => {
    onClose();
    navigate(path);
  };

  return (
    <div
      className="fixed inset-0 z-[90] flex items-start justify-center pt-[12vh] px-4 bg-[#070E0B]/70 backdrop-blur-md"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="w-full max-w-xl obsidian-panel overflow-hidden shadow-2xl">
        <div className="flex items-center gap-3 px-5 py-4 border-b border-[#E4DAC7]/10">
          <Search className="w-4 h-4 text-copper-300 shrink-0" />
          <input
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Jump to any module, or search products by name / serial..."
            className="flex-1 bg-transparent text-sm text-[#F7F3EC] placeholder:text-[#7A9183] focus:outline-none"
          />
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-white/10 text-[#A8B8AC]"
            aria-label="Close command palette"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="max-h-[55vh] overflow-y-auto p-3 space-y-4">
          {products.length > 0 && (
            <div>
              <p className="px-3 pb-1.5 font-mono text-[10px] uppercase tracking-[0.2em] text-copper-300">
                Matching Products
              </p>
              {products.map((p) => (
                <button
                  key={p.id}
                  onClick={() => go(`/app/products/${p.id}`)}
                  className="w-full flex items-center justify-between px-3 py-2.5 rounded-xl hover:bg-white/10 text-left transition-colors"
                >
                  <div>
                    <p className="text-sm font-medium text-[#F7F3EC]">{p.name}</p>
                    <p className="font-mono text-[10px] text-[#A8B8AC]">
                      {p.product_code} · {p.serial_number} · Health {p.current_health_score}
                    </p>
                  </div>
                  <ArrowRight className="w-4 h-4 text-copper-300" />
                </button>
              ))}
            </div>
          )}

          <div>
            <p className="px-3 pb-1.5 font-mono text-[10px] uppercase tracking-[0.2em] text-[#7A9183]">
              Quick Navigation
            </p>
            {filteredRoutes.map((r) => (
              <button
                key={r.to}
                onClick={() => go(r.to)}
                className="w-full flex items-center justify-between px-3 py-2.5 rounded-xl hover:bg-white/10 text-left transition-colors group"
              >
                <span className="flex items-center gap-3 text-sm text-[#E4DAC7] group-hover:text-white">
                  <r.icon className="w-4 h-4 text-copper-300" />
                  {r.label}
                </span>
                <ArrowRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 text-copper-300 transition-opacity" />
              </button>
            ))}
          </div>
        </div>
        <div className="px-5 py-2.5 border-t border-[#E4DAC7]/10 flex items-center justify-between text-[10px] font-mono text-[#7A9183]">
          <span>Local Offline Search · Zero External APIs</span>
          <span>ESC to close</span>
        </div>
      </div>
    </div>
  );
}
