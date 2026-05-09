import React from "react";

type StatusBadgeProps = {
  label: "winner" | "neutral" | "underperformer";
};

const classMap: Record<StatusBadgeProps["label"], string> = {
  winner: "bg-emerald-200",
  neutral: "bg-amber-200",
  underperformer: "bg-rose-200",
};

export function StatusBadge({ label }: StatusBadgeProps) {
  return <span className={`status-badge ${classMap[label]}`}>{label}</span>;
}
