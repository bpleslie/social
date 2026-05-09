import React from "react";

import type { CalendarResponse } from "../lib/api-client";

type CalendarPanelProps = {
  calendar: CalendarResponse | null;
};

export function CalendarPanel({ calendar }: CalendarPanelProps): React.ReactElement {
  return (
    <section className="card" style={{ marginTop: "12px" }}>
      <h3>Calendar</h3>
      {!calendar || calendar.items.length === 0 ? <p>No scheduled posts.</p> : null}

      {calendar && calendar.items.length > 0 ? (
        <table className="table" aria-label="calendar-table">
          <thead>
            <tr>
              <th>Scheduled at</th>
              <th>Niche</th>
              <th>Format</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {calendar.items.map((slot) => (
              <tr key={slot.slot_id}>
                <td>{slot.scheduled_at}</td>
                <td>{slot.niche}</td>
                <td>{slot.format}</td>
                <td>{slot.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
    </section>
  );
}
