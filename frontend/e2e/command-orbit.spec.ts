import { test, expect, type Page } from "@playwright/test";

/** Rola até uma fração da seção fixa. */
async function irPara(page: Page, fracao: number) {
  await page.locator("[data-how-track]").evaluate((el, f) => {
    const r = el.getBoundingClientRect();
    window.scrollTo(0, r.top + window.scrollY + (r.height - window.innerHeight) * f);
  }, fracao);
}

const posicoes = (page: Page) =>
  page.locator("[data-how-track] [data-command-card]").evaluateAll((els) =>
    els.map((el) => {
      const r = el.getBoundingClientRect();
      return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) };
    }),
  );

// cenario: os cards orbitam o fantasminha
test("os cards orbitam o fantasminha", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 800 });
  await page.goto("/");
  await irPara(page, 0.3);
  await expect(page.locator("[data-how-track] [data-command-card]")).toHaveCount(9);
  const antes = await posicoes(page);
  // a órbita anda sozinha, sem rolar
  await expect.poll(async () => JSON.stringify(await posicoes(page))).not.toBe(JSON.stringify(antes));
  // e não é uma grade: cada card está numa altura ou coluna própria
  expect(new Set(antes.map((c) => c.x)).size).toBeGreaterThan(3);
});

// cenario: no fim da rolagem os cards formam uma grade de tres por tres
test("no fim da rolagem os cards formam uma grade de três por três", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 800 });
  await page.goto("/");
  await irPara(page, 0.9);
  await expect.poll(async () => new Set((await posicoes(page)).map((c) => c.x)).size).toBe(3);
  const grade = await posicoes(page);
  expect(new Set(grade.map((c) => c.y)).size).toBe(3);
  // a grade inteira cabe na janela
  for (const c of grade) {
    expect(c.y).toBeGreaterThanOrEqual(0);
    expect(c.y + c.h).toBeLessThanOrEqual(800);
    expect(c.x).toBeGreaterThanOrEqual(0);
    expect(c.x + c.w).toBeLessThanOrEqual(1366);
  }
  // o mesmo hover dos outros cards do site: o brilho na borda, sem nada cobrindo o conteúdo
  const card = page.locator("[data-how-track] [data-command-card] article").first();
  const brilho = () => card.evaluate((el) => getComputedStyle(el, "::after").opacity);
  await expect(card).toHaveClass(/glow-card/);
  await page.mouse.move(2, 2);
  await expect.poll(brilho).toBe("0");
  await card.hover();
  await expect.poll(brilho).toBe("1");
  await expect(card.locator("p.absolute")).toHaveCount(0);
});

// cenario: no celular os cards ficam numa coluna sem orbita
test("no celular os cards ficam numa coluna, sem órbita", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 800 });
  await page.goto("/");
  await expect(page.locator("[data-how-track]")).toHaveCount(0);
  const cards = page.locator("[data-how-grid] [data-command-card]");
  await expect(cards).toHaveCount(9);
  const xs = await cards.evaluateAll((els) => els.map((el) => Math.round(el.getBoundingClientRect().x)));
  expect(new Set(xs).size).toBe(1);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});
