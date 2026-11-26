import { test, expect } from "@playwright/test";

// cenario: documentação sem ícones de traço próprios
test("documentação sem ícones de traço próprios", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 800 });
  for (const aba of ["start", "setup", "workflow", "videos", "commands", "papers"]) {
    await page.goto(`/docs?tab=${aba}`);
    await expect(page.locator("main svg").first()).toBeAttached();
    // Os ícones do Glow Outline são formas preenchidas: nenhum <svg> de conteúdo declara traço.
    await expect(page.locator("main svg[stroke], main svg [stroke]")).toHaveCount(0);
  }
});

// cenario: O que o Sentry confere termina com o check do Glow preenchido
test("O que o Sentry confere termina com o check do Glow preenchido", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 800 });
  await page.goto("/");
  const secao = page.locator("[data-cover-track]");
  const icone = secao.locator("li svg path").first();
  await expect(icone).not.toHaveAttribute("stroke", /.+/);
  await secao.evaluate((el) => window.scrollTo(0, el.getBoundingClientRect().bottom + window.scrollY - window.innerHeight));
  await expect(secao.getByText("100%")).toBeVisible();
  await expect(icone).toHaveCSS("fill", "rgb(57, 255, 20)");
});
