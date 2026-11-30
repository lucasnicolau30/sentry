import { test, expect } from "@playwright/test";

// cenario: topo da documentação sem o brilho e sem os cantos verdes
test("topo da documentação sem o brilho e sem os cantos verdes", async ({ page }) => {
  await page.goto("/docs?tab=start");
  const hero = page.locator("[data-docs-hero]");
  await expect(hero.getByRole("heading", { level: 1 })).toBeVisible();
  // sem as linhas de fundo, que eram desenhadas num canvas
  await expect(hero.locator("canvas")).toHaveCount(0);
  await expect(hero.locator('[class*="blur-3xl"]')).toHaveCount(0);
  await expect(hero.locator('span[class*="border-[var(--accent)]"]')).toHaveCount(0);
});
