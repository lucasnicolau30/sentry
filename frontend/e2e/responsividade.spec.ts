import { test, expect, type Page } from "@playwright/test";

const ABAS = ["start", "setup", "workflow", "videos", "commands", "papers"];

/** Abre a página numa largura, com as entradas animadas já no lugar: o que se mede é o layout. */
async function abrir(page: Page, rota: string, largura: number) {
  await page.setViewportSize({ width: largura, height: 800 });
  await page.goto(rota);
  await page.addStyleTag({ content: 'main [style*="opacity: 0"]{opacity:1!important;transform:none!important;filter:none!important}' });
  await page.waitForTimeout(600);
}

/** Os elementos que o seletor acha e que ficam menores que 44 x 44 px. */
const alvosPequenos = (page: Page, seletor: string) =>
  page.locator(seletor).evaluateAll((els) =>
    els
      .map((el) => ({ el, r: el.getBoundingClientRect() }))
      .filter(({ r }) => r.width > 0 && r.height > 0 && (Math.round(r.width) < 44 || Math.round(r.height) < 44))
      .map(({ el, r }) => `${(el.getAttribute("aria-label") || el.textContent || "").trim()} ${Math.round(r.width)}x${Math.round(r.height)}`),
  );

const rolagemDaPagina = (page: Page) => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);

// cenario: opcoes dos comandos nao quebram no meio
test("opções dos comandos não quebram no meio", async ({ page }) => {
  await abrir(page, "/docs?tab=commands", 360);
  const partes = page.locator("main [data-cmd-part]");
  expect(await partes.count()).toBeGreaterThan(30);
  const ruins = await partes.evaluateAll((els) =>
    els
      .filter((el) => {
        const caixas = el.getClientRects();
        const r = el.getBoundingClientRect();
        return caixas.length !== 1 || r.height > parseFloat(getComputedStyle(el).lineHeight) * 1.5 || r.right > window.innerWidth - 8;
      })
      .map((el) => el.textContent),
  );
  expect(ruins).toEqual([]);
  // as opções citadas no texto também ficam inteiras
  const soltas = await page.locator("main p span", { hasText: /^--[a-z-]+$/ }).evaluateAll((els) =>
    els.filter((el) => el.getClientRects().length !== 1).map((el) => el.textContent),
  );
  expect(soltas).toEqual([]);
});

// cenario: texto da documentacao nao e justificado no celular
test("texto da documentação não é justificado no celular", async ({ page }) => {
  for (const aba of ABAS) {
    await abrir(page, `/docs?tab=${aba}`, 360);
    const justificados = await page.locator("main").evaluate((main) =>
      [...main.querySelectorAll("p, li")].filter((el) => getComputedStyle(el).textAlign === "justify").length,
    );
    expect(justificados, aba).toBe(0);
  }
});

// cenario: texto da documentacao e justificado no tablet
test("texto da documentação é justificado no tablet", async ({ page }) => {
  await abrir(page, "/docs?tab=setup", 768);
  const justificados = await page.locator("main").evaluate((main) =>
    [...main.querySelectorAll("p")].filter((el) => getComputedStyle(el).textAlign === "justify").length,
  );
  expect(justificados).toBeGreaterThan(5);
});

// cenario: texto da documentacao e justificado em tela larga
test("texto da documentação é justificado em tela larga", async ({ page }) => {
  await abrir(page, "/docs?tab=setup", 1280);
  const justificados = await page.locator("main").evaluate((main) =>
    [...main.querySelectorAll("p")].filter((el) => getComputedStyle(el).textAlign === "justify").length,
  );
  expect(justificados).toBeGreaterThan(5);
});

// cenario: codigo da documentacao cabe sem rolagem lateral no celular
test("código da documentação cabe sem rolagem lateral no celular", async ({ page }) => {
  for (const aba of ABAS) {
    await abrir(page, `/docs?tab=${aba}`, 360);
    const rolam = await page.locator("main").evaluate((main) =>
      [...main.querySelectorAll("*")]
        .filter((el) => el.scrollWidth - el.clientWidth > 4 && /(auto|scroll)/.test(getComputedStyle(el).overflowX))
        .map((el) => (el.textContent || "").slice(0, 40)),
    );
    expect(rolam, aba).toEqual([]);
    expect(await rolagemDaPagina(page), aba).toBeLessThanOrEqual(1);
  }
});

// cenario: celular tem um indice recolhivel que leva a secao
test("celular tem um índice recolhível que leva à seção", async ({ page }) => {
  await abrir(page, "/docs?tab=setup", 360);
  const indice = page.locator("[data-docs-indice]");
  const titulo = indice.locator("summary");
  await expect(titulo).toBeVisible();
  await expect(titulo).toContainText("Nesta página");
  const link = indice.getByRole("link", { name: "Configure o sentry.toml" });
  await expect(link).toBeHidden();
  // fica no topo, antes do título da aba
  expect((await indice.boundingBox())!.y).toBeLessThan((await page.locator("main h1").boundingBox())!.y);
  await titulo.click();
  await expect(link).toBeVisible();
  expect(await alvosPequenos(page, "[data-docs-indice] summary, [data-docs-indice] a")).toEqual([]);
  const destino = (await link.getAttribute("href"))!;
  await link.click();
  await expect(link).toBeHidden();
  await expect.poll(() => page.locator(destino).evaluate((el) => Math.abs(Math.round(el.getBoundingClientRect().top)))).toBeLessThan(200);
});

