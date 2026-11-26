import { test, expect, type Locator } from "@playwright/test";

async function conferirMoldura(terminal: Locator) {
  await expect(terminal).toHaveCSS("background-color", "rgb(31, 31, 33)");
  // as bolinhas coloridas: vermelha, amarela e verde
  for (const [i, cor] of ["rgb(255, 95, 86)", "rgb(255, 189, 46)", "rgb(39, 201, 63)"].entries()) {
    await expect(terminal.locator('[aria-hidden="true"] > span.rounded-full').nth(i)).toHaveCSS("background-color", cor);
  }
  const nome = terminal.locator("[data-terminal-title]");
  await expect(nome).toHaveCSS("color", "rgb(255, 255, 255)");
  // o nome fica perto da última bolinha, e não no centro da janela
  const verde = (await terminal.locator('[aria-hidden="true"] > span.rounded-full').nth(2).boundingBox())!;
  const caixa = (await nome.boundingBox())!;
  expect(caixa.x - (verde.x + verde.width)).toBeGreaterThan(0);
  expect(caixa.x - (verde.x + verde.width)).toBeLessThanOrEqual(16);
}

// cenario: terminais da home usam a nova moldura com o nome da pasta
test("terminais da home usam a nova moldura com o nome da pasta", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 800 });
  await page.goto("/");
  for (const trilho of ["[data-how-track]", "[data-cover-track]"]) {
    const terminal = page.locator(`${trilho} [data-terminal]`).first();
    await conferirMoldura(terminal);
    await expect(terminal.locator("[data-terminal-title]")).toHaveText("../.sentry/");
  }
});

// cenario: todos os terminais da documentacao usam a nova moldura
test("todos os terminais da documentação usam a nova moldura", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 800 });
  let total = 0;
  for (const aba of ["start", "setup", "workflow", "videos", "commands", "papers"]) {
    await page.goto(`/docs?tab=${aba}`);
    await expect(page.locator("main svg").first()).toBeAttached();
    const terminais = page.locator("main [data-terminal]");
    for (let i = 0; i < (await terminais.count()); i++) {
      await conferirMoldura(terminais.nth(i));
      // quem se chamava só "sentry" passa a mostrar a pasta
      await expect(terminais.nth(i).locator("[data-terminal-title]")).not.toHaveText("sentry");
      total++;
    }
  }
  expect(total).toBeGreaterThan(8);
});
