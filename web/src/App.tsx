import { Flag, Icon } from "./components/Icon";
import { Hero } from "./components/Hero";
import { Reporting } from "./components/Reporting";
import { CheckMessage } from "./pages/CheckMessage";
import { Analytics } from "./pages/Analytics";
import "./analytics.css";

export function App() {
  const analytics = typeof location !== "undefined" && location.pathname === "/analytics";
  return (
    <>
      <a className="skip" href="#main">Skip to main content</a>
      <header>
        <div className="wrap top">
          <a className="brand" href="/" aria-label="ScamShield AI home">
            <svg aria-hidden="true" width="37" height="42" viewBox="0 0 38 42">
              <path fill="#29dfc1" d="M19 0Q27 6 37 7v12q0 14-18 23Q1 33 1 19V7Q11 6 19 0" />
              <path fill="#007f79" d="M19 4q6 4 14 6v9q0 11-14 18Q5 30 5 19v-9Q13 8 19 4Z"/>
              <path fill="#005c61" d="M19 4q6 4 14 6v9q0 11-14 18Z"/>
              <path d="m11 19 5 5 11-12" stroke="white" strokeWidth="3.5" fill="none" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            ScamShield<span>AI</span>
          </a>
          <nav aria-label="Main">
            <a href="/" aria-current={!analytics ? "page" : undefined}><Icon name="message" />Check a message</a>
            <a href="/analytics" aria-current={analytics ? "page" : undefined}><Icon name="chart" />Analytics</a>
          </nav>
          <a className="india" href={analytics ? "/#reporting" : "#reporting"}><Flag /> India reporting</a>
        </div>
      </header>
      <main id="main">
        {analytics ? <Analytics /> : <>
          <Hero />
          <div className="wrap layout">
            <Reporting />
            <CheckMessage />
          </div>
        </>}
      </main>
      <footer className="wrap"><Icon name="shield" /> ScamShield AI <span>·</span> Think before you click.</footer>
    </>
  );
}
