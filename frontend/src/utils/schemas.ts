import { z } from "zod";

export const productFormSchema = z.object({
  name: z.string().min(2, "Product name is required"),
  model_number: z.string().min(1, "Model number is required"),
  serial_number: z.string().min(4, "Serial number must be at least 4 characters"),
  manufacturing_date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, "Use YYYY-MM-DD format"),
  purchase_price_usd: z.number().min(0, "Price must be non-negative"),
});

export const usageFormSchema = z.object({
  daily_usage_hours: z.number().min(0).max(24),
  operating_cycles: z.number().int().min(0),
  battery_health_pct: z.number().min(0).max(100).optional(),
  avg_temperature_c: z.number().min(-20).max(150).optional(),
});
