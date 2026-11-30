import { test, expect } from "@playwright/test";

// cenario: faixa dos agentes fica entre os diferenciais e as entregas
test("faixa dos agentes fica entre os diferenciais e as entregas", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 800 });
  await page.goto("/");
  const strip = page.locator("[data-agent-strip]");
  for (const name of ["Claude", "Codex", "Gemini", "Antigravity", "GitHub Copilot", "Cursor", "Windsurf", "Kimi", "Qwen", "DeepSeek", "opencode"]) {
    await expect(strip.getByRole("button", { name, exact: true })).toBeVisible();
  }
  // Vem depois do card de diferencial sobre manual e vídeo, antes do título das entregas, e fica no meio da tela.
  const topo = async (alvo: ReturnType<typeof page.locator>) => alvo.evaluate((el) => el.getBoundingClientRect().top);
  const faixa = await topo(strip);
  expect(await topo(page.getByText("Manual, vídeo e slides saem do repositório"))).toBeLessThan(faixa);
  expect(await topo(page.getByRole("heading", { name: /um roteiro, quatro entregas/i }))).toBeGreaterThan(faixa);
  const lista = (await strip.getByRole("list").boundingBox())!;
  const largura = await page.evaluate(() => document.documentElement.clientWidth);
  expect(Math.abs(lista.x + lista.width / 2 - largura / 2)).toBeLessThan(2);
});

// cenario: hover num logo mostra o nome do agente
test("hover num logo mostra o nome do agente", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 800 });
  await page.goto("/");
  const strip = page.locator("[data-agent-strip]");
  const texto = strip.locator("[data-agent-name]");
  await expect(texto).toHaveText("seu agente de IA");
  await strip.getByRole("button", { name: "Codex" }).hover();
  await expect(texto).toHaveText("Codex");
  await page.mouse.move(2, 2);
  await expect(texto).toHaveText("seu agente de IA");
});

// cenario: logo tem o mesmo hover do GitHub do header
test("logo tem o mesmo hover do GitHub do header", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 800 });
  await page.goto("/");
  const github = page.locator("header").getByRole("link", { name: "GitHub" }).first();
  const logo = page.locator("[data-agent-strip]").getByRole("button", { name: "Claude" });
  const outro = page.locator("[data-agent-strip]").getByRole("button", { name: "Codex" });
  const estilo = (el: Element) => {
    const s = getComputedStyle(el);
    return [s.color, s.backgroundColor, s.borderTopWidth, s.opacity].join("|");
  };
  await github.hover();
  await page.waitForTimeout(400);
  const doGithub = await github.evaluate(estilo);
  const parado = await outro.evaluate(estilo);
  await logo.hover();
  await expect.poll(() => logo.evaluate(estilo)).toBe(doGithub);
  expect(await outro.evaluate(estilo)).toBe(parado);
});
