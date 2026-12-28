// @vitest-environment jsdom
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "../App";

const sample = {
  band: "High concern",
  cues: [{id: "otp_disclosure", excerpt: "otp", reason: "The message asks for a code."}],
  verificationStep: "Call a number on your card.",
  uncertainty: "Sender identity is unverified.",
  rulesVersion: "rules-v4",
};
const fetchMock = vi.fn<typeof fetch>();
let root: Root;
let input: HTMLTextAreaElement;
let submit: HTMLButtonElement;

beforeEach(() => {
  vi.stubGlobal("IS_REACT_ACT_ENVIRONMENT", true);
  vi.stubGlobal("fetch", fetchMock);
  document.body.replaceChildren(document.createElement("div"));
  root = createRoot(document.body.firstElementChild!);
  act(() => root.render(<App />));
  input = document.querySelector("textarea")!;
  submit = document.querySelector("button[type=submit]")!;
});

afterEach(() => {
  act(() => root.unmount());
  vi.unstubAllGlobals();
  vi.useRealTimers();
  fetchMock.mockReset();
});

function edit(value: string) {
  act(() => {
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value")!.set!.call(input, value);
    input.dispatchEvent(new Event("input", { bubbles: true }));
  });
}

async function send() {
  await act(async () => { submit.click(); });
}

function checkReports() {
  expect(document.querySelector("a[href='tel:1930']")).toBeTruthy();
  expect(document.querySelectorAll(".route a")).toHaveLength(2);
}

