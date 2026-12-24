import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { ModelMetricComparisonBar } from "../components/ModelMetricComparisonBar";

describe("ModelMetricComparisonBar", () => {
  it("renders accessible progressbar with formatted score", () => {
    render(<ModelMetricComparisonBar label="XGBoost R²" value={0.9724} highlight />);
    expect(screen.getByRole("progressbar", { name: "XGBoost R²" })).toHaveAttribute("aria-valuenow", "97.2");
    expect(screen.getByText("0.972")).toBeInTheDocument();
  });
});
