import { expect, test } from "vitest";
import { bands } from "./analysis";
import { categories, validSnapshot } from "./analytics";

// Empty summaries exercise the wire format without a generated local database.
function demo() {
  const zero = { new: 0, repeats: 0 };
  return {
    synthetic: true,
    classifier_mode: "production",
    production_ready: true,
    schema_version: "2",
    rules_version: "rules-v6",
    batches: ["demo-01", "demo-02"],
    intake: { inputs: 0, replayed: 0, rejected: 0 },
    selections: ["all", "demo-01", "demo-02"].flatMap(batch =>
      ["all", ...bands].map(band => ({
        batch, band, accepted: 0, distinct: 0, ...zero,
        by_tactic: Object.fromEntries(categories.map(key => [key, zero])),
        by_band: Object.fromEntries(bands.map(key => [key, zero])),
      }))
    ),
  };
}

test("complete empty selection is valid", () => {
  expect(validSnapshot(demo())).toBe(true);
});

test.each([
  { synthetic: false },
  { classifier_mode: "fixture" },
  { production_ready: false },
  { schema_version: "1" },
  { rules_version: "unknown" },
  { rules_version: "rules-v1" },
  { rules_version: "rules-v2" },
  { rules_version: "rules-v3" },
  { rules_version: "rules-v4" },
  { rules_version: "rules-v5" },
  { batches: ["demo-01", "demo-01"] },
  { intake: null },
  { intake: { inputs: 1, rejected: 0, replayed: 0 } },
  { selections: [] },
])("reject incompatible dashboard metadata %#", patch => {
  expect(validSnapshot({ ...demo(), ...patch })).toBe(false);
});

test("reject duplicate keys, incomplete charts and invalid numbers", () => {
  const snapshot = demo();
  const [first, second] = snapshot.selections;
  const invalid = [
    { ...second }, { batch: "unknown" }, { band: "unrecognized" }, { accepted: 1 },
    { distinct: 0.5 }, { new: -1 }, { by_tactic: {} }, { by_band: null },
    { by_band: { ...first.by_band, [bands[0]]: {new: 1, repeats: 0} } },
    { by_tactic: { ...first.by_tactic, other: {new: 0, repeats: "1"} } },
  ];
  for (const patch of invalid) {
    const selections = [{ ...first, ...patch }, ...snapshot.selections.slice(1)];
    expect(validSnapshot({ ...snapshot, selections })).toBe(false);
  }
});
