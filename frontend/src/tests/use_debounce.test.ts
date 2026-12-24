import { act, renderHook } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { useDebounce } from "../hooks/useDebounce";

describe("useDebounce", () => {
  it("delays updating debounced value", () => {
    vi.useFakeTimers();
    const { result, rerender } = renderHook(({ v }) => useDebounce(v, 300), { initialProps: { v: "a" } });
    rerender({ v: "abc" });
    expect(result.current).toBe("a");
    act(() => {
      vi.advanceTimersByTime(310);
    });
    expect(result.current).toBe("abc");
    vi.useRealTimers();
  });
});
