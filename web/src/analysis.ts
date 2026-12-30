export const limit = 2000;

export function prepare(message: string) {
  // Unicode White_Space matches the server's trimming, including U+0085.
  const whitespace = /\p{White_Space}/u;
  let start = 0;
  let end = message.length;
  while (start < end && whitespace.test(message[start])) start++;
  while (end > start && whitespace.test(message[end - 1])) end--;
  const text = message.slice(start, end);
  let count = 0;
  for (const _point of text) count++;
  const visible = /[\p{L}\p{N}\p{P}\p{S}]/u.test(text.replace(/[\u115f\u1160\u2800\u3164\uffa0]/gu, ""));
  const invalid = /[\p{Cc}\p{Cs}]/u.test(text.replace(/\p{White_Space}/gu, ""));
  const error = !visible || invalid ? "Enter a message to analyze."
    : count > limit ? "Shorten the message to 2,000 characters or fewer." : "";
  return { text, count, error };
}

export const bands = ["High concern", "Verify first", "Insufficient context"] as const;
export type Band = typeof bands[number];
type Cue = { id: string; excerpt: string; reason: string };
type AnalysisRequest = { text: string };
export type Analysis = {
  band: Band;
  summary?: string;
  cues: Cue[];
  verificationStep: string;
  uncertainty: string;
  rulesVersion: string;
};

function record(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function short(value: unknown, max = 240): value is string {
  return typeof value === "string" && value.trim().length > 0 && Array.from(value).length <= max;
}

// These v4 wire IDs contain spaces. Keep other free-form strings out of cue IDs.
const phraseIds = new Set([
  "different account", "safe account", "card details", "card number",
  "security code", "security answer", "recovery key", "top up", "processing fee",
]);

function validCue(value: unknown, version: unknown): value is Cue {
  return record(value) && typeof value.id === "string"
    && (/^[a-z_]{1,48}$/.test(value.id) || ((version === "rules-v4" || version === "rules-v5" || version === "rules-v6") && phraseIds.has(value.id)))
    && short(value.excerpt, 120) && short(value.reason);
}

export function validAnalysis(data: unknown): data is Analysis {
  return record(data) && bands.some(band => band === data.band)
    && Array.isArray(data.cues) && data.cues.every(cue => validCue(cue, data.rulesVersion))
    && new Set(data.cues.map(c => c.id)).size === data.cues.length
    && (data.band !== "High concern" || data.cues.length > 0)
    && short(data.verificationStep) && short(data.uncertainty)
    && ((data.rulesVersion === "rules-v5" || data.rulesVersion === "rules-v6") ? short(data.summary)
      : (data.rulesVersion === "rules-v4" || data.rulesVersion === "contract-v1") && data.summary === undefined);
}

const errors: Record<number, string> = {
  400: "We couldn't read the request. Check your message and try again.",
  413: "The request is too large. Shorten the message and try again.",
  415: "We couldn't send this format. Reload the page and try again.",
  422: "Enter a message between 1 and 2,000 characters.",
  429: "Too many checks. Wait a minute before trying again.",
};

type Outcome = { result: Analysis } | { error: string };

export async function analyze(text: string, signal: AbortSignal): Promise<Outcome> {
  const body: AnalysisRequest = { text };
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal,
      cache: "no-store",
      credentials: "omit",
      redirect: "error",
      mode: "same-origin",
      referrerPolicy: "no-referrer",
    });
    if (!response.ok) {
      return { error: errors[response.status] ?? "Analysis is unavailable. Please try again later." };
    }
    if (response.headers.get("content-type")?.split(";")[0].trim() === "application/json") {
      const data: unknown = await response.json().catch(() => null);
      if (validAnalysis(data)) return { result: data };
    }
    return { error: "We couldn't read the analysis. Please try again." };
  } catch {
    return { error: "Couldn't reach the service. Check your connection and try again." };
  }
}
