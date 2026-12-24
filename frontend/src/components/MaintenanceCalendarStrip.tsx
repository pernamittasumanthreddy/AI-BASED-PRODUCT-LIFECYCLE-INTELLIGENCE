import { RiskBadge } from "./ui";

export interface ScheduleItem {
  id: string;
  title: string;
  product_code: string;
  scheduled_date: string;
  priority: string;
}

export function MaintenanceCalendarStrip({ items }: { items: ScheduleItem[] }) {
  const grouped = items.reduce<Record<string, ScheduleItem[]>>((acc, item) => {
    (acc[item.scheduled_date] ||= []).push(item);
    return acc;
  }, {});
  const dates = Object.keys(grouped).sort();

  if (!dates.length) {
    return <p className="text-xs text-[#5C7365]">No scheduled maintenance orders.</p>;
  }

  return (
    <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
      {dates.map((dt) => (
        <div key={dt} className="editorial-surface p-4 space-y-2.5">
          <p className="font-mono text-xs font-semibold text-copper-600 dark:text-copper-300">{dt}</p>
          {grouped[dt].map((it) => (
            <div key={it.id} className="p-3 rounded-xl bg-[#EFE9DD]/70 dark:bg-[#0D1612] flex items-start justify-between gap-2">
              <div className="min-w-0">
                <p className="text-xs font-medium truncate">{it.title}</p>
                <p className="font-mono text-[10px] text-[#5C7365]">{it.product_code}</p>
              </div>
              <RiskBadge risk={it.priority} />
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
