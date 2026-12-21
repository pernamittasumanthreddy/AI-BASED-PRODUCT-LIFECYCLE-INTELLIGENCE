import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowRight, Building2, Leaf, Lock, Shield, UserCheck, Wrench } from "lucide-react";
import { useAuth } from "../app/AuthContext";
import { useToast } from "../app/ToastContext";
import { extractErrorMessage } from "../services/api";
import { BrandMark } from "../components/BrandMark";

const DEMO_ACCOUNTS = [
  { role: "Super Admin", desc: "Global control & ML Studio", email: "admin@lifecycle.local", pw: "LifecycleAdmin!2026", icon: Shield },
  { role: "Org Admin", desc: "Fleet inventory & reports", email: "orgadmin@lifecycle.local", pw: "OrgAdmin!2026", icon: Building2 },
  { role: "Engineer", desc: "Repairs & critical queue", email: "engineer@lifecycle.local", pw: "Engineer!2026", icon: Wrench },
  { role: "Sustainability", desc: "Recovery & carbon impact", email: "sustainability@lifecycle.local", pw: "Sustain!2026", icon: Leaf },
  { role: "Product Owner", desc: "My devices & care advice", email: "owner@lifecycle.local", pw: "Owner!2026", icon: UserCheck },
];

export function LoginPage() {
  const { login } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();
  const [email, setEmail] = useState("admin@lifecycle.local");
  const [password, setPassword] = useState("LifecycleAdmin!2026");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const user = await login(email, password);
      notify(`Welcome back, ${user.full_name}.`, "success");
      navigate("/app/dashboard");
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-12 bg-[#0A1510] text-[#F7F3EC] p-3 md:p-5 gap-4">
      {/* Left Museum Poster Column */}
      <div className="hidden lg:flex lg:col-span-6 relative rounded-[2rem] overflow-hidden flex-col justify-between p-12 border border-[#E4DAC7]/10">
        <img
          src="/assets/hero-sustainability.jpg"
          alt="Refurbishment studio"
          className="absolute inset-0 w-full h-full object-cover opacity-55"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-[#08120D] via-[#0E1E16]/50 to-[#08120D]/60" />

        <div className="relative z-10 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-3">
            <BrandMark light size={36} />
            <span className="font-display text-xl tracking-tight">Lifecycle Studio</span>
          </Link>
          <span className="font-mono text-[10px] uppercase tracking-[0.22em] text-copper-300 px-3 py-1 rounded-full bg-black/40 border border-copper-400/30">
            100% Local AI
          </span>
        </div>

        <div className="relative z-10 max-w-lg">
          <p className="font-mono text-xs uppercase tracking-[0.25em] text-copper-300 mb-3">
            Circular Hardware Intelligence
          </p>
          <h1 className="font-display text-5xl xl:text-6xl leading-[1.04] tracking-tight">
            Where every circuit <span className="copper-gradient-text italic">earns</span> its second life.
          </h1>
          <p className="text-[#C7D3CB] mt-5 text-sm leading-relaxed">
            Pick any of the five operational personas on the right to experience purpose-built
            dashboards, local ML predictions, and full lifecycle custody.
          </p>
        </div>

        <div className="relative z-10 grid grid-cols-3 gap-4 pt-6 border-t border-white/15 font-mono text-xs">
          <div>
            <span className="text-copper-300 block text-lg font-display">96</span>
            <span className="text-[10px] text-[#A8B8AC] uppercase">Live Assets</span>
          </div>
          <div>
            <span className="text-copper-300 block text-lg font-display">5</span>
            <span className="text-[10px] text-[#A8B8AC] uppercase">Local ML Models</span>
          </div>
          <div>
            <span className="text-copper-300 block text-lg font-display">0</span>
            <span className="text-[10px] text-[#A8B8AC] uppercase">External APIs</span>
          </div>
        </div>
      </div>

      {/* Right Interactive Sign-In Column */}
      <div className="lg:col-span-6 rounded-[2rem] bg-[#F5EFE5] text-[#141A16] flex items-center justify-center p-6 sm:p-12">
        <div className="w-full max-w-md space-y-7">
          <div className="flex items-start justify-between">
            <div>
              <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-copper-600 mb-1">
                Workspace Access
              </p>
              <h2 className="font-display text-4xl text-[#11241B]">Sign in</h2>
            </div>
            <Link to="/" className="text-xs font-mono px-3 py-1.5 rounded-full border border-[#1B3B2B]/20 hover:border-copper-500 transition-colors">
              ← Home
            </Link>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="editorial-label">Email Address</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="editorial-input bg-white"
              />
            </div>
            <div>
              <label className="editorial-label">Password</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="editorial-input bg-white"
              />
            </div>
            <button type="submit" disabled={submitting} className="editorial-btn-copper w-full py-3.5 text-sm">
              <Lock className="w-4 h-4" />
              {submitting ? "Authenticating..." : "Enter Workspace"}
              <ArrowRight className="w-4 h-4" />
            </button>
          </form>

          {/* Distinct Role Picker Tiles */}
          <div className="pt-4 border-t border-[#1B3B2B]/15">
            <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-[#5C7365] mb-3">
              Select Role Persona (Instant Autofill)
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              {DEMO_ACCOUNTS.map((acc) => {
                const selected = email === acc.email;
                return (
                  <button
                    key={acc.email}
                    type="button"
                    onClick={() => {
                      setEmail(acc.email);
                      setPassword(acc.pw);
                    }}
                    className={`flex items-center gap-3 p-3 rounded-2xl border text-left transition-all ${
                      selected
                        ? "bg-[#132A1F] text-[#F7F3EC] border-[#132A1F] shadow-md"
                        : "bg-white/80 text-[#132A1F] border-[#1B3B2B]/15 hover:border-copper-500"
                    }`}
                  >
                    <acc.icon className={`w-4 h-4 shrink-0 ${selected ? "text-copper-300" : "text-copper-600"}`} />
                    <div className="min-w-0">
                      <p className="text-xs font-semibold truncate">{acc.role}</p>
                      <p className={`text-[10px] truncate ${selected ? "text-[#A8B8AC]" : "text-[#5C7365]"}`}>
                        {acc.desc}
                      </p>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          <p className="text-xs text-[#5C7365] text-center">
            Product owner without an account?{" "}
            <Link to="/register" className="text-copper-600 font-semibold hover:underline">
              Create owner account
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}

export function RegisterPage() {
  const { register } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    email: "",
    organization_name: "",
    password: "",
    password_confirm: "",
  });
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await register(form);
      notify("Account created successfully.", "success");
      navigate("/app/dashboard");
    } catch (err) {
      notify(extractErrorMessage(err), "error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-6 bg-[#0A1510]">
      <div className="w-full max-w-lg rounded-[2rem] bg-[#F5EFE5] text-[#141A16] p-8 md:p-10 shadow-2xl">
        <div className="flex items-center gap-3 mb-6">
          <BrandMark size={34} />
          <div>
            <h1 className="font-display text-3xl text-[#11241B]">Join Lifecycle Studio</h1>
            <p className="text-xs text-[#5C7365]">Register your owner account to track product health locally.</p>
          </div>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="editorial-label">First Name</label>
              <input className="editorial-input bg-white" required value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Last Name</label>
              <input className="editorial-input bg-white" required value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="editorial-label">Email Address</label>
            <input type="email" className="editorial-input bg-white" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </div>
          <div>
            <label className="editorial-label">Organization (Optional)</label>
            <input className="editorial-input bg-white" value={form.organization_name} onChange={(e) => setForm({ ...form, organization_name: e.target.value })} />
          </div>
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="editorial-label">Password</label>
              <input type="password" minLength={8} className="editorial-input bg-white" required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            </div>
            <div>
              <label className="editorial-label">Confirm Password</label>
              <input type="password" minLength={8} className="editorial-input bg-white" required value={form.password_confirm} onChange={(e) => setForm({ ...form, password_confirm: e.target.value })} />
            </div>
          </div>
          <button type="submit" disabled={submitting} className="editorial-btn-copper w-full py-3.5 mt-2">
            {submitting ? "Creating account..." : "Create Account"}
          </button>
        </form>
        <p className="text-xs text-center text-[#5C7365] mt-6">
          Already have access?{" "}
          <Link to="/login" className="text-copper-600 font-semibold hover:underline">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
