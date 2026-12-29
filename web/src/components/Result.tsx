import { useEffect, useRef } from "react";
import type { Analysis } from "../analysis";
import { Icon } from "./Icon";

const tones = {
  "High concern": "high",
  "Verify first": "verify",
  "Insufficient context": "unknown",
};

export function Result({ data }: { data: Analysis }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    heading.current?.focus();
  }, []);

  return (
    <section className={`result ${tones[data.band]}`} aria-labelledby="band">
      <div className="result-summary">
        <h2 ref={heading} id="band" tabIndex={-1} aria-describedby={data.summary ? "analysis-summary uncertainty" : "uncertainty"}>
          <Icon name={data.band === "High concern" ? "alert" : "info"} />{data.band}
        </h2>
        {data.summary && <p id="analysis-summary">{data.summary}</p>}
      </div>
      <p id="uncertainty">
        {data.uncertainty} {data.band === "High concern"
          ? "These warning signs do not prove fraud."
          : "This result does not mean the message is safe."}
      </p>
      {data.cues.length > 0 ? (
        <>
          <h3>What stood out</h3>
          <ul>
            {data.cues.map(cue => (
              <li key={cue.id}><mark>{cue.excerpt}</mark> {cue.reason}</li>
            ))}
          </ul>
        </>
      ) : !data.summary && <p>There’s too little information to judge the request.</p>}
      <div className="step">
        <h3><Icon name="shield" />How to verify independently</h3>
        <p>{data.verificationStep}</p>
      </div>
      <div className="result-end">
        <a href="#reporting">India reporting options</a>
        <small>Educational prototype · {data.rulesVersion}</small>
      </div>
    </section>
  );
}
