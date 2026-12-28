import { useEffect, useRef } from "react";
import { Flag, Icon } from "./Icon";

export function Reporting() {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    // A link from Analytics can arrive before React mounts the fragment target.
    if (window.location.hash === "#reporting") heading.current?.focus();
  }, []);

  return (
    <aside aria-labelledby="reporting" className="card reporting">
      <h2 ref={heading} id="reporting" tabIndex={-1}><Flag />Report fraud in India</h2>
      <div className="emergency">
        <Icon name="phone" />
        <div><strong>Lost money? Call <a href="tel:1930">1930</a> immediately.</strong>
          <p>Don’t wait for a message check.</p>
        </div>
      </div>
      <div className="route">
        <h3>Financial loss or other cybercrime</h3>
        <p>File a complaint through the official portal.</p>
        <a href="https://www.cybercrime.gov.in/" rel="noreferrer">National Cyber Crime Reporting Portal <Icon name="arrow" /></a>
      </div>
      <div className="route">
        <h3>Suspected fraud attempt</h3>
        <p>Report a suspicious call, SMS or WhatsApp message received in the last 30 days.</p>
        <a href="https://www.sancharsaathi.gov.in/" rel="noreferrer">Chakshu on Sanchar Saathi <Icon name="arrow" /></a>
      </div>
      <p className="note">You decide whether to file a report. ScamShield AI never submits one for you.</p>
    </aside>
  );
}
