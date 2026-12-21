import React, { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  Bell,
  Box,
  Command,
  Cpu,
  FileText,
  GitBranch,
  Layers,
  LayoutDashboard,
  Leaf,
  LogOut,
  Menu,
  Moon,
  Recycle,
  Scale,
  Settings,
  Sun,
  Wrench,
  X,
} from "lucide-react";
import { useAuth } from "../app/AuthContext";
import { useTheme } from "../app/ThemeContext";
import { BrandMark } from "../components/BrandMark";
import { CommandPalette } from "../components/CommandPalette";
import { api } from "../services/api";

export default function AppLayout() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [unread, setUnread] = useState(0);

  useEffect(() => {
    if (user) {
      api
        .get("/audit/notifications/unread_count/")
        .then((r) => setUnread(r.data.unread || 0))
        .catch(() => {});
    }
  }, [user, location.pathname]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPaletteOpen((p) => !p);
      } else if (e.key === "Escape") {
        setPaletteOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const role = user?.role;
  const navItems = [
    { to: "/app/dashboard", label: "Overview", icon: LayoutDashboard, show: true },
    { to: "/app/products", label: "Products", icon: Box, show: true },
    { to: "/app/lifecycle", label: "Ledger", icon: GitBranch, show: true },
    { to: "/app/components", label: "Materials", icon: Layers, show: role !== "CUSTOMER" },
    { to: "/app/maintenance", label: "Service", icon: Wrench, show: role !== "SUSTAINABILITY_MANAGER" },
    { to: "/app/intelligence", label: "ML Studio", icon: Cpu, show: true },
    { to: "/app/recommendations", label: "Advisor", icon: Scale, show: true },
    { to: "/app/circularity", label: "Recovery", icon: Recycle, show: role !== "CUSTOMER" },
    { to: "/app/sustainability", label: "Impact", icon: Leaf, show: true },
    { to: "/app/reports", label: "Reports", icon: FileText, show: role !== "CUSTOMER" },
    { to: "/app/admin", label: "Admin", icon: Settings, show: role === "SUPER_ADMIN" || role === "ORG_ADMIN" },
  ].filter((i) => i.show);

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <div className="min-h-screen bg-[#F3EDE2] dark:bg-[#0B120F] flex flex-col">
      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />

      {/* Top Floating Architectural Header */}
      <header className="sticky top-0 z-30 px-4 md:px-6 pt-3 pb-2 pointer-events-none">
        <div className="pointer-events-auto max-w-[1560px] mx-auto flex items-center justify-between gap-3 px-4 md:px-5 py-2.5 rounded-full bg-[#FCF9F4]/90 dark:bg-[#101A15]/90 backdrop-blur-xl border border-[#1B3B2B]/15 dark:border-[#E4DAC7]/15 shadow-[0_12px_36px_-18px_rgba(10,21,16,0.35)]">
          <div className="flex items-center gap-3 shrink-0">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-full hover:bg-[#1B3B2B]/10 dark:hover:bg-white/10"
              aria-label="Open menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <Link to="/" className="flex items-center gap-2.5 group">
              <BrandMark light={theme === "dark"} size={30} />
              <div className="hidden sm:block leading-none">
                <span className="font-display text-base text-[#132A1F] dark:text-[#F7F3EC] tracking-tight block">
                  Lifecycle
                </span>
                <span className="font-mono text-[8.5px] uppercase tracking-[0.22em] text-copper-600 dark:text-copper-300">
                  Studio · Local AI
                </span>
              </div>
            </Link>
          </div>

          {/* Center Search / Command Palette Trigger */}
          <button
            onClick={() => setPaletteOpen(true)}
            className="hidden md:flex items-center justify-between gap-6 w-full max-w-sm px-4 py-2 rounded-full bg-[#EFE9DD]/90 dark:bg-[#0A130F] border border-[#1B3B2B]/10 dark:border-[#E4DAC7]/10 text-xs text-[#5C7365] dark:text-[#A8B8AC] hover:border-copper-500/50 transition-colors"
          >
            <span className="flex items-center gap-2 truncate">
              <Command className="w-3.5 h-3.5 text-copper-500" />
              Search products, serials, modules...
            </span>
            <kbd className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-white/80 dark:bg-[#16241D] text-[#132A1F] dark:text-[#E4DAC7] border border-[#1B3B2B]/10">
              Ctrl+K
            </kbd>
          </button>

          {/* Right Action Cluster */}
          <div className="flex items-center gap-2 shrink-0">
            <span className="hidden xl:inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#132A1F]/5 dark:bg-[#1A2D24] font-mono text-[10px] uppercase tracking-wider text-[#1B3B2B] dark:text-[#A8B8AC]">
              <span className="relative flex h-2 w-2">
                <span className="animate-pulse-ring absolute inline-flex h-full w-full rounded-full bg-[#2D5F46]" />
                <span className="relative inline-flex rounded-full h-2 w-2 bg-[#2D5F46]" />
              </span>
              Offline Engine
            </span>

            <Link
              to="/app/notifications"
              className="relative p-2 rounded-full hover:bg-[#1B3B2B]/10 dark:hover:bg-white/10 transition-colors"
              aria-label="Notifications"
            >
              <Bell className="w-4 h-4" />
              {unread > 0 && (
                <span className="absolute top-0.5 right-0.5 w-4 h-4 rounded-full bg-copper-500 text-white text-[9px] font-mono flex items-center justify-center">
                  {unread > 9 ? "9+" : unread}
                </span>
              )}
            </Link>

            <button
              onClick={toggleTheme}
              className="p-2 rounded-full hover:bg-[#1B3B2B]/10 dark:hover:bg-white/10 transition-colors"
              aria-label="Toggle theme"
            >
              {theme === "dark" ? <Sun className="w-4 h-4 text-copper-300" /> : <Moon className="w-4 h-4" />}
            </button>

            <div className="hidden sm:flex items-center gap-2.5 pl-2 ml-1 border-l border-[#1B3B2B]/15 dark:border-[#E4DAC7]/15">
              <div className="text-right leading-tight">
                <p className="text-xs font-semibold text-[#132A1F] dark:text-[#F7F3EC]">{user?.first_name}</p>
                <p className="font-mono text-[9px] uppercase tracking-wider text-copper-600 dark:text-copper-300">
                  {user?.role?.replace(/_/g, " ")}
                </p>
              </div>
              <button
                onClick={handleLogout}
                title="Sign out"
                className="w-8 h-8 rounded-full bg-[#132A1F] text-[#F7F3EC] dark:bg-copper-500 flex items-center justify-center hover:scale-105 transition-transform"
              >
                <LogOut className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content with Floating Obsidian Side Rail (Desktop) */}
      <div className="flex-1 flex max-w-[1560px] w-full mx-auto px-4 md:px-6 pt-3 pb-12 gap-5">
        {/* Detached Floating Obsidian Navigation Rail */}
        <aside className="hidden lg:flex flex-col sticky top-24 h-[calc(100vh-7.5rem)] w-[78px] hover:w-[216px] transition-[width] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] obsidian-panel overflow-hidden group/rail shrink-0 py-4 z-20">
          <nav className="flex-1 flex flex-col gap-1 px-3 overflow-y-auto overflow-x-hidden">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `flex items-center gap-3.5 px-3 py-2.5 rounded-2xl text-sm whitespace-nowrap transition-all duration-200 ${
                    isActive
                      ? "bg-gradient-to-r from-[#CE8457] to-[#A45D33] text-white shadow-[0_8px_20px_-6px_rgba(206,132,87,0.65)] font-medium"
                      : "text-[#A8B8AC] hover:text-white hover:bg-white/10"
                  }`
                }
              >
                <item.icon className="w-[18px] h-[18px] shrink-0" />
                <span className="opacity-0 group-hover/rail:opacity-100 transition-opacity duration-200">
                  {item.label}
                </span>
              </NavLink>
            ))}
          </nav>

          <div className="px-3 pt-3 border-t border-[#E4DAC7]/10">
            <Link
              to="/"
              className="flex items-center gap-3.5 px-3 py-2 rounded-2xl text-xs text-[#A8B8AC] hover:text-copper-300 hover:bg-white/5 whitespace-nowrap transition-colors"
            >
              <span className="w-[18px] text-center font-mono text-sm shrink-0">↗</span>
              <span className="opacity-0 group-hover/rail:opacity-100 transition-opacity duration-200">
                Showcase Site
              </span>
            </Link>
          </div>
        </aside>

        {/* Workspace Canvas */}
        <main className="flex-1 min-w-0 pt-2">
          <Outlet />
        </main>
      </div>

      {/* Mobile Slide-Over Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-[#070E0B]/70 backdrop-blur-sm" onClick={() => setMobileOpen(false)} />
          <div className="relative w-72 h-full obsidian-panel rounded-none rounded-r-3xl p-5 flex flex-col z-10">
            <div className="flex items-center justify-between pb-4 border-b border-white/10">
              <div className="flex items-center gap-2.5">
                <BrandMark light size={30} />
                <span className="font-display text-lg text-white">Lifecycle</span>
              </div>
              <button onClick={() => setMobileOpen(false)} className="p-1 text-[#A8B8AC]">
                <X className="w-5 h-5" />
              </button>
            </div>
            <nav className="flex-1 py-4 space-y-1 overflow-y-auto">
              {navItems.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-4 py-2.5 rounded-2xl text-sm ${
                      isActive ? "bg-copper-500 text-white font-medium" : "text-[#A8B8AC] hover:bg-white/10"
                    }`
                  }
                >
                  <item.icon className="w-4 h-4" /> {item.label}
                </NavLink>
              ))}
            </nav>
            <button onClick={handleLogout} className="w-full py-2.5 rounded-2xl bg-white/10 text-sm text-white flex items-center justify-center gap-2">
              <LogOut className="w-4 h-4" /> Sign Out
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
