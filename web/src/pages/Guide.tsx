import { useEffect, useRef, useState } from "react";
import { Icon, type IconName } from "../components/Icon";
import { bands } from "../analysis";
import { loadSnapshot, total, type Snapshot } from "../analytics";

type Lesson = {
  icon: IconName;
  title: string;
  sign: string;
  example: string;
  action: string;
};

const lessons: Lesson[] = [
  {
    icon: "bank",
    title: "Banking & KYC",
    sign: "A sudden account freeze",
    example: "Your KYC expires tonight. Send a copy of your card to keep payments active.",
    action: "Open your bank’s app yourself and check for a pending identity update. A deadline can make you overlook who receives the documents.",
  },
  {
    icon: "lock",
    title: "OTPs & passwords",
    sign: "A support agent asks for a code",
    example: "Read me the login code so I can remove the new device.",
    action: "Keep the code private. Review signed-in devices through your account settings. A login code can let someone else sign in.",
  },
  {
    icon: "pay",
    title: "UPI & payments",
    sign: "A refund asks for approval",
    example: "Your order refund is waiting. Enter your UPI PIN to accept the transfer.",
    action: "Read the payment direction in your own app. A PIN can authorise money leaving your account. Check the original order for a refund.",
  },
  {
    icon: "job",
    title: "Employment",
    sign: "A fee before the interview",
    example: "You made the shortlist. Buy the interview pass from our coordinator today.",
    action: "Look up the vacancy on the employer’s careers page. Ask the listed recruitment team about fees before sending money.",
  },
  {
    icon: "trend",
    title: "Investments",
    sign: "Guaranteed returns",
    example: "Double your savings in a week. Transfer your deposit to the group admin.",
    action: "Treat guaranteed gains and personal payment accounts as warning signs. Check the operator’s registration through the regulator yourself.",
  },
  {
    icon: "parcel",
    title: "Delivery & impersonation",
    sign: "A courier asks for a small payment",
    example: "Address incomplete. Pay the correction charge using the link below.",
    action: "Check the tracking history from your original order. Even a small fee can lead to a form that collects card details.",
  },
  {
    icon: "tag",
    title: "Prize offers",
    sign: "A countdown to claim a reward",
    example: "You won a voucher. Only five minutes left to pay the activation fee.",
    action: "Open the retailer’s app separately and look for the promotion terms. A countdown can discourage checking the fee.",
  },
  {
    icon: "user",
    title: "Personal information",
    sign: "An identity check in a chat",
    example: "Send a selfie with your ID so we can renew your membership.",
    action: "Ask the membership office through an established contact which documents it needs and where to submit them securely.",
  },
];

function Library() {
  const [selected, select] = useState(0);
  const { title, sign, example, action } = lessons[selected];
  return <section className="wrap chapter" id="library" tabIndex={-1}>
    <p className="eyebrow">Scam awareness</p>
    <h2>Recognise common scams</h2>
    <div className="reader">
      <div className="topics" role="group" aria-label="Choose a scam category">
        {lessons.map(({ icon, title: name }, index) =>
          <button key={name} aria-pressed={selected === index} onClick={() => select(index)}>
            <Icon name={icon} />{name}<Icon name="right" />
          </button>)}
      </div>
      <article aria-live="polite" aria-atomic="true">
        <strong>{title}</strong>
        <h3>{sign}</h3>
        <blockquote><small>Fictional message</small>“{example}”</blockquote>
        <h4><Icon name="shield" />Check independently</h4>
        <p>{action}</p>
      </article>
    </div>
    <p className="fine">These lessons cover common tactics. Detection performance for each topic is unverified.</p>
  </section>;
}

function Preview() {
  const section = useRef<HTMLElement>(null);
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    if (!window.IntersectionObserver) return;
    const controller = new AbortController();
    let timer: number;
    let current = true;
    // Fetch the aggregate snapshot once when the preview enters view.
    const observer = new IntersectionObserver(entries => {
      if (!entries.some(entry => entry.isIntersecting)) return;
      observer.disconnect();
      timer = window.setTimeout(() => controller.abort(), 10000);
      loadSnapshot(controller.signal)
        .then(data => { if (current) setSnapshot(data); })
        .catch(() => { if (current) setFailed(true); })
        .finally(() => window.clearTimeout(timer));
    });
    if (section.current) observer.observe(section.current);
    return () => {
      observer.disconnect();
      current = false;
      clearTimeout(timer);
      controller.abort();
    };
  }, []);
  const sample = snapshot?.selections.find(row => row.batch === "all" && row.band === "all");
  return <section className="preview" ref={section}>
    <div className="wrap split chapter">
      <div>
        <p className="eyebrow">Synthetic data — demo only</p>
        <h2>Explore message patterns</h2>
        <p>Compare risk bands and repeat templates across fictional batches. Live submissions are excluded.</p>
        <a className="jump" href="/analytics">Open dashboard <Icon name="right" /></a>
      </div>
      <div className="sample-space">
        {!sample && <p role="status">{failed || typeof IntersectionObserver === "undefined"
          ? "Preview unavailable. Open the dashboard to retry." : "Loading sample…"}</p>}
        <div className={sample ? "breakdown" : "placeholder"} aria-hidden={!sample}>
          <h3>Risk bands <span>{sample?.accepted ?? "…"} demo messages</span></h3>
          {bands.map(band => {
            const count = sample ? total(sample.by_band[band]) : 0;
            return <div key={band}>{band}
              <span aria-hidden="true"><i style={{width: (sample?.accepted ? count / sample.accepted * 100 : 0) + "%"}} /></span>
              <strong>{count}</strong>
            </div>;
          })}
        </div>
      </div>
    </div>
  </section>;
}

