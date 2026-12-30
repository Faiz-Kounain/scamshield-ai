import { expect, test } from "vitest";
import { prepare, validAnalysis } from "./analysis";

test.each(["", " ", "\t\r\n", "\u0085\u3000"])("reject blank input %#", value => {
  expect(prepare(value).error).toBeTruthy();
});

test("trim first and count code points including combining marks", () => {
  const text = "🙂".repeat(1998) + "a\u0301";
  expect(prepare("  " + text + "\u0085")).toEqual({text, count: 2000, error: ""});
  expect(prepare(text + "x").count).toBe(2001);
  expect(prepare(text + "x").error).toBeTruthy();
});

test.each(["\u200b\u2060", "\u0301\ufe0f", "\u3164\u2800", "ab\0", "\ud800"])(
  "reject invisible or invalid text %#", value => expect(prepare(value).error).toBeTruthy()
);

test("preserve joiners and multilingual letters", () => {
  const text = "क्\u200dष 👨‍👩‍👧 مرحبا";
  expect(prepare(text)).toEqual({text, count: Array.from(text).length, error: ""});
});

const result = {
  band: "High concern",
  cues: [{id:"otp_disclosure", excerpt:"otp", reason:"A code was requested."}],
  verificationStep: "Open the app directly.",
  uncertainty: "Sender unknown.",
  rulesVersion: "rules-v4",
};

test.each([
  "different account", "safe account", "card details", "card number",
  "security code", "security answer", "recovery key", "top up", "processing fee",
])("accept reviewed v4 phrase ID %s only for v4", id => {
  const response = { ...result, cues: [{ ...result.cues[0], id }] };
  expect(validAnalysis(response)).toBe(true);
  expect(validAnalysis({ ...response, rulesVersion: "contract-v1" })).toBe(false);
});

test.each(["rules-v5", "rules-v6"])("%s requires a bounded analysis summary and reviewed phrase IDs", (rulesVersion) => {
  const data = { ...result, rulesVersion, cues: [{ ...result.cues[0], id: "security code" }] };
  expect(validAnalysis(data)).toBe(false);
  expect(validAnalysis({ ...data, summary: "A private code could authorize a transaction." })).toBe(true);
  expect(validAnalysis({ ...data, summary: "x".repeat(241) })).toBe(false);
  expect(validAnalysis({ ...data, summary: " " })).toBe(false);
});

test.each([
  null, {}, [], { ...result, band: "Safe" }, { ...result, cues: [] },
  { ...result, cues: [null] }, { ...result, cues: [...result.cues, ...result.cues] },
  { ...result, cues: [{ ...result.cues[0], id: "unreviewed phrase" }] },
  { ...result, cues: [{...result.cues[0], excerpt: "a".repeat(121)}] },
  { ...result, uncertainty: " " }, { ...result, verificationStep: 5 },
  { ...result, rulesVersion: "unsupported" },
  { ...result, rulesVersion: "rules-v1" },
  { ...result, rulesVersion: "rules-v2" },
  { ...result, rulesVersion: "rules-v3" },
])("reject incompatible response %#", data => {
  expect(validAnalysis(data)).toBe(false);
});
