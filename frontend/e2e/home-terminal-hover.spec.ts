import { test, expect, type Page } from "@playwright/test";

// A posição vertical do terminal: o hover usa a propriedade `translate` do Tailwind.
async function conferirHover(page: Page, trilho: string) {
  await page.setViewportSize({ width: 1366, height: 800 });
  await page.goto("/");
  await page.locator(trilho).evaluate((el) => window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY + 40));
  const terminal = page.locator(`${trilho} [data-home-terminal]`).first();
  await expect(terminal).toBeVisible();
  // A mesma sombra escura do terminal da documentação.
  await expect(terminal).toHaveCSS("box-shadow", /rgba\(0, 0, 0, 0\.6\) 0px 0px 24px -8px/);
  await expect(terminal).toHaveCSS("transition-duration", "0.3s");
  await page.mouse.move(2, 2);
  await expect(terminal).toHaveCSS("translate", "none");
  // `hover` move o mouse de verdade: falha se outra camada cobrir o terminal.
  await terminal.hover();
  await expect(terminal).toHaveCSS("translate", "0px -4px");
  await page.mouse.move(2, 2);
  await expect(terminal).toHaveCSS("translate", "none");
}

// cenario: terminal do Como funciona sobe no hover
test("terminal do Como funciona sobe no hover", async ({ page }) => {
  await conferirHover(page, "[data-how-track]");
});

// cenario: terminal do O que o Sentry confere sobe no hover
test("terminal do O que o Sentry confere sobe no hover", async ({ page }) => {
  await conferirHover(page, "[data-cover-track]");
});
