import { bands } from "./analysis";
import { categories, tactics, total, type Counts, type Selection } from "./analytics";

// Only allowlisted dimensions and validated aggregate integers enter the file.
export function syntheticCsv(row: Selection) {
  const line = (group: string, label: string, pair: Counts) =>
    ["Synthetic demo only", row.batch, row.band, group, label, pair.new, pair.repeats, total(pair)].join(",");
  return [
    "Dataset,Batch filter,Risk filter,Breakdown,Group,New templates,Repeated templates,Accepted records",
    line("Selection", "Total", row),
    ...bands.map(key => line("Risk band", key, row.by_band[key])),
    ...categories.map(key => line("Category", tactics[key], row.by_tactic[key])),
  ].join("\r\n") + "\r\n";
}

export function downloadSelection(row: Selection) {
  const link = document.createElement("a");
  const url = URL.createObjectURL(new Blob([syntheticCsv(row)], { type: "text/csv;charset=utf-8" }));
  link.href = url;
  link.download = "scamshield-synthetic-selection.csv";
  link.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}
