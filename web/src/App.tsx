import { Flag, Icon } from "./components/Icon";
import { Reporting } from "./components/Reporting";
import { CheckMessage } from "./pages/CheckMessage";
import { Analytics } from "./pages/Analytics";
import { Guide } from "./pages/Guide";
import { useEffect, useState } from "react";
import "./analytics.css";
import "./product.css";

const repository = "https://github.com/Faiz-Kounain/scamshield-ai";
const sections = ["main", "library", "safety", "technology", "reporting"];

function useCurrentSection(analytics: boolean) {
  const [current, setCurrent] = useState(analytics ? "analytics" : "main");
  useEffect(() => {
    const header = document.querySelector("header")!;
    const main = document.querySelector("main")!;
    const targets = sections.map(id => document.getElementById(id)).filter(node => node !== null);
    function update() {
      const height = header.offsetHeight;
      if (analytics) return;
      const bottom = window.scrollY + innerHeight >= document.documentElement.scrollHeight - 1;
      const visible = targets.filter(node => node.getBoundingClientRect().top <= height + 40);
      setCurrent(bottom ? "reporting" : visible.at(-1)?.id ?? "main");
    }
    function measure() {
      document.documentElement.style.setProperty("--header-height", header.offsetHeight + "px");
      update();
    }
    const observer = window.ResizeObserver && new ResizeObserver(measure);
    observer?.observe(header);
    observer?.observe(main);
    measure();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", measure);
    return () => {
      observer?.disconnect();
      window.removeEventListener("scroll", update);
      window.removeEventListener("resize", measure);
      document.documentElement.style.removeProperty("--header-height");
    };
  }, [analytics]);
  return current;
}

export function App() {
  const analytics = typeof location !== "undefined" && location.pathname === "/analytics";
  const [open, setOpen] = useState(false);
  const [compact, setCompact] = useState(false);
  const current = useCurrentSection(analytics);
  const home = analytics ? "/" : "";
  useEffect(() => {
    const viewport = window.matchMedia?.("(max-width: 1040px)");
    function resize() {
      setCompact(Boolean(viewport?.matches));
      setOpen(false);
    }
    resize();
    viewport?.addEventListener("change", resize);
    const section = document.getElementById(location.hash.slice(1));
    // Cross-page links can resolve before React mounts their targets.
    if (section) {
      section.focus({ preventScroll: true });
      section.scrollIntoView?.({ block: "start" });
    }
    return () => viewport?.removeEventListener("change", resize);
  }, []);
  return (
    <>
      <a className="skip" href="#main">Skip to main content</a>
      <header onKeyDown={event => {
        if (event.key === "Escape" && open) {
          setOpen(false);
          event.currentTarget.querySelector<HTMLButtonElement>(".menu")?.focus();
        }
      }} onBlur={event => {
        if (!event.currentTarget.contains(event.relatedTarget)) setOpen(false);
      }}>
        <div className="wrap top">
          <a className="brand" href="/" aria-label="ScamShield AI home">
            <svg aria-hidden="true" width="36" height="40" viewBox="0 0 36 40" fill="none">
              <path d="M3 6 18 1l15 5v12c0 9-7 16-15 20L3 28l7-4 8 5c5-3 8-7 8-11V11L18 8 10 11v5l12 5" stroke="currentColor" strokeWidth="3" strokeLinejoin="round"/>
              <path fill="currentColor" d="m1 15 19 8-4 3-15-7z"/>
            </svg>
            ScamShield<span>AI</span>
          </a>
          <button className="menu" data-active={["library", "safety", "technology"].includes(current)} aria-label={open ? "Close menu" : "Open menu"} aria-expanded={open} aria-controls="navigation"
            onClick={() => setOpen(!open)}>{open ? "Close" : "Menu"}<Icon name={open ? "clear" : "menu"} /></button>
          <nav onClick={() => setOpen(false)} id="navigation" className={open ? "expanded" : ""} aria-label="Main">
            <a href={home + "#main"} aria-current={current === "main" ? "page" : undefined}>Message checker</a>
            <a href="/analytics" aria-current={analytics ? "page" : undefined}>Analytics</a>
            {(!compact || open) && <div className="sections">
              <a href={home + "#library"} aria-current={current === "library" ? "location" : undefined}>Scam library</a>
              <a href={home + "#safety"} aria-current={current === "safety" ? "location" : undefined}>Safety centre</a>
              <a href={home + "#technology"} aria-current={current === "technology" ? "location" : undefined}>How it works</a>
            </div>}
          </nav>
          <a className="india" onClick={() => setOpen(false)} aria-current={current === "reporting" ? "location" : undefined} href={home + "#reporting"}><Flag /> India reporting <Icon name="arrow" /></a>
        </div>
        {analytics && <div className="demo"><Icon name="data" />Synthetic demo data — not real-world statistics.</div>}
      </header>
      <main id="main" tabIndex={-1}>
        {analytics ? <Analytics /> : <>
          <CheckMessage />
          <Guide />
          <Reporting />
        </>}
      </main>
      <footer>
        <div className="wrap">
          <div><strong>ScamShield AI</strong><p>Educational prototype for practising message checks with fictional examples.</p><small>rules-v6 candidate</small></div>
          <div><strong>Product</strong><a href="/">Message checker</a><a href="/analytics">Synthetic dashboard</a></div>
          <div><strong>Learn</strong><a href={home + "#library"}>Scam awareness</a><a href={home + "#technology"}>Methodology</a><a href={home + "#faq"}>Common questions</a></div>
          <div><strong>Get help</strong><a href={home + "#safety"}>Safety checklist</a><a href={home + "#reporting"}>Reporting routes</a></div>
          <div><strong>Project</strong>
            <a href={repository} rel="noreferrer">GitHub repository <Icon name="arrow" /></a>
            <a href={repository + "/blob/main/docs/architecture.md"} rel="noreferrer">Technical documentation</a>
            <a href={repository + "/blob/main/docs/07-privacy-remediation.md"} rel="noreferrer">Privacy information</a>
            <a href={repository + "/blob/main/LICENSE"} rel="noreferrer">MIT license</a>
          </div>
        </div>
      </footer>
    </>
  );
}
