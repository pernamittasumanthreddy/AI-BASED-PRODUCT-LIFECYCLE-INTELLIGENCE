import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { AccessibleSkipLink } from "../components/AccessibleSkipLink";

describe("AccessibleSkipLink", () => {
  it("targets main-content anchor by default", () => {
    render(<AccessibleSkipLink />);
    expect(screen.getByText("Skip to main content")).toHaveAttribute("href", "#main-content");
  });
});
