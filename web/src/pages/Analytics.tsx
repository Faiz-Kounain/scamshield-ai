import { useEffect, useState } from "react";
import { Comparison } from "../components/Comparison";
import { downloadSelection } from "../export";
import { bands } from "../analysis";
import { categories, loadSnapshot, tactics, total, type Counts, type Snapshot } from "../analytics";
import { Icon, type IconName } from "../components/Icon";

type Entry = { label: string; counts: Counts };

function Chart({ title, entries, scale }: { title: string; entries: Entry[]; scale: number }) {
  const [order, setOrder] = useState<"default" | "highest" | "lowest">("default");
  const label = order === "default" ? "By count" : order === "highest" ? "Highest first" : "Lowest first";
  const size = entries.reduce((sum, entry) => sum + total(entry.counts), 0);
  const rows = order === "default" ? entries : [...entries].sort((a, b) => {
    const difference = total(b.counts) - total(a.counts);
    return order === "highest" ? difference : -difference;
  });

  return (
    <section className="card distribution" aria-label={title}>
      <div className="chart-heading">
        <h2>{title}</h2>
        <button type="button" aria-label={`${label} for ${title.toLowerCase()}. Change sort order`}
          onClick={() => setOrder(order === "default" ? "highest" : order === "highest" ? "lowest" : "default")}>
          <Icon name="sort" />{label}
        </button>
      </div>
      <table>
        <caption className="sr-only">{title} in the filtered sample</caption>
        <thead><tr>
          <th scope="col">Group</th>
          <th scope="col" className="series">New</th>
          <th scope="col" className="series repeat">Repeat</th>
          <th scope="col" aria-sort={order === "default" ? "none" : order === "highest" ? "descending" : "ascending"}>Total</th>
        </tr></thead>
        <tbody>
          {rows.map(({label, counts}) => (
            <tr key={label}>
              <th scope="row">
                <div className="measure">
                  <span>{label}
                    {size > 0 && <small className="group-share">{(100 * total(counts) / size).toFixed(1)}% of selection</small>}
                  </span>
                  <span className="track" aria-hidden="true">
                    <span style={{ width: `${scale ? 100 * counts.new / scale : 0}%` }} />
                    <span style={{ width: `${scale ? 100 * counts.repeats / scale : 0}%` }} />
                  </span>
                </div>
              </th>
              <td>{counts.new}</td>
              <td>{counts.repeats}</td>
              <td>{total(counts)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

function Metric({ label, value, icon, detail, sampleSize }: {
  label: string; value: number; icon: IconName; detail: string; sampleSize?: number;
}) {
  return (
    <div className="card metric">
      <h2>{label}</h2>
      <span className="metric-icon"><Icon name={icon} /></span>
      <strong>{value}</strong>
      {sampleSize !== undefined && sampleSize > 0 && (
        <span className="share">{(100 * value / sampleSize).toFixed(1)}% of selection</span>
      )}
      <p>{detail}</p>
    </div>
  );
}

function Dashboard({ data }: { data: Snapshot }) {
  const [batch, setBatch] = useState("all");
  const [band, setBand] = useState("all");
  const [resetKey, setResetKey] = useState(0);
  function reset() {
    setResetKey(key => key + 1);
    setBatch("all");
    setBand("all");
  }
  const row = data.selections.find(item => item.batch === batch && item.band === band)!;
  const full = data.selections.find(item => item.batch === "all" && item.band === "all")!;
  const risks = bands.map(label => ({ label, counts: row.by_band[label] }));
  const groups = categories.map(key => ({ label: tactics[key], counts: row.by_tactic[key] }));
  // Both tables use the same scale for the combined length of each stacked bar.
  const scale = Math.max(...[...risks, ...groups].map(entry => total(entry.counts)));

  return (
    <>
      <div className="filters" role="group" aria-label="Filter demo messages">
        <label>Batch
          <select value={batch} onChange={event => setBatch(event.target.value)}>
            <option value="all">All batches</option>
            {data.batches.map(id => <option key={id} value={id}>{id}</option>)}
          </select>
        </label>
        <label>Risk band
          <select value={band} onChange={event => setBand(event.target.value)}>
            <option value="all">All risk bands</option>
            {bands.map(label => <option key={label}>{label}</option>)}
          </select>
        </label>
        <button type="button" onClick={reset}><Icon name="reset" />Reset filters</button>
      </div>
      <div className="metrics">
        <Metric label="Total analyzed" value={row.accepted} icon="message" detail={`${row.distinct} distinct templates`} />
        <Metric sampleSize={row.accepted} label={bands[0]} value={total(risks[0].counts)} icon="alert" detail="Strong warning signs" />
        <Metric sampleSize={row.accepted} label={bands[1]} value={total(risks[1].counts)} icon="scan" detail="Check independently" />
        <Metric sampleSize={row.accepted} label={bands[2]} value={total(risks[2].counts)} icon="info" detail="Too little information" />
      </div>
      <div role="status" className={row.accepted ? "sr-only" : "empty"}>
        {row.accepted
          ? `${row.accepted} messages, ${row.distinct} distinct templates and ${row.repeats} repeats.`
          : <>No messages match these filters. <button onClick={reset}>Show all messages</button></>}
      </div>
      <div className="composition">
        <h2>Sample composition</h2>
        <p>{row.distinct} distinct templates <span>·</span> {row.new} new <span>·</span> {row.repeats} repeats</p>
      </div>
      <div className="charts" key={resetKey}>
        <Chart title="Messages by risk band" entries={risks} scale={scale} />
        <Chart title="Scam categories" entries={groups} scale={scale} />
      </div>
      <p className="definition"><Icon name="info" />Both charts use the same scale. New counts the first appearance of a template across all batches. Later occurrences count as repeats.</p>
      <div className="explore">
        <h2>Explore the sample</h2>
        <button type="button" onClick={() => downloadSelection(row)}>
          <Icon name="download" />Export filtered CSV
        </button>
      </div>
      <Comparison data={data} row={row} setBatch={setBatch} setBand={setBand} />
      <section className="card pipeline" aria-labelledby="pipeline-title">
        <h2 id="pipeline-title">Offline pipeline <small>All batches · All risk bands</small></h2>
        <p className="balance"><Icon name="check" />Pipeline reconciliation</p>
        <p>{data.intake.inputs} inputs = {data.intake.rejected} rejected + {data.intake.replayed} replays + {full.accepted} accepted</p>
        <p>{full.accepted} accepted = {full.distinct} distinct templates + {full.repeats} repeats</p>
        <p className="distinction">A replay has an already processed source ID and is skipped. A repeated template has a new ID with the same normalised masked text and counts as an accepted record.</p>
        <ol>
          <li>
            <Icon name="data" />
            <details>
              <summary>Bronze <span>{data.intake.inputs} rows read · {data.intake.rejected} rejected</span></summary>
              <p>Validate required batch fields and separate rejected rows before processing.</p>
            </details>
          </li>
          <li>
            <Icon name="layers" />
            <details>
              <summary>Silver <span>{full.accepted} accepted · {data.intake.replayed} replayed IDs skipped</span></summary>
              <p>Mask identifiers, skip completed IDs and group templates by normalised masked text in batch order.</p>
            </details>
          </li>
          <li>
            <Icon name="chart" />
            <details>
              <summary>Gold <span>{full.distinct} templates · {full.repeats} repeats</span></summary>
              <p>Check the totals and publish only aggregate counts for each filter combination.</p>
            </details>
          </li>
        </ol>
        <a className="jump" href="/#technology">How the pipeline works <Icon name="right" /></a>
      </section>
    </>
  );
}

export function Analytics() {
  const [attempt, setAttempt] = useState(0);
  const [data, setData] = useState<Snapshot | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const title = document.title;
    document.title = "ScamShield AI | Analytics";
    let current = true;
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 10000);
    loadSnapshot(controller.signal)
      .then(snapshot => { if (current) setData(snapshot); })
      .catch(() => { if (current) setFailed(true); })
      .finally(() => window.clearTimeout(timeout));
    return () => {
      document.title = title;
      current = false;
      window.clearTimeout(timeout);
      controller.abort();
    };
  }, [attempt]);

  return (
    <div className="wrap dashboard">
      <p className="eyebrow">Synthetic data — demo only</p>
      <div className="dashboard-title">
        <h1>Message analytics</h1>
      </div>
      <p className="subtitle">Live checks are excluded. No risk band confirms that a message is safe.</p>
      {failed ? <div className="card feedback" role="alert">
        <p>Demo data is unavailable. You can still <a href="/">check a message</a>.</p>
        <button type="button" onClick={() => { setFailed(false); setAttempt(n => n + 1); }}>Retry</button>
      </div> : data ? <Dashboard data={data} /> : <p className="card feedback" role="status">
        <span className="spinner" aria-hidden="true" />Loading demo analytics…
      </p>}
    </div>
  );
}
