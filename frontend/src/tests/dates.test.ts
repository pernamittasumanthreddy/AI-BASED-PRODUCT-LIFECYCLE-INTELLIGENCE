import { describe, expect, it } from "vitest";
import { formatDurationMonths, formatShortDate } from "../utils/dates";

describe("date utilities", () => {
  it("formats months into readable durations", () => {
    expect(formatDurationMonths(8)).toBe("8 mo");
    expect(formatDurationMonths(24)).toBe("2y");
    expect(formatDurationMonths(30)).toBe("2y 6m");
  });

  it("handles missing dates gracefully", () => {
    expect(formatShortDate(null)).toBe("—");
  });
});
