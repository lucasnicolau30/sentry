import { test, expect } from "@playwright/test";

// cenario: site mostra o mesmo wordmark em degrade da CLI
test("o terminal do init na documentação mostra SENTRY em degradê do branco ao verde", async ({ page }) => {
  await page.goto("/docs");

  const topo = page.getByText("███████╗███████╗███╗   ██╗").first();
  const base = page.locator("p", { hasText: "╚══════╝╚══════╝╚═╝" }).first();
  await expect(topo).toBeVisible();
  await expect(base).toContainText(/v\d+\.\d+\.\d+/);

  const cor = (el: Element) => getComputedStyle(el).color;
  expect(await topo.evaluate(cor)).toBe("rgb(255, 255, 255)");
  expect(await base.evaluate(cor)).toBe("rgb(57, 255, 20)");
  await expect(page.getByText("██▀▀██▀▀██")).toHaveCount(0);
});
