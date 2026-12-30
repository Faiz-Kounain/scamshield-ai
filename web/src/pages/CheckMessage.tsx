import { useEffect, useRef, useState, type FormEvent } from "react";
import { flushSync } from "react-dom";
import { Icon, type IconName } from "../components/Icon";
import { Hero } from "../components/Hero";
import { Helpline } from "../components/Reporting";
import { Result } from "../components/Result";
import { analyze, limit, prepare, type Analysis } from "../analysis";

const examples: { label: string; icon: IconName; text: string }[] = [
  { label: "Bank alert", icon: "bank", text: "Your account will be frozen. Please share your OTP with support to restore access." },
  { label: "Parcel delivery", icon: "parcel", text: "Please pay a delivery fee for the parcel." },
  { label: "Job offer", icon: "job", text: "Congratulations! Pay the registration fee before your interview." },
];

type State = { status: "idle" | "pending" }
  | { status: "error"; message: string; invalid: boolean }
  | { status: "complete"; data: Analysis };

export function CheckMessage() {
  const [message, setMessage] = useState("");
  const [state, setState] = useState<State>({ status: "idle" });
  const input = useRef<HTMLTextAreaElement>(null);
  const active = useRef<AbortController | null>(null);
  const { text, count, error } = prepare(message);
  const tooLong = count > limit;
  const pending = state.status === "pending";
  const invalid = tooLong || (state.status === "error" && state.invalid);

  function cancel() {
    active.current?.abort();
    active.current = null;
  }

  function edit(value: string) {
    cancel();
    setState({ status: "idle" });
    setMessage(value);
  }

  useEffect(() => {
    // Discard sensitive state even when the browser restores a cached document.
    const reset = () => flushSync(() => edit(""));
    window.addEventListener("pagehide", reset);
    return () => {
      cancel();
      window.removeEventListener("pagehide", reset);
    };
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (active.current) return;
    if (error) {
      setState({ status: "error", message: error, invalid: true });
      input.current?.focus();
      return;
    }
    const request = new AbortController();
    active.current = request;
    setState({ status: "pending" });
    const timeout = window.setTimeout(() => {
      if (active.current === request) {
        cancel();
        setState({ status: "error", message: "The check timed out. Please try again.", invalid: false });
      }
    }, 15000);
    const outcome = await analyze(text, request.signal);
    window.clearTimeout(timeout);
    // Identity also protects against late responses from transports that ignore abort.
    if (active.current !== request) return;
    active.current = null;
    setState("result" in outcome
      ? { status: "complete", data: outcome.result }
      : { status: "error", message: outcome.error, invalid: false });
  }

  function restart() {
    flushSync(() => edit(""));
    input.current?.focus({ preventScroll: true });
    input.current?.scrollIntoView?.({ block: "center" });
  }

  const checker = (
    <section className="card checker" aria-labelledby="checker-title">
      <h2 id="checker-title"><Icon name="message" />Check a message</h2>
      <div className="prototype" role="note" id="prototype">
        <p><strong><a href="#faq">Educational prototype</a></strong> Use fictional examples only. This checker can miss scams
          or flag legitimate messages by mistake. Always <a href="#safety">verify independently</a> before acting.</p>
      </div>
      <form onSubmit={submit} autoComplete="off" method="post">
        <label className="sr-only" htmlFor="message">Your message</label>
        <div className="editor">
          <textarea ref={input} id="message" rows={4} value={message} autoComplete="off" spellCheck={false}
            autoCorrect="off" translate="no" autoCapitalize="off" dir="auto" lang="en"
            placeholder="Paste a fictional SMS, WhatsApp message or email…"
            aria-invalid={invalid} aria-describedby="prototype privacy counter error"
            onChange={e => edit(e.currentTarget.value)} />
          <span id="counter">{count.toLocaleString("en-US")} / 2,000</span>
        </div>
        <p id="privacy"><Icon name="lock" />Remove names, phone numbers, passwords, OTPs and account details first.</p>
        <div id="error" role="alert">{tooLong ? error : state.status === "error" && state.message}</div>
        <div className="actions">
          <button className="primary" type="submit" disabled={pending}>
            {pending ? <span className="spinner" /> : <Icon name="scan" />}
            {pending ? "Analyzing…" : "Analyze message"}
          </button>
          <button type="button" className="clear" onClick={restart}>
            <Icon name="clear" />Clear
          </button>
        </div>
        <span className="sr-only" role="status">{pending ? "Analyzing message…" : ""}</span>
      </form>
    {state.status === "complete" && <Result data={state.data} onRestart={restart} />}
      <div className="samples">
        <h3>Try an example</h3>
        <div>
          {examples.map(example => (
            <button key={example.label} type="button" onClick={() => {
              edit(example.text);
              input.current?.focus();
            }}>
              <Icon name={example.icon} />{example.label}
            </button>
          ))}
        </div>
      </div>
    </section>
  );

  return (
    <div className="hero">
      <div className="wrap workspace">
        <div className="checker-intro">
          <Hero />
          <Helpline />
        </div>
        {checker}
      </div>
    </div>
  );
}
