export type UserRole =
  | "SUPER_ADMIN"
  | "ORG_ADMIN"
  | "MAINTENANCE_ENGINEER"
  | "SUSTAINABILITY_MANAGER"
  | "CUSTOMER";

export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  role: UserRole;
  role_display: string;
  organization: string | null;
  organization_name: string | null;
  job_title: string;
  phone: string;
  specialization: string;
  preferred_theme: "light" | "dark";
  is_active: boolean;
  last_active_at: string | null;
  created_at: string;
}

export interface Organization {
  id: string;
  name: string;
  slug: string;
  industry: string;
  country: string;
  city: string;
  contact_email: string;
  sustainability_target_pct: string;
  is_active: boolean;
  member_count: number;
  product_count: number;
}

export interface ProductCategory {
  id: string;
  name: string;
  slug: string;
  code: string;
  description: string;
  expected_lifespan_months: number;
  avg_replacement_cost: string;
  avg_embodied_co2_kg: string;
  avg_weight_kg: string;
  maintenance_interval_months: number;
  supports_battery_health: boolean;
  supports_temperature: boolean;
  icon_name: string;
  is_active: boolean;
  product_count: number;
}

export interface Manufacturer {
  id: string;
  name: string;
  country: string;
  facility_location: string;
  iso_certifications: string;
  repairability_index: string;
  product_count: number;
}

export interface Material {
  id: string;
  name: string;
  code: string;
  material_class: string;
  recyclability: string;
  recyclability_display: string;
  recovery_rate_pct: string;
  is_hazardous: boolean;
  hazard_classification: string;
  handling_guidelines: string;
  co2_saved_per_kg_recycled: string;
  recovery_value_per_kg_usd: string;
}

export interface ProductComponent {
  id: string;
  product: string;
  product_code?: string;
  product_name?: string;
  name: string;
  component_type: string;
  part_number: string;
  serial_number: string;
  material: string | null;
  material_name: string | null;
  material_recyclability: string | null;
  depends_on: string | null;
  depends_on_name: string | null;
  weight_grams: string;
  health_score: string;
  installed_date: string;
  expected_lifespan_months: number;
  replacement_cost_usd: string;
  is_replaceable: boolean;
  is_reusable: boolean;
  is_recyclable: boolean;
  is_hazardous: boolean;
  is_available_in_stock: boolean;
  replacement_count: number;
  status: string;
  notes: string;
}

export interface ProductLifecycleEvent {
  id: string;
  product: string;
  product_code?: string;
  product_name?: string;
  stage: string;
  stage_display: string;
  event_date: string;
  title: string;
  description: string;
  location: string;
  recorded_by_name: string;
  cost_usd: string;
}

export interface Product {
  id: string;
  product_code: string;
  name: string;
  category: string;
  category_name: string;
  manufacturer: string;
  manufacturer_name: string;
  organization: string | null;
  organization_name: string | null;
  owner: string | null;
  owner_name: string;
  model_number: string;
  serial_number: string;
  manufacturing_location: string;
  manufacturing_date: string;
  purchase_date: string | null;
  warranty_expiry: string | null;
  warranty_active: boolean;
  purchase_price_usd: string;
  estimated_replacement_cost_usd: string;
  current_condition: string;
  current_condition_display: string;
  usage_intensity: string;
  lifecycle_status: string;
  lifecycle_status_display: string;
  current_health_score: string;
  remaining_useful_life_months: string;
  failure_risk_level: string;
  failure_probability: string;
  latest_battery_health_pct: string | null;
  age_months: number;
  is_refurbished: boolean;
  is_archived: boolean;
  weight_kg?: string;
  notes?: string;
  supports_battery_health?: boolean;
  expected_lifespan_months?: number;
  repairability_index?: string;
  components?: ProductComponent[];
  lifecycle_events?: ProductLifecycleEvent[];
  ownership_history?: Array<{
    id: string;
    owner_name: string;
    organization_name: string | null;
    acquired_date: string;
    released_date: string | null;
    transfer_reason: string;
    is_current: boolean;
  }>;
}

export interface PaginatedResponse<T> {
  count: number;
  page: number;
  page_size: number;
  total_pages: number;
  results: T[];
}

export const LIFECYCLE_STAGES = [
  { key: "RAW_MATERIAL_SOURCING", label: "Raw Material Sourcing", short: "Sourcing" },
  { key: "COMPONENT_MANUFACTURING", label: "Component Manufacturing", short: "Components" },
  { key: "PRODUCT_ASSEMBLY", label: "Product Assembly", short: "Assembly" },
  { key: "QUALITY_INSPECTION", label: "Quality Inspection", short: "QA Check" },
  { key: "DISTRIBUTION", label: "Distribution", short: "Distribution" },
  { key: "PURCHASE", label: "Purchase", short: "Purchase" },
  { key: "ACTIVE_USAGE", label: "Active Usage", short: "Active Use" },
  { key: "MAINTENANCE", label: "Maintenance", short: "Maintenance" },
  { key: "REPAIR", label: "Repair", short: "Repair" },
  { key: "REFURBISHMENT", label: "Refurbishment", short: "Refurbish" },
  { key: "REUSE", label: "Reuse", short: "Reuse" },
  { key: "RECYCLING", label: "Recycling", short: "Recycling" },
  { key: "FINAL_DISPOSAL", label: "Final Disposal", short: "Disposal" },
];
