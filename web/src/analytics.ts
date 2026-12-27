import { bands, type Band } from "./analysis";

export const tactics = {
  payment: "Payment",
  disclosure: "Codes & credentials",
  impersonation: "Impersonation",
  pressure: "Pressure",
  other: "Other",
};
type Tactic = keyof typeof tactics;
export const categories = Object.keys(tactics) as Tactic[];

export type Counts = { new: number; repeats: number };
export type Selection = Counts & {
  batch: string;
  band: "all" | Band;
  accepted: number;
  distinct: number;
  by_band: Record<Band, Counts>;
  by_tactic: Record<Tactic, Counts>;
};

export type Snapshot = {
  batches: string[];
  intake: { inputs: number; rejected: number; replayed: number };
  selections: Selection[];
};

function object(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function count(value: unknown): value is number {
  return typeof value === "number" && Number.isSafeInteger(value) && value >= 0;
}

function chart(value: unknown, keys: readonly string[], row: Counts) {
  if (!object(value) || Object.keys(value).length !== keys.length) return false;
  let first = 0, repeats = 0;
  for (const key of keys) {
    const pair = value[key];
    if (!object(pair) || !count(pair.new) || !count(pair.repeats)) return false;
    first += pair.new;
    repeats += pair.repeats;
  }
  return first === row.new && repeats === row.repeats;
}

function selection(value: unknown): value is Selection {
  if (!object(value) || !count(value.accepted) || !count(value.distinct)
    || !count(value.new) || !count(value.repeats)) return false;
  const counts = { new: value.new, repeats: value.repeats };
  return value.accepted === value.new + value.repeats
    && value.distinct >= value.new && value.distinct <= value.accepted
    && Boolean(value.distinct) === Boolean(value.accepted)
    && chart(value.by_band, bands, counts) && chart(value.by_tactic, categories, counts);
}

export function validSnapshot(value: unknown): value is Snapshot {
  if (!object(value) || value.synthetic !== true || value.classifier_mode !== "production"
    || value.production_ready !== true || value.schema_version !== "2" || value.rules_version !== "rules-v2"
    || !Array.isArray(value.batches) || !value.batches.length
    || !value.batches.every(b => typeof b === "string" && /^demo-[0-9]{2}$/.test(b))
    || new Set(value.batches).size !== value.batches.length
    || !Array.isArray(value.selections) || !value.selections.every(selection)) return false;

  const { intake, batches, selections } = value;
  if (!object(intake) || !count(intake.inputs) || !count(intake.rejected) || !count(intake.replayed)
    || selections.length !== (batches.length + 1) * (bands.length + 1)) return false;
  for (const batch of ["all", ...batches]) {
    const rows = selections.filter(row => row.batch === batch);
    for (const band of ["all", ...bands]) {
      const row = rows.find(item => item.band === band);
      if (!row) return false;
      if (band !== "all" && bands.some(key => key !== band && total(row.by_band[key]) !== 0)) return false;
    }
  }
  const all = selections.find(row => row.batch === "all" && row.band === "all")!;
  return all.new === all.distinct && intake.inputs === intake.rejected + intake.replayed + all.accepted;
}

export function total(pair: Counts) {
  return pair.new + pair.repeats;
}

export async function loadSnapshot(signal: AbortSignal): Promise<Snapshot> {
  const response = await fetch("/analytics.json", {
    signal, cache: "no-store", credentials: "omit", mode: "same-origin",
    redirect: "error", referrerPolicy: "no-referrer",
  });
  if (response.ok && response.headers.get("content-type")?.split(";")[0] === "application/json") {
    const data: unknown = await response.json();
    if (validSnapshot(data)) return data;
  }
  throw new Error("Demo analytics unavailable");
}
