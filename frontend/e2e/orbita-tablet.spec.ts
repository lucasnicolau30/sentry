import { test, expect, type Page } from "@playwright/test";

async function irPara(page: Page, fracao: number) {
  await page.locator("[data-how-track]").evaluate((el, f) => {
    const r = el.getBoundingClientRect();
    window.scrollTo(0, r.top + window.scrollY + (r.height - window.innerHeight) * f);
  }, fracao);
}

const caixas = (page: Page, seletor: string) =>
  page.locator(seletor).evaluateAll((els) =>
    els.map((el) => {
      const r = el.getBoundingClientRect();
      return { x: Math.round(r.x), y: Math.round(r.y), r: Math.round(r.right), b: Math.round(r.bottom) };
    }),
  );

const CARDS = "[data-how-track] [data-command-card]";

/** A opacidade do fantasminha que acompanha a rolagem (o plano fixo, fora do <main> da hero). */
const fantasma = (page: Page) =>
  page.locator("div.fixed.pointer-events-none.will-change-transform").evaluate((el) => {
    const r = el.getBoundingClientRect();
    return { opacidade: Number(getComputedStyle(el).opacity), centro: r.x + r.width / 2, meio: r.y + r.height / 2 };
  });

// cenario: no tablet os cards orbitam o fantasminha
test("no tablet os cards orbitam o fantasminha", async ({ page }) => {
  await page.setViewportSize({ width: 768, height: 1024 });
  await page.goto("/");
  await expect(page.locator("[data-how-track]")).toHaveCount(1);
  await irPara(page, 0.3);
  await expect(page.locator(CARDS)).toHaveCount(9);
  const antes = await caixas(page, CARDS);
  await expect.poll(async () => JSON.stringify(await caixas(page, CARDS))).not.toBe(JSON.stringify(antes));
  expect(new Set(antes.map((c) => c.x)).size).toBeGreaterThan(3);
  // a órbita gira: em vários momentos, nenhum card sai pelos lados
  for (let i = 0; i < 6; i++) {
    await irPara(page, 0.15 + i * 0.07);
    await page.waitForTimeout(150);
    for (const c of await caixas(page, CARDS)) {
      expect(c.x).toBeGreaterThanOrEqual(0);
      expect(c.r).toBeLessThanOrEqual(768);
    }
  }
  // o fantasminha está visível no meio da órbita
  await irPara(page, 0.3);
  await expect.poll(async () => (await fantasma(page)).opacidade).toBe(1);
  const f = await fantasma(page);
  expect(Math.abs(f.centro - 384)).toBeLessThanOrEqual(4);
  expect(f.meio).toBeGreaterThan(300);
  expect(f.meio).toBeLessThan(850);
});

// cenario: no tablet a orbita termina numa grade que cabe na tela
test("no tablet a órbita termina numa grade que cabe na tela", async ({ page }) => {
  await page.setViewportSize({ width: 640, height: 900 });
  await page.goto("/");
  await irPara(page, 0.9);
  await expect.poll(async () => new Set((await caixas(page, CARDS)).map((c) => c.x)).size).toBe(3);
  for (const c of await caixas(page, CARDS)) {
    expect(c.x).toBeGreaterThanOrEqual(0);
    expect(c.r).toBeLessThanOrEqual(640);
    expect(c.y).toBeGreaterThanOrEqual(0);
    expect(c.b).toBeLessThanOrEqual(900);
  }
  await expect.poll(async () => (await fantasma(page)).opacidade).toBe(0);
  // depois que a seção solta, ele não volta por cima da grade
  await irPara(page, 1.3);
  await expect.poll(async () => (await fantasma(page)).opacidade).toBe(0);
  // o título seguinte vem logo abaixo da grade, sem buraco e sem passar por cima dela
  const grade = Math.max(...(await caixas(page, CARDS)).map((c) => c.b));
  const titulo = (await page.locator("[data-cover-track] h2").boundingBox())!;
  expect(titulo.y - grade).toBeGreaterThanOrEqual(60);
  expect(titulo.y - grade).toBeLessThanOrEqual(130);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(640);
});

// cenario: janela baixa fica com a grade parada
test("janela baixa fica com a grade parada", async ({ page }) => {
  await page.setViewportSize({ width: 844, height: 390 });
  await page.goto("/");
  await expect(page.locator("[data-how-grid]")).toHaveCount(1);
  await expect(page.locator("[data-how-track]")).toHaveCount(0);
});
