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

const result = {
  band: "High concern",
  cues: [{id:"otp_disclosure", excerpt:"otp", reason:"A code was requested."}],
  verificationStep: "Open the app directly.",
  uncertainty: "Sender unknown.",
  rulesVersion: "rules-v1",
};

test.each([
  null, {}, [], { ...result, band: "Safe" }, { ...result, cues: [] },
  { ...result, cues: [null] }, { ...result, cues: [...result.cues, ...result.cues] },
  { ...result, cues: [{...result.cues[0], excerpt: "a".repeat(121)}] },
  { ...result, uncertainty: " " }, { ...result, verificationStep: 5 },
  { ...result, rulesVersion: "unsupported" },
])("reject incompatible response %#", data => {
  expect(validAnalysis(data)).toBe(false);
});
