import React from "react";
import { render, screen } from "@testing-library/react";

import { StatusBadge } from "../src/components/status-badge";


describe("StatusBadge", () => {
  it("renders winner with green class", () => {
    render(<StatusBadge label="winner" />);
    const el = screen.getByText("winner");
    expect(el).toHaveClass("bg-emerald-200");
  });

  it("renders underperformer with red class", () => {
    render(<StatusBadge label="underperformer" />);
    const el = screen.getByText("underperformer");
    expect(el).toHaveClass("bg-rose-200");
  });
});
