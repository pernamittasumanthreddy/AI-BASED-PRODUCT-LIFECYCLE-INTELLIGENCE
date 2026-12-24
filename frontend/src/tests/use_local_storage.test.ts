import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { useLocalStorage } from "../hooks/useLocalStorage";

describe("useLocalStorage", () => {
  it("persists and restores typed values", () => {
    window.localStorage.clear();
    const { result } = renderHook(() => useLocalStorage("pli_test_key", "light"));
    expect(result.current[0]).toBe("light");
    act(() => result.current[1]("dark"));
    expect(result.current[0]).toBe("dark");
    expect(window.localStorage.getItem("pli_test_key")).toBe('"dark"');
  });
});