test("the editor describes the prototype limits before and after a validation error", async () => {
  const note = document.querySelector("#prototype")!;
  expect(note.compareDocumentPosition(input) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(input.getAttribute("aria-describedby")?.split(" ")).toEqual(
    expect.arrayContaining([note.id, "privacy", "counter", "error"]),
  );
  expect(note.textContent).toContain("Educational prototype");
  expect(note.textContent).toContain("Use fictional examples only");
  expect(note.textContent).toContain("miss scams or flag legitimate messages by mistake");
  expect(note.textContent).toContain("verify independently before acting");
  await send();
  expect(document.querySelector("#error")?.textContent).toBeTruthy();
  expect(note.isConnected).toBe(true);
  expect(fetchMock).not.toHaveBeenCalled();
});

test("blank and oversized submissions stay local", async () => {
  for (const message of ["", "   ", "🙂".repeat(2001)]) {
    edit(message);
    await send();
    expect(input.getAttribute("aria-invalid")).toBe("true");
    expect(document.activeElement).toBe(input);
    expect(document.querySelector("#error")?.textContent).toBeTruthy();
    checkReports();
  }
  expect(fetchMock).not.toHaveBeenCalled();
});

test("send only trimmed text to the same origin and keep the result transient", async () => {
  const text = "🙂".repeat(2000);
  edit(" " + text + " ");
  expect(document.querySelector("#counter")?.textContent).toBe("2,000 / 2,000");
  fetchMock.mockResolvedValue(Response.json(sample));
  await send();
  expect(fetchMock).toHaveBeenCalledWith("/api/analyze", expect.objectContaining({
    method:"POST", body:JSON.stringify({text}), credentials:"omit", redirect:"error",
    mode:"same-origin", cache:"no-store", referrerPolicy:"no-referrer",
  }));
  expect(document.activeElement?.id).toBe("band");
  act(() => window.dispatchEvent(new Event("pagehide")));
  expect(input.value).toBe("");
  expect(document.querySelector("#band")).toBeNull();
});

test.each(["High concern", "Verify first", "Insufficient context"])("displays %s and a trusted action", async band => {
  fetchMock.mockResolvedValue(Response.json({...sample, band, cues: band === "Insufficient context" ? [] : sample.cues}));
  edit("Please share your OTP");
  await send();
  expect(document.querySelector("#band")?.textContent).toContain(band);
  const result = document.querySelector(".result")!;
  expect(result.textContent).toContain(sample.verificationStep);
  expect(result.textContent).toContain(sample.uncertainty);
  expect(document.activeElement?.getAttribute("aria-describedby")).toBe("uncertainty");
  expect(result.querySelector("#uncertainty")?.textContent).toContain(
    band === "High concern" ? "do not prove fraud" : "does not mean the message is safe",
  );
  expect(result.textContent).toContain(sample.rulesVersion);
  if (band !== "Insufficient context") {
    expect(result.querySelector("mark")?.textContent).toBe("otp");
    expect(result.textContent).toContain(sample.cues[0].reason);
  }
  checkReports();
});

test("ignore a delayed success after another submission, even if abort is ignored", async () => {
  let finish!: (response: Response) => void;
  fetchMock.mockReturnValueOnce(new Promise<Response>(resolve => { finish = resolve; }));
  edit("First request");
  await send();
  expect(submit.disabled).toBe(true);
  expect(document.querySelector("[role=status]")?.textContent).toMatch(/Analyzing/);
  act(() => input.form!.requestSubmit());
  expect(fetchMock).toHaveBeenCalledTimes(1);
  edit("Second request");
  expect(fetchMock.mock.calls[0][1]?.signal?.aborted).toBe(true);
  fetchMock.mockResolvedValueOnce(Response.json({...sample, band:"Insufficient context", cues:[]}));
  await send();
  await act(async () => { finish(Response.json(sample)); });
  expect(document.querySelector("#band")?.textContent).toContain("Insufficient context");
});

test("clear discards pending errors and resets focus", async () => {
  let fail!: () => void;
  fetchMock.mockReturnValue(new Promise<Response>((_,reject) => { fail = () => reject(Error("private-seed")); }));
  edit("A request");
  await send();
  act(() => document.querySelector<HTMLButtonElement>(".clear")!.click());
  await act(async () => { fail(); });
  expect(input.value).toBe("");
  expect(document.activeElement).toBe(input);
  expect(submit.disabled).toBe(false);
  expect(document.querySelector("#error")?.textContent).toBe("");
});

test.each([400, 413, 415, 422, 429, 500, 503])("fixed failure for HTTP %i", async status => {
  fetchMock.mockResolvedValue(Response.json({detail:"private-seed"}, {status}));
  edit("Check a message");
  await send();
  const alert = document.querySelector("[role=alert]")!.textContent;
  expect(alert).toBeTruthy();
  expect(alert).not.toContain("private-seed");
  if (status === 429) expect(alert).toMatch(/minute/);
  if (status === 413) expect(alert).toMatch(/shorten/i);
  expect(submit.disabled).toBe(false);
  checkReports();
});

test.each([
  () => Promise.reject(Error("private-seed")),
  () => Promise.resolve(new Response("private-seed",{headers:{"content-type":"application/json"}})),
  () => Promise.resolve(Response.json({band:"High concern",cues:[]})),
  () => Promise.resolve(new Response("<b>private-seed</b>")),
])("safe failure and retry %#", async failure => {
  fetchMock.mockImplementationOnce(failure).mockResolvedValueOnce(Response.json(sample));
  edit("A request");
  await send();
  expect(document.querySelector("#error")?.textContent).toBeTruthy();
  expect(document.body.textContent).not.toContain("private-seed");
  checkReports();
  await send();
  expect(document.querySelector("#band")).toBeTruthy();
});

test("a timeout releases the form", async () => {
  vi.useFakeTimers();
  fetchMock.mockReturnValue(new Promise<Response>(() => {}));
  edit("A request");
  await send();
  act(() => vi.advanceTimersByTime(15000));
  expect(submit.disabled).toBe(false);
  expect(document.querySelector("#error")?.textContent).toMatch(/timed out/);
  checkReports();
});

test("markup and supplied destinations remain plain text", async () => {
  const snippet = '<img src="https://demo.invalid">';
  edit(snippet);
  fetchMock.mockResolvedValue(Response.json({
    ...sample, cues:[{...sample.cues[0],excerpt:snippet}], reporting:{complaintUrl:"https://demo.invalid"},
  }));
  await send();
  expect(document.querySelector("mark")?.textContent).toBe(snippet);
  expect(document.querySelector("img,a[href*='demo.invalid']")).toBeNull();
  checkReports();
});
