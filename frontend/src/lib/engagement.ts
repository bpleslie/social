export function computeDelta(current: number, baseline: number): number {
  return Number((current - baseline).toFixed(5));
}
