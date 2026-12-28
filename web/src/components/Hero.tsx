export function Hero() {
  return (
    <section className="hero" aria-labelledby="tagline">
      <div className="wrap">
        <div>
          <h1 id="tagline">Think before you <span>click.</span></h1>
          <p>Check an SMS, WhatsApp message or email for warning signs before you respond.</p>
        </div>
        <svg className="illustration" aria-hidden="true" viewBox="-140 0 680 208" fill="none">
          <defs>
            <linearGradient id="edge" x2=".8" y2="1">
              <stop stopColor="#63f0ca"/><stop offset=".5" stopColor="#0cb39c"/><stop offset="1" stopColor="#00695f"/>
            </linearGradient>
            <linearGradient id="face" x1=".2" x2=".7" y2="1">
              <stop stopColor="#11c6a4"/><stop offset="1" stopColor="#02736d"/>
            </linearGradient>
            <linearGradient id="paper" x2=".2" y2="1">
              <stop stopColor="white"/><stop offset="1" stopColor="#dffff7"/>
            </linearGradient>
            <linearGradient id="amber" x2=".3" y2="1">
              <stop stopColor="#ffcf71"/><stop offset="1" stopColor="#ff9045"/>
            </linearGradient>
            <filter id="shade" x="-50%" y="-50%" width="200%" height="220%">
              <feDropShadow dx="0" dy="7" stdDeviation="6" floodColor="#020e20" floodOpacity=".4"/>
            </filter>
            <path id="plate" d="M0-85 Q34-62 74-56 L74-10 Q74 51 0 87 Q-74 51-74-10 L-74-56 Q-34-62 0-85Z"/>
            <path id="circuit" d="M-130 56H-16L10 82H72M-100 105H-36L-8 133H110M-26 167H48L84 131H130M-34 26H68L96 54H161"/>
          </defs>
          <g stroke="#46cbbd" opacity=".42" strokeWidth="1.5">
            <use href="#circuit" />
            <use href="#circuit" transform="translate(408 208) scale(-1)" />
            <circle cx="204" cy="103" r="102" strokeDasharray="3 8" />
            <circle cx="204" cy="103" r="123" opacity=".45" />
          </g>
          <g fill="#5af4d7">
            <circle cx="-16" cy="56" r="3.5" /><circle cx="48" cy="167" r="3.5" />
            <circle cx="444" cy="103" r="3.5" /><circle cx="340" cy="182" r="3.5" />
            <circle cx="68" cy="26" r="3.5" /><circle cx="398" cy="126" r="3.5" />
          </g>
          <g filter="url(#shade)" transform="translate(13 65) rotate(-8)">
            <path d="M0 16Q0 0 16 0H88Q104 0 104 16V47Q104 63 88 63H42L20 78V63H16Q0 63 0 47Z" fill="url(#paper)" stroke="#b5e6df" strokeWidth="2"/>
            <g fill="#128b80"><circle cx="29" cy="32" r="5"/><circle cx="49" cy="32" r="5"/><circle cx="69" cy="32" r="5"/></g>
          </g>
          <g transform="translate(204 103)" filter="url(#shade)" strokeLinejoin="round">
            <use href="#plate" fill="#02615e" stroke="#02615e" strokeWidth="7" transform="translate(4 4)"/>
            <use href="#plate" fill="url(#edge)" stroke="#70e7cd" strokeWidth="4"/>
            <use href="#plate" transform="scale(.87)" fill="url(#face)" stroke="#00796e" strokeWidth="2"/>
            <path d="M0-73Q-28-54-64-48V-9Q-64 46 0 75Z" fill="white" opacity=".13"/>
            <path d="m-31-2 21 21 40-46" stroke="#005c58" strokeWidth="16" strokeLinecap="round" opacity=".3" transform="translate(1 4)"/>
            <path d="m-31-2 21 21 40-46" stroke="white" strokeWidth="15" strokeLinecap="round"/>
          </g>
          <g transform="translate(295 99) rotate(8)" filter="url(#shade)">
            <rect width="83" height="57" rx="10" fill="#a8e9de" stroke="#76d2c1" strokeWidth="2"/>
            <path d="M2 51 36 24Q41 20 47 24L81 51Q78 57 73 57H10Q5 57 2 51" fill="url(#paper)"/>
            <path d="M0 10Q0 0 10 0H73Q83 0 83 10L48 35Q42 39 35 35Z" fill="white" stroke="#b1e8de" strokeWidth="2"/>
          </g>
          <g transform="translate(293 42) rotate(6)" filter="url(#shade)">
            <path d="M-6-23Q0-33 6-23L31 18Q36 28 24 28H-24Q-36 28-31 18Z" fill="url(#amber)" stroke="#ffb24a" strokeWidth="2"/>
            <path d="M0-8V7m0 10v.1" stroke="#6c3815" strokeWidth="6" strokeLinecap="round"/>
          </g>
        </svg>
      </div>
    </section>
  );
}
