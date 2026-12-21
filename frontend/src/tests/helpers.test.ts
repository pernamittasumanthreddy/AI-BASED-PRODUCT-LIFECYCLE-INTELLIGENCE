import { describe, expect, it } from "vitest";
import { extractErrorMessage, formatCurrency } from "../services/api";

describe("API Utility Helpers", () => {
  it("formats currency values cleanly", () => {
    expect(formatCurrency(1250)).toBe("$1,250");
    expect(formatCurrency(45.5)).toBe("$45.50");
    expect(formatCurrency(null)).toBe("$0.00");
  });

  it("extracts fallback message for unknown errors", () => {
    expect(extractErrorMessage(new Error("boom"))).toBe("An unexpected error occurred.");
  });
});
