import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { ConditionBadge, HealthRing, RiskBadge } from "../components/ui";

describe("Lifecycle UI Primitives", () => {
  it("renders ConditionBadge text", () => {
    render(<ConditionBadge condition="EXCELLENT" />);
    expect(screen.getByText("EXCELLENT")).toBeInTheDocument();
  });

  it("renders RiskBadge text", () => {
    render(<RiskBadge risk="CRITICAL" />);
    expect(screen.getByText("CRITICAL")).toBeInTheDocument();
  });

  it("renders HealthRing rounded score", () => {
    render(<HealthRing score={84.6} size={64} />);
    expect(screen.getByText("85")).toBeInTheDocument();
  });
});