// cenario: no tablet o indice lateral da lugar ao recolhivel
test("no tablet o índice lateral dá lugar ao recolhível", async ({ page }) => {
  await abrir(page, "/docs?tab=workflow", 768);
  await expect(page.locator("[data-docs-lateral]")).toBeHidden();
  await expect(page.locator("[data-docs-indice] summary")).toBeVisible();
  await abrir(page, "/docs?tab=workflow", 1280);
  await expect(page.locator("[data-docs-lateral]")).toBeVisible();
  await expect(page.locator("[data-docs-indice] summary")).toBeHidden();
});

// cenario: diagrama dos papers fica em uma coluna com setas no celular
test("diagrama dos papers fica em uma coluna com setas no celular", async ({ page }) => {
  await abrir(page, "/docs?tab=papers", 360);
  const diagrama = page.locator("[data-flow]").first();
  const passos = await diagrama.locator("[data-flow-step]").evaluateAll((els) =>
    els.map((el) => {
      const r = el.getBoundingClientRect();
      return { centro: Math.round(r.x + r.width / 2), y: Math.round(r.y) };
    }),
  );
  expect(passos.length).toBeGreaterThan(2);
  expect(new Set(passos.map((p) => p.centro)).size).toBe(1);
  expect(passos.map((p) => p.y)).toEqual([...passos.map((p) => p.y)].sort((a, b) => a - b));
  await expect(diagrama.locator("[data-flow-arrow]:visible")).toHaveCount(passos.length - 1);
});

// cenario: alvos de toque da documentacao tem pelo menos 44 px
test("alvos de toque da documentação têm pelo menos 44 px", async ({ page }) => {
  for (const aba of ["start", "setup", "videos"]) {
    await abrir(page, `/docs?tab=${aba}`, 390);
    await expect(page.locator("[data-docs-voltar]")).toBeVisible();
    expect(await alvosPequenos(page, "[data-docs-voltar], main [data-terminal] button, [data-docs-pager] button, footer a"), aba).toEqual([]);
  }
});

// cenario: anterior e proxima ficam alinhados com nomes longos
test("anterior e próxima ficam alinhados com nomes longos", async ({ page }) => {
  await abrir(page, "/docs?tab=videos", 360);
  const lados = page.locator("[data-docs-pager] > div");
  await expect(lados).toHaveCount(2);
  const [a, b] = await lados.evaluateAll((els) => els.map((el) => el.getBoundingClientRect().toJSON()));
  expect(Math.abs(a.y - b.y)).toBeLessThanOrEqual(1);
  expect(a.right).toBeLessThanOrEqual(b.left);
  const alinhamento = await page.locator("[data-docs-pager] button span").evaluateAll((els) => els.map((el) => getComputedStyle(el).textAlign));
  expect(alinhamento).toEqual(["left", "right"]);
});

// cenario: alvos de toque da home tem 44 px e mostram cursor de clique
test("alvos de toque da home têm 44 px e mostram cursor de clique", async ({ page }) => {
  await abrir(page, "/", 390);
  const seletor = 'button[aria-label="Copiar comando"], #video button[aria-label="Silenciar"], #video button[aria-label="Tela cheia"], footer a';
  expect(await page.locator(seletor).count()).toBeGreaterThanOrEqual(6);
  expect(await alvosPequenos(page, seletor)).toEqual([]);
  const cursores = await page.locator(seletor).evaluateAll((els) => els.map((el) => getComputedStyle(el).cursor));
  expect(new Set(cursores)).toEqual(new Set(["pointer"]));
});

// cenario: vaos entre as secoes da home no celular nao passam de 120 px
test("vãos entre as seções da home no celular não passam de 120 px", async ({ page }) => {
  for (const largura of [360, 390]) {
    await abrir(page, "/", largura);
    const vaos = await page.evaluate(() => {
      const secoes = [...document.querySelectorAll("main section")].filter(
        (s) => (s as HTMLElement).offsetHeight > 40 && !s.parentElement!.closest("section"),
      );
      const medidas = secoes.map((s) => {
        const caixas = [...s.querySelectorAll("h1,h2,h3,p,li,button,img,video,svg,code,[data-terminal],.glow-card,a")]
          .map((e) => e.getBoundingClientRect())
          .filter((r) => r.width > 4 && r.height > 4);
        return { topo: Math.min(...caixas.map((r) => r.top)), base: Math.max(...caixas.map((r) => r.bottom)) };
      });
      return medidas.slice(1).map((m, i) => Math.round(m.topo - medidas[i].base));
    });
    expect(vaos.length).toBeGreaterThanOrEqual(5);
    for (const vao of vaos) {
      expect(vao, `${largura}px: ${vaos}`).toBeLessThanOrEqual(120);
      expect(vao, `${largura}px: ${vaos}`).toBeGreaterThanOrEqual(64);
    }
    expect(await rolagemDaPagina(page)).toBeLessThanOrEqual(1);
  }
});
