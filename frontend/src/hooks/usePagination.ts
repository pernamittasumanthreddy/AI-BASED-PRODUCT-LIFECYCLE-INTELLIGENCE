import { useCallback, useState } from "react";

export function usePagination(initialPage = 1, pageSize = 20) {
  const [page, setPage] = useState(initialPage);
  const [totalPages, setTotalPages] = useState(1);

  const next = useCallback(() => setPage((p) => Math.min(totalPages, p + 1)), [totalPages]);
  const prev = useCallback(() => setPage((p) => Math.max(1, p - 1)), []);
  const reset = useCallback(() => setPage(1), []);

  return { page, pageSize, totalPages, setPage, setTotalPages, next, prev, reset };
}
