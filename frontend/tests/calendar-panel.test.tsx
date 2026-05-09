import React from "react";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { CalendarPanel } from "../src/components/calendar-panel";

describe("CalendarPanel", () => {
  it("renders empty state when there are no slots", () => {
    render(<CalendarPanel calendar={null} />);

    expect(screen.getByText("Calendar")).toBeInTheDocument();
    expect(screen.getByText(/No scheduled posts/i)).toBeInTheDocument();
  });

  it("renders scheduled slots when data is provided", () => {
    render(
      <CalendarPanel
        calendar={{
          total: 1,
          items: [
            {
              slot_id: "slot_1",
              draft_id: "dr_1",
              scheduled_at: "2026-01-02T14:00:00Z",
              status: "scheduled",
              niche: "AI Tools & Productivity",
              format: "reel",
            },
          ],
        }}
      />,
    );

    expect(screen.getByText("AI Tools & Productivity")).toBeInTheDocument();
    expect(screen.getByText("scheduled")).toBeInTheDocument();
  });
});
