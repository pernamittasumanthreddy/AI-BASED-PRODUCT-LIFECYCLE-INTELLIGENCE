import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { WarrantyBadge } from "../components/WarrantyBadge";

describe("WarrantyBadge", () => {
  it("labels missing, expired, soon, and active warranties", () => {
    const { rerender } = render(<WarrantyBadge expiryDate={null} />);
    expect(screen.getByText("No Warranty")).toBeInTheDocument();

    rerender(<WarrantyBadge expiryDate="2020-01-01" />);
    expect(screen.getByText("Expired")).toBeInTheDocument();

    const soon = new Date(Date.now() + 20 * 86400000).toISOString().slice(0, 10);
    rerender(<WarrantyBadge expiryDate={soon} />);
    expect(screen.getByText(/Expires in/i)).toBeInTheDocument();

    const far = new Date(Date.now() + 400 * 86400000).toISOString().slice(0, 10);
    rerender(<WarrantyBadge expiryDate={far} />);
    expect(screen.getByText("Active Warranty")).toBeInTheDocument();
  });
});
