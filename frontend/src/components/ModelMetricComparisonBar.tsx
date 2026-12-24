export function ModelMetricComparisonBar({
  label,
  value,
  max = 1,
  highlight = false,
}: {
  label: string;
  value: number;
  max?: number;
  highlight?: boolean;
}) {
  const pct = Math.max(0, Math.min(100, (value / Math.max(max, 1e-6)) * 100));
  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-xs">
        <span className="font-medium text-[#11241B] dark:text-[#F7F3EC]">{label}</span>
        <span className="font-mono text-copper-600 dark:text-copper-300">{value.toFixed(3)}</span>
      </div>
      <div
        role="progressbar"
        aria-label={label}
        aria-valuenow={Number(pct.toFixed(1))}
        aria-valuemin={0}
        aria-valuemax={100}
        className="h-2 rounded-full bg-[#1B3B2B]/10 dark:bg-white/10 overflow-hidden"
      >
        <div
          className={`h-full rounded-full transition-all duration-500 ${
            highlight ? "bg-gradient-to-r from-[#CE8457] to-[#E8A87C]" : "bg-[#1B3B2B] dark:bg-[#7A9183]"
          }`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
