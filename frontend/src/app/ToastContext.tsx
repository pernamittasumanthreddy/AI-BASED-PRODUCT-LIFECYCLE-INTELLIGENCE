import React, { createContext, useCallback, useContext, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { AlertCircle, CheckCircle2, Info, X } from "lucide-react";

type ToastKind = "success" | "error" | "info";
interface ToastItem {
  id: number;
  kind: ToastKind;
  message: string;
}

interface ToastContextValue {
  notify: (message: string, kind?: ToastKind) => void;
}

const ToastContext = createContext<ToastContextValue>({ notify: () => {} });

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [items, setItems] = useState<ToastItem[]>([]);

  const notify = useCallback((message: string, kind: ToastKind = "info") => {
    const id = Date.now() + Math.floor(Math.random() * 1000);
    setItems((prev) => [...prev, { id, kind, message }]);
    setTimeout(() => {
      setItems((prev) => prev.filter((item) => item.id !== id));
    }, 4200);
  }, []);

  const dismiss = (id: number) => setItems((prev) => prev.filter((i) => i.id !== id));

  return (
    <ToastContext.Provider value={{ notify }}>
      {children}
      <div className="fixed bottom-5 right-5 z-[100] flex flex-col gap-2.5 max-w-sm w-full pointer-events-none">
        <AnimatePresence>
          {items.map((item) => (
            <motion.div
              key={item.id}
              initial={{ opacity: 0, y: 18, scale: 0.96 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 12, scale: 0.96 }}
              className={`pointer-events-auto flex items-start gap-3 px-4 py-3 rounded-xl shadow-lg border text-sm ${
                item.kind === "success"
                  ? "bg-forest-800 text-ivory-50 border-forest-600"
                  : item.kind === "error"
                  ? "bg-copper-700 text-ivory-50 border-copper-500"
                  : "bg-charcoal-900 text-ivory-50 border-charcoal-700"
              }`}
            >
              {item.kind === "success" && <CheckCircle2 className="w-4 h-4 mt-0.5 text-sage-200 shrink-0" />}
              {item.kind === "error" && <AlertCircle className="w-4 h-4 mt-0.5 text-copper-200 shrink-0" />}
              {item.kind === "info" && <Info className="w-4 h-4 mt-0.5 text-beige-200 shrink-0" />}
              <span className="flex-1 leading-snug">{item.message}</span>
              <button onClick={() => dismiss(item.id)} className="opacity-70 hover:opacity-100" aria-label="Dismiss notification">
                <X className="w-4 h-4" />
              </button>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  return useContext(ToastContext);
}
