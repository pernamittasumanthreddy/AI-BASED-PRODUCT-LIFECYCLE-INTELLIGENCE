import { Modal } from "./ui";

export function ConfirmDialog({
  open,
  title,
  message,
  confirmLabel = "Confirm",
  cancelLabel = "Cancel",
  onConfirm,
  onCancel,
}: {
  open: boolean;
  title: string;
  message: string;
  confirmLabel?: string;
  cancelLabel?: string;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  return (
    <Modal open={open} onClose={onCancel} title={title} maxWidth="max-w-md">
      <p className="text-sm text-[#4A554E] dark:text-[#C7D3CB] leading-relaxed">{message}</p>
      <div className="flex justify-end gap-3 mt-6">
        <button type="button" onClick={onCancel} className="editorial-btn-outline text-xs">
          {cancelLabel}
        </button>
        <button type="button" onClick={onConfirm} className="editorial-btn-copper text-xs">
          {confirmLabel}
        </button>
      </div>
    </Modal>
  );
}
