import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { BrandMark } from "../components/BrandMark";
import { CommandPalette } from "../components/CommandPalette";

describe("Core Navigation Components", () => {
  it("renders BrandMark SVG", () => {
    const { container } = render(<BrandMark size={40} />);
    expect(container.querySelector("svg")).toBeInTheDocument();
  });

  it("does not render CommandPalette when closed", () => {
    render(
      <MemoryRouter>
        <CommandPalette open={false} onClose={vi.fn()} />
      </MemoryRouter>
    );
    expect(screen.queryByPlaceholderText(/Jump to any module/i)).not.toBeInTheDocument();
  });

  it("renders CommandPalette search input when open", () => {
    render(
      <MemoryRouter>
        <CommandPalette open={true} onClose={vi.fn()} />
      </MemoryRouter>
    );
    expect(screen.getByPlaceholderText(/Jump to any module/i)).toBeInTheDocument();
  });
});
