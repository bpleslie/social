import React from "react";

import type { NichePlanResponse } from "../lib/api-client";

type NichePlannerPanelProps = {
  accounts: Array<{ id: string; handle: string }>;
  selectedAccountId: string;
  onAccountChange: (accountId: string) => void;
  plan: NichePlanResponse | null;
  onGenerate: () => void;
  onApprove: (approvedNiches: string[]) => void;
};

export function NichePlannerPanel({
  accounts,
  selectedAccountId,
  onAccountChange,
  plan,
  onGenerate,
  onApprove,
}: NichePlannerPanelProps) {
  const [selected, setSelected] = React.useState<string[]>([]);

  React.useEffect(() => {
    setSelected([]);
  }, [plan?.plan_id]);

  function toggleNiche(name: string): void {
    setSelected((current) => {
      if (current.includes(name)) {
        return current.filter((item) => item !== name);
      }
      return [...current, name];
    });
  }

  return (
    <section className="card" style={{ marginTop: "14px" }}>
      <h3>Niche Planner</h3>
      <div style={{ display: "flex", gap: "8px", alignItems: "center", marginBottom: "8px" }}>
        <label>
          Account
          <select
            aria-label="Niche planner account"
            value={selectedAccountId}
            onChange={(event) => onAccountChange(event.target.value)}
            style={{ marginLeft: "8px" }}
          >
            <option value="">Select account</option>
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.handle}
              </option>
            ))}
          </select>
        </label>
        <button onClick={onGenerate} disabled={!selectedAccountId}>
          Generate niche plan
        </button>
      </div>

      {!plan ? (
        <p>Generate a niche plan to review recommendations.</p>
      ) : (
        <>
          <p>
            Plan: {plan.plan_id} ({plan.status})
          </p>
          <div style={{ display: "grid", gap: "6px" }}>
            {plan.recommended_niches.map((niche) => (
              <label key={niche.name}>
                <input
                  type="checkbox"
                  aria-label={`niche-${niche.name}`}
                  checked={selected.includes(niche.name)}
                  onChange={() => toggleNiche(niche.name)}
                />
                <span style={{ marginLeft: "6px" }}>
                  {niche.name} ({niche.score.toFixed(2)})
                </span>
              </label>
            ))}
          </div>
          <div style={{ marginTop: "8px" }}>
            <button onClick={() => onApprove(selected)} disabled={!selected.length}>
              Approve selected niches
            </button>
          </div>
        </>
      )}
    </section>
  );
}
