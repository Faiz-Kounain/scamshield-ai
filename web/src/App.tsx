import { Flag, Icon } from "./components/Icon";
import { Hero } from "./components/Hero";
import { Reporting } from "./components/Reporting";
import { CheckMessage } from "./pages/CheckMessage";

export function App() {
  const analytics = typeof location !== "undefined" && location.pathname === "/analytics";
  return (
    <>
      <a className="skip" href="#main">Skip to main content</a>
      <header>
        <div className="wrap top">
          <a className="brand" href="/" aria-label="ScamShield AI home">
            <svg aria-hidden="true" width="37" height="42" viewBox="0 0 38 42">
              <path fill="#0b3047" d="M19 0Q27 6 37 7v12q0 14-18 23Q1 33 1 19V7Q11 6 19 0" />
              <path fill="#008a79" d="M19 5q6 4 14 5v9q0 12-14 18Z"/>
              <path d="m10 19 6 6 12-13" stroke="#62f3cb" strokeWidth="4" fill="none" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            ScamShield<span>AI</span>
          </a>
          <nav aria-label="Main">
            <a href="/" aria-current={!analytics ? "page" : undefined}><Icon name="message" />Check a message</a>
            <a href="/analytics" aria-current={analytics ? "page" : undefined}><Icon name="chart" />Analytics</a>
          </nav>
          <a className="india" href="#reporting"><Flag /> India reporting</a>
        </div>
      </header>
      <main id="main">
        {!analytics && <Hero />}
        <div className="wrap layout">
          <Reporting />
          {analytics ? (
            <section className="card soon">
              <h1>Analytics</h1>
              <p>Synthetic data — demo only</p>
              <p>The dashboard is in development.</p>
              <a href="/">Check a message</a>
            </section>
          ) : <CheckMessage />}
        </div>
      </main>
      <footer className="wrap"><Icon name="shield" /> ScamShield AI <span>·</span> Think before you click.</footer>
    </>
  );
}
