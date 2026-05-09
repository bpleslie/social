import React from "react";
import { fireEvent, render, screen } from "@testing-library/react";

import { NichePlannerPanel } from "../src/components/niche-planner-panel";

describe("NichePlannerPanel", () => {
  it("calls generate and approve callbacks", () => {
    const onGenerate = vi.fn();
    const onApprove = vi.fn();

    render(
      <NichePlannerPanel
        accounts={[{ id: "acc_1", handle: "@demo" }]}
        selectedAccountId="acc_1"
        onAccountChange={() => {}}
        plan={
          {
            plan_id: "np_1",
            status: "pending_approval",
            recommended_niches: [
              { name: "AI Tools & Productivity", score: 0.9, reasons: ["fit"] },
              { name: "Personal Finance", score: 0.82, reasons: ["trend"] },
            ],
          }
        }
        onGenerate={onGenerate}
        onApprove={onApprove}
      />,
    );

    fireEvent.click(screen.getByRole("button", { name: "Generate niche plan" }));
    expect(onGenerate).toHaveBeenCalled();

    fireEvent.click(screen.getByLabelText("niche-AI Tools & Productivity"));
    fireEvent.click(screen.getByRole("button", { name: "Approve selected niches" }));
    expect(onApprove).toHaveBeenCalledWith(["AI Tools & Productivity"]);
  });

  it("shows empty state with no plan", () => {
    render(
      <NichePlannerPanel
        accounts={[]}
        selectedAccountId=""
        onAccountChange={() => {}}
        plan={null}
        onGenerate={() => {}}
        onApprove={() => {}}
      />,
    );

    expect(screen.getByText("Generate a niche plan to review recommendations."))
      .toBeInTheDocument();
  });
});
