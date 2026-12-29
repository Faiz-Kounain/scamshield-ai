const paths = {
  download: "M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",
  menu: "M3 6h18M3 12h18M3 18h18",
  right: "M4 12h16m-6-6 6 6-6 6",
  trend: "M3 19 10 12l4 4 7-11m-7 0h7v7",
  tag: "M3 3h9l9 9-9 9-9-9Zm5 5h.1",
  user: "M16 8a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM4 21v-2a8 5 0 0 1 16 0v2Z",
  pay: "M2 5h20v14H2ZM2 10h20M6 15h3",
  reset: "M3 10a9 9 0 1 1 2 8M3 4v6h6",
  layers: "m2 7 10-5 10 5-10 5Zm0 5 10 5 10-5M2 17l10 5 10-5",
  data: "M3 6a9 4 0 1 0 18 0 9 4 0 1 0-18 0Zm0 0v12a9 4 0 0 0 18 0V6M3 12a9 4 0 0 0 18 0",
  sort: "M4 6h10M4 12h7M4 18h4m11-13v14m-4-4 4 4 4-4",
  message: "M21 12a9 9 0 0 1-13 8l-5 1 1-5a9 9 0 1 1 17-4ZM8 10h8m-8 4h5",
  chart: "M4 20V10m6 10V4m6 16v-7m5 7H2",
  arrow: "M6 18 18 6M7 6h11v11",
  scan: "M3 8V5a2 2 0 0 1 2-2h3m8 0h3a2 2 0 0 1 2 2v3m0 8v3a2 2 0 0 1-2 2h-3m-8 0H5a2 2 0 0 1-2-2v-3M3 12h18",
  clear: "M6 6l12 12M6 18 18 6",
  lock: "M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3m-4 5v2",
  phone: "M5 3h4l2 5-3 2a15 15 0 0 0 6 6l2-3 5 2v4q0 2-3 2C11 21 3 13 3 6q0-3 2-3Z",
  bank: "M2 9 12 3l10 6H2Zm3 3v6m5-6v6m4-6v6m5-6v6M2 21h20",
  parcel: "m3 7 9-5 9 5v10l-9 5-9-5Zm0 0 9 5 9-5m-9 5v10M7.5 4.5l9 5",
  job: "M3 7h18v13H3zM8 7V4h8v3m-13 5q9 4 18 0m-9 1v3",
  alert: "M10.3 4a2 2 0 0 1 3.4 0l8.1 14a2 2 0 0 1-1.7 3H3.9a2 2 0 0 1-1.7-3ZM12 9v5m0 3v.2",
  info: "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM12 11v6m0-10v.2",
  check: "m5 12 4 4L19 6",
  shield: "M12 2q4 3 9 4v5q0 7-9 11-9-4-9-11V6q5-1 9-4Zm-4 10 3 3 5-6",
  bulb: "M9 17c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9Zm1 4h4",
};

export type IconName = keyof typeof paths;

export function Icon({name}: {name: IconName}) {
  return <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none"
    stroke="currentColor" strokeWidth="1.85" strokeLinecap="round" strokeLinejoin="round">
    <path d={paths[name]} />
  </svg>;
}

export function Flag() {
  return <svg aria-hidden="true" width="23" height="16" viewBox="0 0 36 24">
    <path fill="#f99435" d="M0 0h36v8H0z" />
    <path fill="white" d="M0 8h36v8H0z" />
    <path fill="#168049" d="M0 16h36v8H0z" />
    <circle cx="18" cy="12" r="3.25" stroke="#194779" fill="none" />
    <path d="M18 9v6m-3-3h6m-5-2 4 4m-4 0 4-4" stroke="#194779" strokeWidth=".6" />
  </svg>;
}
