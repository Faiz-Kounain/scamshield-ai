import { expect, test } from "vitest";
import { bands } from "./analysis";
import { syntheticCsv } from "./export";
import type { Selection } from "./analytics";

const zero = { new: 0, repeats: 0 };
const row: Selection = {
  batch: "demo-02", band: bands[0], new: 1, repeats: 2, accepted: 3, distinct: 2,
  by_band: {
    "High concern": { new: 1, repeats: 2 }, "Verify first": zero, "Insufficient context": zero,
  },
  by_tactic: {
    payment: { new: 1, repeats: 1 }, disclosure: { new: 0, repeats: 1 },
    impersonation: zero, pressure: zero, other: zero,
  },
};

test("CSV independently reconciles risk and category totals for a filtered selection", () => {
  const lines = syntheticCsv(row).trimEnd().split("\r\n").slice(1).map(line => line.split(","));
  expect(lines.every(line => line[1] === row.batch && line[2] === row.band)).toBe(true);
  for (const name of ["Category", "Risk band"]) {
    const parts = lines.filter(line => line[3] === name);
    for (const column of [5, 6, 7]) {
      expect(parts.reduce((sum, line) => sum + Number(line[column]), 0)).toBe(Number(lines[0][column]));
    }
  }
});

test("CSV ignores extra fields even on nested aggregate objects", () => {
  const extra = { ...row, text: "excluded", by_tactic: { ...row.by_tactic, other: { ...zero, note: "excluded" } } };
  expect(syntheticCsv(extra)).toBe(syntheticCsv(row));
});
