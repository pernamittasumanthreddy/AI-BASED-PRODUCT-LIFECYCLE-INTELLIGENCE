export type HealthGrade = "EXCELLENT" | "GOOD" | "MODERATE" | "POOR" | "CRITICAL";

export function gradeFromHealthScore(score: number): HealthGrade {
  if (score >= 85) return "EXCELLENT";
  if (score >= 70) return "GOOD";
  if (score >= 50) return "MODERATE";
  if (score >= 30) return "POOR";
  return "CRITICAL";
}

export function riskAccentHex(risk: string): string {
  switch (risk) {
    case "LOW":
      return "#2D5F46";
    case "MEDIUM":
      return "#C4B39A";
    case "HIGH":
      return "#CE8457";
    case "CRITICAL":
      return "#C94A3F";
    default:
      return "#7A9183";
  }
}
