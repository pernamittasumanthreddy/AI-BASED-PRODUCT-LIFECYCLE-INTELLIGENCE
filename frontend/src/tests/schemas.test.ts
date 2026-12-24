import { describe, expect, it } from "vitest";
import { productFormSchema, usageFormSchema } from "../utils/schemas";

describe("Zod form schemas", () => {
  it("validates product registration input", () => {
    const ok = productFormSchema.safeParse({
      name: "TerraBook 14",
      model_number: "TB-14",
      serial_number: "SN-9901",
      manufacturing_date: "2024-06-15",
      purchase_price_usd: 1199,
    });
    expect(ok.success).toBe(true);

    const bad = productFormSchema.safeParse({
      name: "",
      model_number: "TB-14",
      serial_number: "12",
      manufacturing_date: "bad-date",
      purchase_price_usd: -5,
    });
    expect(bad.success).toBe(false);
  });

  it("enforces usage hour and battery bounds", () => {
    expect(usageFormSchema.safeParse({ daily_usage_hours: 8, operating_cycles: 400, battery_health_pct: 84 }).success).toBe(true);
    expect(usageFormSchema.safeParse({ daily_usage_hours: 28, operating_cycles: 10 }).success).toBe(false);
  });
});
