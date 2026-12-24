export function formatDurationMonths(months: number): string {
  const safe = Math.max(0, Number(months) || 0);
  if (safe < 12) return `${safe.toFixed(safe % 1 === 0 ? 0 : 1)} mo`;
  const years = Math.floor(safe / 12);
  const rem = Math.round(safe - years * 12);
  return rem > 0 ? `${years}y ${rem}m` : `${years}y`;
}

export function daysUntil(isoDate: string | null | undefined): number | null {
  if (!isoDate) return null;
  const target = new Date(isoDate).getTime();
  if (Number.isNaN(target)) return null;
  return Math.ceil((target - Date.now()) / (1000 * 60 * 60 * 24));
}

export function formatShortDate(isoDate: string | null | undefined): string {
  if (!isoDate) return "—";
  const d = new Date(isoDate);
  if (Number.isNaN(d.getTime())) return isoDate;
  return d.toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric" });
}
