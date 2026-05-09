import React from "react";
import { fireEvent, render, screen } from "@testing-library/react";

import { ValidationPanel } from "../src/components/validation-panel";

describe("ValidationPanel", () => {
  it("calls validate callback and renders results", () => {
    const onValidate = vi.fn();

    render(
      <ValidationPanel
        onValidate={onValidate}
        results={[
          {
            post_run_id: "pr_1",
            window: "6h",
            engagement_score: 0.77,
            label: "winner",
          },
        ]}
      />,
    );

    fireEvent.change(screen.getByLabelText("Post run id"), { target: { value: "pr_2" } });
    fireEvent.change(screen.getByLabelText("Validation window"), { target: { value: "24h" } });
    fireEvent.click(screen.getByRole("button", { name: "Run validation" }));
    expect(onValidate).toHaveBeenCalledWith("pr_2", "24h");
    expect(screen.getByText(/pr_1/)).toBeInTheDocument();
    expect(screen.getByText(/winner/)).toBeInTheDocument();
  });

  it("shows empty state when no results", () => {
    render(<ValidationPanel onValidate={() => {}} results={[]} />);

    expect(screen.getByText("Run validation to see checkpoint results.")).toBeInTheDocument();
   });
 });
