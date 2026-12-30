import { useLayoutEffect, useRef } from "react";
import type { Analysis } from "../analysis";
import { Icon } from "./Icon";

const tones = {
  "High concern": "high",
  "Verify first": "verify",
  "Insufficient context": "unknown",
};

export function Result({ data, onRestart }: { data: Analysis; onRestart: () => void }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => {
    const title = heading.current;
    const panel = title?.closest("section");
    if (!title || !panel) return;
    title.focus({ preventScroll: true });
    // Keep the editor in view on tall screens. On shorter screens, reveal
    // the decision and next step together, leaving the controls in reach.
    const header = document.querySelector("header")?.getBoundingClientRect().bottom ?? 0;
    const bottom = panel.querySelector(".step")?.getBoundingClientRect().bottom ?? 0;
    if (panel.getBoundingClientRect().top < header || bottom > window.innerHeight) {
      panel.scrollIntoView?.({ block: "start", behavior: "instant" });
    }
  }, []);

  return (
    <section className={`result ${tones[data.band]}`} aria-labelledby="band">
      <div className="result-heading">
        <p className="eyebrow">Analysis result</p>
        <small>Educational prototype · {data.rulesVersion}</small>
      </div>
      <div className="result-summary">
        <h3 ref={heading} id="band" tabIndex={-1} aria-describedby={data.summary ? "analysis-summary uncertainty" : "uncertainty"}>
          <Icon name={data.band === "High concern" ? "alert" : "info"} />{data.band}
        </h3>
        {data.summary && <p id="analysis-summary">{data.summary}</p>}
      </div>
      <div className="findings">
        <div className="step">
          <h3><Icon name="shield" />How to verify independently</h3>
          <p>{data.verificationStep}</p>
          <a className="jump" href="#reporting">India reporting options <Icon name="right" /></a>
        </div>
        <div>
          <h3>What remains uncertain</h3>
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
                  <li key={cue.id}><mark>{cue.excerpt}</mark><span>{cue.reason}</span></li>
                ))}
              </ul>
            </>
          ) : !data.summary && <p>There’s too little information to judge the request.</p>}
        </div>
      </div>
      <button type="button" className="restart" onClick={onRestart}>
        <Icon name="reset" />Analyze another message
      </button>
    </section>
  );
}
