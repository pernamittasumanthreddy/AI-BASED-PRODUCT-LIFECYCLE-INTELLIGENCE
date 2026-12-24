import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { CsvPreviewModal } from "../components/CsvPreviewModal";

describe("CsvPreviewModal", () => {
  it("renders parsed CSV header and rows", () => {
    render(
      <CsvPreviewModal
        open={true}
        csvText={"name,serial\nTerraBook,SN-123"}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
      />
    );
    expect(screen.getByText("TerraBook")).toBeInTheDocument();
    expect(screen.getByText("SN-123")).toBeInTheDocument();
  });
});
