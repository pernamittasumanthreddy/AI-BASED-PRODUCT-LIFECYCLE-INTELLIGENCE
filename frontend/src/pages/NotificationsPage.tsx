import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Bell, CheckCheck } from "lucide-react";
import { api } from "../services/api";
import { useToast } from "../app/ToastContext";
import type { PaginatedResponse } from "../types";
import { EmptyState, LoadingSkeleton, PageHeader } from "../components/ui";

export default function NotificationsPage() {
  const { notify } = useToast();
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api
      .get<PaginatedResponse<any>>("/audit/notifications/?page_size=40")
      .then((res) => setItems(res.data.results))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const markAllRead = async () => {
    await api.post("/audit/notifications/mark_all_read/");
    notify("All notifications marked as read.", "success");
    load();
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Activity Center"
        title="Notifications & Alerts"
        actions={
          <button onClick={markAllRead} className="editorial-btn-outline">
            <CheckCheck className="w-4 h-4" /> Mark All Read
          </button>
        }
      />

      {loading ? (
        <LoadingSkeleton rows={4} />
      ) : items.length === 0 ? (
        <EmptyState icon={<Bell className="w-6 h-6" />} title="All caught up" description="No notifications at this time." />
      ) : (
        <div className="space-y-3">
          {items.map((n) => (
            <div
              key={n.id}
              className={`editorial-surface p-5 flex items-start justify-between gap-4 ${n.is_read ? "opacity-75" : "border-l-4 border-l-copper-500"}`}
            >
              <div>
                <h3 className="font-medium text-sm">{n.title}</h3>
                <p className="text-xs text-charcoal-600 dark:text-sage-300 mt-1">{n.message}</p>
                {n.link && (
                  <Link to={n.link} className="inline-block text-xs font-mono text-copper-600 hover:underline mt-2">
                    Open related view →
                  </Link>
                )}
              </div>
              <span className="font-mono text-[10px] text-sage-500 shrink-0">
                {new Date(n.created_at).toLocaleDateString()}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
