import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { usePagination } from "../hooks/usePagination";

describe("usePagination", () => {
  it("clamps navigation within bounds", () => {
    const { result } = renderHook(() => usePagination(1, 10));
    act(() => result.current.setTotalPages(3));
    act(() => result.current.prev());
    expect(result.current.page).toBe(1);
    act(() => result.current.next());
    act(() => result.current.next());
    act(() => result.current.next());
    expect(result.current.page).toBe(3);
    act(() => result.current.reset());
    expect(result.current.page).toBe(1);
  });
});
