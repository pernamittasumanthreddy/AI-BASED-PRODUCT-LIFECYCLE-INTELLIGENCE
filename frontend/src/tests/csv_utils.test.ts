import { describe, expect, it } from "vitest";
import { escapeCsvCell, parseCsvPreview } from "../utils/csv";

describe("csv utilities", () => {
  it("escapes formula prefixes and quotes", () => {
    expect(escapeCsvCell("=SUM(A1)")).toBe(`"'=SUM(A1)"`);
    expect(escapeCsvCell('Pro "14"')).toBe('"Pro ""14"""');
  });

  it("parses headers and preview rows", () => {
    const parsed = parseCsvPreview("name,serial\nBook,SN-1\nPhone,SN-2\n", 1);
    expect(parsed.headers).toEqual(["name", "serial"]);
    expect(parsed.rows).toEqual([["Book", "SN-1"]]);
  });
});
