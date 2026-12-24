import { Modal } from "./ui";
import { parseCsvPreview } from "../utils/csv";

export function CsvPreviewModal({
  open,
  csvText,
  onClose,
  onConfirm,
}: {
  open: boolean;
  csvText: string;
  onClose: () => void;
  onConfirm: () => void;
}) {
  const { headers, rows } = parseCsvPreview(csvText, 5);
  return (
    <Modal open={open} onClose={onClose} title="CSV Import Preview" subtitle="Showing up to 5 sample rows before upload." maxWidth="max-w-3xl">
      {headers.length === 0 ? (
        <p className="text-sm text-[#5C7365]">No parseable rows found in CSV.</p>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-[#1B3B2B]/15">
          <table className="w-full text-xs">
            <thead className="bg-[#EFE9DD] dark:bg-[#0D1612] font-mono uppercase">
              <tr>
                {headers.map((h) => (
                  <th key={h} className="text-left px-3 py-2">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1B3B2B]/10">
              {rows.map((r, i) => (
                <tr key={i}>
                  {r.map((cell, j) => (
                    <td key={j} className="px-3 py-2">{cell}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <div className="flex justify-end gap-3 mt-5">
        <button onClick={onClose} className="editorial-btn-outline text-xs">Cancel</button>
        <button onClick={onConfirm} disabled={!headers.length} className="editorial-btn-primary text-xs">
          Confirm Import
        </button>
      </div>
    </Modal>
  );
}
