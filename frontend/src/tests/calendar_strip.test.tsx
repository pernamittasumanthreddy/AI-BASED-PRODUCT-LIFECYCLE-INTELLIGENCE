import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { MaintenanceCalendarStrip } from "../components/MaintenanceCalendarStrip";

describe("MaintenanceCalendarStrip", () => {
  it("groups items by scheduled date", () => {
    render(
      <MaintenanceCalendarStrip
        items={[
          { id: "1", title: "Thermal Paste", product_code: "PLI-1", scheduled_date: "2026-12-28", priority: "HIGH" },
          { id: "2", title: "Battery Check", product_code: "PLI-2", scheduled_date: "2026-12-28", priority: "LOW" },
        ]}
      />
    );
    expect(screen.getAllByText("2026-12-28")).toHaveLength(1);
    expect(screen.getByText("Thermal Paste")).toBeInTheDocument();
    expect(screen.getByText("Battery Check")).toBeInTheDocument();
  });
});
