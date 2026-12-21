import React from "react";
import { X } from "lucide-react";

export function ConditionBadge({ condition }: { condition: string }) {
  const styles: Record<string, string> = {
    EXCELLENT: "bg-[#132A1F] text-[#E6ECE8] dark:bg-[#2D5F46]/60 dark:text-[#F4EFE6]",
    GOOD: "bg-[#DCE8E0] text-[#142B20] dark:bg-[#234C37]/50 dark:text-[#E6ECE8]",
    MODERATE: "bg-[#EFE3CE] text-[#5C4426] dark:bg-[#7A5E35]/40 dark:text-[#F2E5CF]",
    POOR: "bg-[#F6DEC9] text-[#8A4420] dark:bg-[#995731]/40 dark:text-[#F8D9BE]",
    CRITICAL: "bg-[#FADCD9] text-[#8A2018] dark:bg-[#8A2018]/50 dark:text-[#FFD6D2]",
  };
  return <span className={`editorial-badge ${styles[condition] || styles.MODERATE}`}>{condition}</span>;
}

export function RiskBadge({ risk }: { risk: string }) {
  const styles: Record<string, string> = {
    LOW: "bg-[#E7F0EA] text-[#1B3B2B] border border-[#1B3B2B]/15 dark:bg-[#12261C] dark:text-[#A8D5B8] dark:border-[#2D5F46]",
    MEDIUM: "bg-[#F4ECDE] text-[#5C4426] border border-[#C4B39A]/50 dark:bg-[#262018] dark:text-[#E6D5B8] dark:border-[#7A6340]",
    HIGH: "bg-[#FBE8DA] text-[#9A4D22] border border-[#CE8457]/45 dark:bg-[#331E12] dark:text-[#F2B38A] dark:border-[#B86F43]",
    CRITICAL: "bg-[#FCE2E0] text-[#91221A] border border-[#C94D43]/45 dark:bg-[#361311] dark:text-[#FFA8A1] dark:border-[#A63A32]",
  };
  return (
    <span className={`editorial-badge ${styles[risk] || styles.MEDIUM}`}>
      <span
        className={`w-1.5 h-1.5 rounded-full ${
          risk === "LOW"
            ? "bg-[#2D5F46]"
            : risk === "MEDIUM"
            ? "bg-[#B89056]"
            : risk === "HIGH"
            ? "bg-[#CE8457]"
            : "bg-[#C93B31]"
        }`}
      />
      {risk}
    </span>
  );
}

export function HealthRing({ score, size = 64 }: { score: number; size?: number }) {
  const clamped = Math.max(0, Math.min(100, Number(score) || 0));
  const stroke = Math.max(5, Math.round(size * 0.095));
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ - (clamped / 100) * circ;
  const color = clamped >= 75 ? "#2D5F46" : clamped >= 50 ? "#CE8457" : "#C94A3F";

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke="currentColor"
          className="text-[#1B3B2B]/10 dark:text-[#E4DAC7]/15"
          strokeWidth={stroke}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          style={{ transition: "stroke-dashoffset 0.8s cubic-bezier(0.22,1,0.36,1)" }}
        />
      </svg>
      <span className="absolute font-mono font-bold text-xs text-[#132A1F] dark:text-[#F4EFE6]">
        {Math.round(clamped)}
      </span>
    </div>
  );
}

export function Modal({
  open,
  onClose,
  title,
  subtitle,
  children,
  maxWidth = "max-w-2xl",
}: {
  open: boolean;
  onClose: () => void;
  title: string;
  subtitle?: string;
  children: React.ReactNode;
  maxWidth?: string;
}) {
  if (!open) return null;
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#070E0B]/70 backdrop-blur-md"
      role="dialog"
      aria-modal="true"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className={`w-full ${maxWidth} max-h-[90vh] overflow-y-auto editorial-surface spotlight-border shadow-2xl`}>
        <div className="sticky top-0 z-10 flex items-start justify-between px-6 py-5 bg-[#FBF8F2]/95 dark:bg-[#111A16]/95 backdrop-blur border-b border-[#1B3B2B]/10 dark:border-[#E4DAC7]/10">
          <div>
            <h3 className="font-display text-2xl text-[#132A1F] dark:text-[#F7F3EC]">{title}</h3>
            {subtitle && <p className="text-xs text-[#5C7365] dark:text-[#A8B8AC] mt-0.5">{subtitle}</p>}
          </div>
          <button
            onClick={onClose}
            aria-label="Close modal"
            className="p-2 rounded-full hover:bg-[#1B3B2B]/10 dark:hover:bg-white/10 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
        <div className="p-6">{children}</div>
      </div>
    </div>
  );
}

