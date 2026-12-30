import { Flag, Icon } from "./Icon";

export function Helpline() {
  return (
    <div className="emergency">
      <Icon name="phone" />
      <div><strong>Lost money? Call <a href="tel:1930">1930</a> immediately.</strong>
        <p>Don’t wait for a message check.</p>
      </div>
    </div>
  );
}

export function Reporting() {
  return (
    <aside aria-labelledby="reporting" className="wrap reporting">
      <h2 id="reporting" tabIndex={-1}><Flag />Report fraud in India</h2>
      <p className="hotline">For financial fraud, call 1930 immediately. Then file a complaint through the official portal.</p>
      <div className="route">
        <h3>Financial loss or other cybercrime</h3>
        <p>Use the portal for a formal complaint, including other cybercrime.</p>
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
