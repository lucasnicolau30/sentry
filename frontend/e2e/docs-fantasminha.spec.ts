import { test, expect } from "@playwright/test";

// cenario: site mostra o mesmo fantasminha da CLI
test("o terminal do init na documentação mostra o fantasminha branco com nome, versão e frase", async ({ page }) => {
  await page.goto("/docs");

  const nome = page.locator("p", { hasText: "Sentry" }).filter({ hasText: /v\d+\.\d+\.\d+/ }).first();
  await expect(nome).toBeVisible();
  await expect(nome).toContainText("▄██████▄");
  await expect(page.getByText("testes que provam o que o agente fez")).toBeVisible();
  await expect(page.getByText("██▀▀██▀▀██")).toBeVisible();

  // branco puro: a arte não usa mais as três faixas de verde do banner antigo
  const cor = await nome.evaluate((el) => getComputedStyle(el).color);
  expect(cor).toBe("rgb(255, 255, 255)");

  // e as letras grandes do figlet sumiram
  await expect(page.getByText("╚══════╝")).toHaveCount(0);
});
