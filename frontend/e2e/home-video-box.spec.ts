import { test, expect, type Page } from "@playwright/test";

const ZERO_IA = "Zero chamada de IA no veredito";
const ENTREGAS = "Manual, vídeo e slides saem do repositório";

/** Os cards de "Por que o Sentry": a home tem outros cards com o mesmo visual. */
const diferenciais = (page: Page, titulo = "Por que o Sentry") =>
  page.locator("section", { has: page.getByRole("heading", { name: titulo }) }).locator(".glow-card");

// cenario: a box dos videos aparece depois de zero chamada de IA
test("a box dos vídeos aparece depois de zero chamada de IA", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/");
  const cards = diferenciais(page);
  expect((await cards.locator("h3").allTextContents()).slice(-2)).toEqual([ZERO_IA, ENTREGAS]);
  // a ressalva de IA fica no card do veredito; os comandos, no das entregas
  const veredito = cards.filter({ hasText: ZERO_IA });
  await expect(veredito).toContainText("usam o agente");
  await expect(veredito).toContainText("só quando você pede");
  const entregas = cards.filter({ hasText: ENTREGAS });
  for (const trecho of ["sentry manual", "sentry training", "sentry slides", "sentry promo", "só o veredito certifica"]) {
    await expect(entregas).toContainText(trecho);
  }
});

// cenario: com seis boxes o grid fica em tres fileiras com a ultima inteira
test("com seis boxes o grid fica em três fileiras, com a última inteira", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/");
  await expect(diferenciais(page)).toHaveCount(6);
  // posições do layout, sem o deslocamento da entrada animada
  await page.addStyleTag({ content: 'main [style*="opacity"]{opacity:1!important;transform:none!important}' });
  const caixas = await diferenciais(page).evaluateAll((els) =>
    els.map((el) => {
      const r = el.getBoundingClientRect();
      return { y: Math.round(r.top + window.scrollY), width: Math.round(r.width) };
    }),
  );
  const fileiras = [...new Set(caixas.map((c) => c.y))].sort((a, b) => a - b).map((y) => caixas.filter((c) => c.y === y));
  expect(fileiras.map((f) => f.length)).toEqual([3, 2, 1]);
  for (const fileira of fileiras) {
    const larguras = fileira.map((c) => c.width);
    expect(Math.max(...larguras) - Math.min(...larguras)).toBeLessThanOrEqual(2);
  }
  expect(fileiras[2][0].width).toBeGreaterThan(fileiras[1][0].width * 1.9);
});

// cenario: em celular as boxes ficam em uma coluna
test("em celular as boxes ficam em uma coluna", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 800 });
  await page.goto("/");
  const cards = diferenciais(page);
  await expect(cards).toHaveCount(6);
  const xs = await cards.evaluateAll((els) => els.map((el) => Math.round(el.getBoundingClientRect().x)));
  expect(new Set(xs).size).toBe(1);
  const larguraDaPagina = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(larguraDaPagina).toBeLessThanOrEqual(375);
});

// cenario: no ingles a box e o video promocional ficam em ingles
test("no inglês a box e o vídeo promocional ficam em inglês", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/");
  await page.getByRole("button", { name: "Toggle language" }).click();
  const box = diferenciais(page, "Why Sentry").filter({ hasText: "Manual, video and slides come from the repository" });
  await expect(box).toBeVisible();
  await expect(box).toContainText("records the screen and captions every step");
  await expect(box).toContainText("only the verdict certifies");
  await expect(diferenciais(page, "Why Sentry").filter({ hasText: "Zero AI calls in the verdict" })).toContainText("only when you ask");
  const video = page.locator("#video video");
  await expect(video).toHaveAttribute("poster", "/video/poster-en.jpg");
  await expect(video.locator("source")).toHaveAttribute("src", "/video/sentry-en.mp4");
  await expect(page.locator("#video").getByRole("heading", { name: /promo video/i })).toBeVisible();
});