type Stage = [IconName, string, string];

function Lane({ name, nodes }: { name: string; nodes: Stage[] }) {
  return <div className="lane">
    <h3>{name}</h3>
    <ol>
      {nodes.map(([icon, title, detail]) => <li key={title}>
        <Icon name={icon} /><div><strong>{title}</strong><span>{detail}</span></div>
      </li>)}
    </ol>
  </div>;
}

function Architecture() {
  return <figure className="architecture">
    <Lane name="Message check · transient" nodes={[
      ["message", "React → FastAPI", "Submit one message for validation"],
      ["lock", "Privacy masking", "Mask identifiers, then normalise case and spacing"],
      ["scan", "Rules-v5", "Classify risk in context and generate evidence from matched cues"],
      ["shield", "Result in React", "Show the band, evidence, uncertainty and independent verification guidance"],
    ]} />
    <figcaption><Icon name="lock" />Live checks never enter the synthetic pipeline.</figcaption>
    <Lane name="Offline analytics · synthetic only" nodes={[
      ["data", "Bronze", "Validate fictional batch rows"],
      ["layers", "Silver", "Mask text, skip replayed IDs and group templates"],
      ["chart", "Gold", "Reconcile counts and publish aggregate JSON"],
      ["trend", "Dashboard", "Filter the validated synthetic totals"],
    ]} />
  </figure>;
}

export function Guide() {
  return <>
    <Library />
    <Preview />
    <section className="wrap chapter split" id="safety" tabIndex={-1}>
      <div>
        <p className="eyebrow">Safety centre</p>
        <h2>Check before acting</h2>
        <p>If you lost money to fraud, call 1930 immediately. Report the loss before checking the message.</p>
        <a className="jump" href="#reporting">Reporting options in India <Icon name="right" /></a>
      </div>
      <ol className="advice">
        <li><h3>Pause the conversation</h3>Leave links and attachments unopened. Keep codes, PINs and identity documents private.</li>
        <li><h3>Choose a separate channel</h3>Open the usual app yourself or call a number you already have. Ignore contact details in the request.</li>
        <li><h3>Confirm the details</h3>Check who will receive the money, what it covers and whether you initiated the request.</li>
      </ol>
    </section>
    <section className="method" id="technology" tabIndex={-1}>
      <div className="wrap chapter">
        <p className="eyebrow">Technology &amp; methodology</p>
        <h2>How the message check works</h2>
        <p>The checker applies a fixed set of rules to one message at a time. Each step runs inside this application.</p>
        <Architecture />
        <div className="flow">
          <div>
            <Icon name="lock" />
            <h3>Mask sensitive text</h3>
            <p>The React form sends your example to FastAPI. Python masks common identifiers and link parameters. Remove personal details before submitting, since masking can miss them.</p>
          </div>
          <div>
            <Icon name="scan" />
            <h3>Read the request</h3>
            <p>Fixed rules examine wording and context, including negation and conditions. A payment tied to a job can carry more weight than a fee mentioned in passing.</p>
          </div>
          <div>
            <Icon name="shield" />
            <h3>Explain the outcome</h3>
            <p>Matched cues support the risk band and a verification step. The checker cannot authenticate a sender, inspect a destination or establish intent.</p>
          </div>
        </div>
        <details><summary>What do the three risk bands mean?</summary>
          <p><b>{bands[0]}</b> indicates strong warning signs. <b>{bands[1]}</b> calls for an independent check of a possible risk. <b>{bands[2]}</b> means the text provides too little evidence. Any band can be wrong.</p>
        </details>
        <details><summary>How does the offline pipeline handle repeats?</summary>
          <p>Python and SQLite process synthetic batches separately. Bronze validates incoming rows. Silver skips completed source IDs and groups masked texts by normalised fingerprints. Gold publishes aggregate JSON after the counts reconcile. Replaying completed records leaves the totals stable.</p>
        </details>
        <details><summary>Can I reproduce the results?</summary>
          <p>The same message and rule version produce the same analysis. The pipeline uses a fixed batch order to determine the first occurrence of each template. Its dashboard counts describe only those fixtures.</p>
        </details>
      </div>
    </section>
    <section className="wrap chapter split" id="faq" tabIndex={-1}>
      <div><p className="eyebrow">FAQ</p><h2>Common questions</h2></div>
      <div>
        <details>
          <summary>Where does my message go?</summary>
          <p>The checker processes text temporarily on the app’s server. It keeps submissions out of browser storage, application logs and analytics. Use fictional text only.</p>
        </details>
        <details>
          <summary>Does the checker use a trained AI model?</summary>
          <p>It uses deterministic rules and reviewed guidance. There is no trained classifier, language model or external reputation lookup in the checking path.</p>
        </details>
        <details>
          <summary>How reliable is the prototype?</summary>
          <p>The previous rules-v4 version flagged 12 of 20 synthetic scams as High concern, below the required 18. The rules-v5 candidate still needs independent acceptance. Real-world accuracy is unknown.</p>
        </details>
        <details>
          <summary>Which languages can I try?</summary>
          <p>Start with short English examples. The rules recognise some Romanised Hindi phrases. Mixed-language messages can be misread.</p>
        </details>
      </div>
    </section>
  </>;
}
