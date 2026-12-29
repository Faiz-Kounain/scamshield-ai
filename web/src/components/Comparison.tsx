import { useState } from "react";
import { bands } from "../analysis";
import { total, type Counts, type Selection, type Snapshot } from "../analytics";

// The legend and bars are also keyboard controls. Their labels carry the exact values.
function Choice({ label, counts, selected, choose, scale }: {
  label: string; counts: Counts; selected: boolean; choose: () => void; scale?: number;
}) {
  const [show, setShow] = useState(false);
  return <button type="button" aria-pressed={selected}
    aria-label={`${label}, ${total(counts)} messages, ${counts.new} new, ${counts.repeats} repeats`}
    onFocus={() => setShow(true)} onBlur={() => setShow(false)}
    onMouseEnter={() => setShow(true)} onMouseLeave={() => setShow(false)}
    onKeyDown={event => { if (event.key === "Escape") setShow(false); }}
    onClick={() => { setShow(false); choose(); }}>
    {label}
    {scale !== undefined && <span aria-hidden="true" className="batch-bar">
      <i style={{ width: counts.new * 100 / scale + "%" }} />
      <i style={{ width: counts.repeats * 100 / scale + "%" }} />
    </span>}
    <strong>{total(counts)}</strong>
    {show && <span className="chart-tip" role="tooltip">{counts.new} new · {counts.repeats} repeats</span>}
  </button>;
}

export function Comparison({ data, row, setBand, setBatch }: {
  data: Snapshot; row: Selection; setBand: (band: string) => void; setBatch: (batch: string) => void;
}) {
  const batches = data.batches.map(id =>
    data.selections.find(item => item.batch === id && item.band === row.band)!);
  const scale = Math.max(1, ...batches.map(item => item.accepted));
  const high = row.accepted ? 100 * total(row.by_band[bands[0]]) / row.accepted : 0;
  const last = row.accepted ? 100 * total(row.by_band[bands[2]]) / row.accepted : 0;
  const background = row.accepted
    ? `conic-gradient(var(--high) ${high}%, var(--verify) ${high}% ${100 - last}%, var(--unknown) ${100 - last}%)`
    : undefined;

  return <div className="charts comparison">
    <section className="card" aria-label="Risk distribution">
      <h2>Risk distribution</h2>
      <p>Choose a band to toggle its filter.</p>
      <div className="ring-chart">
        <div className="donut" aria-hidden="true" style={{background}}>
          <div><strong>{row.accepted}</strong>selected</div>
        </div>
        <div className="legend">
          {bands.map(label => <Choice key={label} label={label} counts={row.by_band[label]}
            selected={row.band === label} choose={() => setBand(row.band === label ? "all" : label)} />)}
        </div>
      </div>
    </section>
    <section className="card batches" aria-label="Batch comparison">
      <h2>Batch comparison</h2>
      <p>All batches · {row.band === "all" ? "All risk bands" : row.band} · Choose a batch to toggle its filter.</p>
      {batches.map(item => <Choice key={item.batch} label={item.batch} counts={item} scale={scale}
        selected={row.batch === item.batch} choose={() => setBatch(row.batch === item.batch ? "all" : item.batch)} />)}
      <div className="keys"><span className="series">New templates</span><span className="series repeat">Repeated templates</span></div>
    </section>
  </div>;
}
