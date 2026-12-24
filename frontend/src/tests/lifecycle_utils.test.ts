import { describe, expect, it } from "vitest";
import { gradeFromHealthScore, riskAccentHex } from "../utils/lifecycle";

describe("lifecycle utilities", () => {
  it("classifies health scores accurately", () => {
    expect(gradeFromHealthScore(92)).toBe("EXCELLENT");
    expect(gradeFromHealthScore(72)).toBe("GOOD");
    expect(gradeFromHealthScore(55)).toBe("MODERATE");
    expect(gradeFromHealthScore(35)).toBe("POOR");
    expect(gradeFromHealthScore(12)).toBe("CRITICAL");
  });

  it("maps risk levels to palette hex values", () => {
    expect(riskAccentHex("LOW")).toBe("#2D5F46");
    expect(riskAccentHex("CRITICAL")).toBe("#C94A3F");
  });
});
