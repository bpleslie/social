import { computeDelta } from "../src/lib/engagement";


describe("computeDelta", () => {
  it("returns positive delta when current is better", () => {
    expect(computeDelta(0.78, 0.65)).toBeCloseTo(0.13, 5);
  });

  it("returns negative delta when current is worse", () => {
    expect(computeDelta(0.43, 0.55)).toBeCloseTo(-0.12, 5);
  });
});
