import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { ComponentDependencyTree } from "../components/ComponentDependencyTree";

describe("ComponentDependencyTree", () => {
  it("renders nested dependency nodes and hazardous badge", () => {
    render(
      <ComponentDependencyTree
        tree={[
          {
            id: "1",
            name: "Mainboard",
            component_type: "PCB",
            health_score: 88,
            is_hazardous: false,
            status: "ACTIVE",
            dependents: [
              {
                id: "2",
                name: "Battery Pack",
                component_type: "Battery",
                health_score: 54,
                is_hazardous: true,
                status: "DEGRADED",
                dependents: [],
              },
            ],
          },
        ]}
      />
    );
    expect(screen.getByText("Mainboard")).toBeInTheDocument();
    expect(screen.getByText("Battery Pack")).toBeInTheDocument();
    expect(screen.getByText("Hazardous")).toBeInTheDocument();
  });
});
