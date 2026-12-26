import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import { App } from "./App";

test("India reporting is available without submitting a message", () => {
  const page = renderToStaticMarkup(<App />);
  expect(page).toContain('href="tel:1930"');
  expect(page).toContain('href="https://www.cybercrime.gov.in/"');
});