export function PageHeader({
  eyebrow,
  title,
  description,
  actions,
}: {
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: React.ReactNode;
}) {
  return (
    <div className="flex flex-col md:flex-row md:items-end justify-between gap-5 pb-6 mb-7 border-b border-[#1B3B2B]/15 dark:border-[#E4DAC7]/15">
      <div>
        {eyebrow && (
          <p className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.22em] text-copper-600 dark:text-copper-300 mb-2">
            <span className="w-5 h-px bg-copper-500" />
            {eyebrow}
          </p>
        )}
        <h1 className="font-display text-3xl md:text-[2.65rem] leading-[1.06] text-[#11241B] dark:text-[#F7F3EC] tracking-tight">
          {title}
        </h1>
        {description && (
          <p className="text-sm text-[#4A554E] dark:text-[#A8B8AC] mt-2 max-w-2xl leading-relaxed">{description}</p>
        )}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2.5 shrink-0">{actions}</div>}
    </div>
  );
}

export function LoadingSkeleton({ rows = 5 }: { rows?: number }) {
  return (
    <div className="space-y-3 animate-pulse">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="h-16 rounded-2xl bg-[#1B3B2B]/10 dark:bg-[#E4DAC7]/10" />
      ))}
    </div>
  );
}

export function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center text-center py-16 px-6 editorial-surface border-dashed">
      <div className="w-14 h-14 rounded-2xl obsidian-panel flex items-center justify-center mb-4 text-copper-300">
        {icon}
      </div>
      <h4 className="font-display text-xl text-[#132A1F] dark:text-[#F7F3EC]">{title}</h4>
      <p className="text-sm text-[#5C7365] dark:text-[#A8B8AC] mt-1 max-w-md">{description}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}

export function StatMetric({
  label,
  value,
  sublabel,
  accent = "forest",
}: {
  label: string;
  value: string | number;
  sublabel?: string;
  accent?: "forest" | "copper" | "sage" | "charcoal";
}) {
  const isObsidian = accent === "forest";
  const isCopper = accent === "copper";
  return (
    <div
      className={`p-5 md:p-6 rounded-3xl relative overflow-hidden transition-transform duration-300 hover:-translate-y-0.5 ${
        isObsidian
          ? "obsidian-panel"
          : isCopper
          ? "copper-panel"
          : "editorial-surface"
      }`}
    >
      <div className="absolute -right-6 -top-6 w-24 h-24 rounded-full bg-white/10 dark:bg-white/5 blur-xl pointer-events-none" />
      <p
        className={`font-mono text-[10px] font-semibold uppercase tracking-[0.18em] ${
          isObsidian ? "text-copper-300" : isCopper ? "text-[#FCE8D6]" : "text-[#5C7365] dark:text-[#A8B8AC]"
        }`}
      >
        {label}
      </p>
      <p
        className={`font-display text-3xl md:text-4xl mt-2 tabular-nums leading-none ${
          isObsidian || isCopper ? "text-white" : "text-[#11241B] dark:text-[#F7F3EC]"
        }`}
      >
        {value}
      </p>
      {sublabel && (
        <p
          className={`text-xs mt-2.5 ${
            isObsidian ? "text-[#A8B8AC]" : isCopper ? "text-[#FBE8D6]/90" : "text-[#5C7365] dark:text-[#98A89D]"
          }`}
        >
          {sublabel}
        </p>
      )}
    </div>
  );
}
