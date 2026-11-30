import { test, expect, type Page } from "@playwright/test";

/** Abre a home com movimento reduzido: o topo aparece pronto, sem esperar as animações de entrada. */
async function abrir(page: Page, largura: number) {
  await page.setViewportSize({ width: largura, height: 800 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await page.addStyleTag({ content: 'main [style*="opacity: 0"]{opacity:1!important;transform:none!important;filter:none!important}' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(600);
}

/**
 * Mede uma seta do topo: a distância de cada ponta da curva até o fantasminha e até o alvo dela, e quantos pontos
 * da curva passam por cima de algum texto ou da caixa do comando.
 */
const medirSeta = (page: Page, seta: "bilhete" | "comando") =>
  page.evaluate(async (nome) => {
    const caixas = (seletor: string) => [...document.querySelectorAll(seletor)].map((e) => e.getBoundingClientRect());
    const distancia = (p: { x: number; y: number }, r: DOMRect) =>
      Math.hypot(Math.max(r.left - p.x, 0, p.x - r.right), Math.max(r.top - p.y, 0, p.y - r.bottom));
    const curva = document.querySelector<SVGPathElement>(`[data-hero-seta="${nome}"] path`)!;
    const ponto = (t: number) => curva.getPointAtLength(curva.getTotalLength() * t).matrixTransform(curva.getScreenCTM()!);
    const pontas = [ponto(0), ponto(1)];
    // o desenho de verdade: os pixels opacos do corpo, e não a caixa da imagem (que tem cantos transparentes)
    const corpo = document.querySelector<SVGImageElement>("[data-hero-ghost] svg image")!;
    const imagem = new Image();
    imagem.src = corpo.getAttribute("href")!;
    await imagem.decode();
    const tela = Object.assign(document.createElement("canvas"), { width: 450, height: 510 });
    const ctx = tela.getContext("2d")!;
    ctx.drawImage(imagem, 0, 0, 450, 510);
    const alfa = ctx.getImageData(0, 0, 450, 510).data;
    const moldura = corpo.getBoundingClientRect();
    const desenho: { x: number; y: number }[] = [];
    for (let y = 0; y < 510; y++)
      for (let x = 0; x < 450; x++)
        if (alfa[(y * 450 + x) * 4 + 3] > 128)
          desenho.push({ x: moldura.left + (x / 450) * moldura.width, y: moldura.top + (y / 510) * moldura.height });
    const ateODesenho = (p: { x: number; y: number }) => desenho.reduce((m, d) => Math.min(m, Math.hypot(p.x - d.x, p.y - d.y)), Infinity);
    // folga: o menor vão entre a borda do traço (haste e ponta) e o desenho
    let folga = Infinity;
    for (const traco of document.querySelectorAll<SVGPathElement>(`[data-hero-seta="${nome}"] path`)) {
      const matriz = traco.getScreenCTM()!;
      const meioTraco = (parseFloat(getComputedStyle(traco).strokeWidth) * Math.hypot(matriz.a, matriz.b)) / 2;
      for (let i = 0; i <= 40; i++)
        folga = Math.min(folga, ateODesenho(traco.getPointAtLength((traco.getTotalLength() * i) / 40).matrixTransform(matriz)) - meioTraco);
    }
    const alvo = caixas(nome === "bilhete" ? "[data-hero-note] p" : "[data-hero-cta] p, [data-hero-cta] [data-install]");
    const obstaculos = caixas("[data-hero-note] p, [data-hero-cta] p, [data-hero-cta] [data-install]");
    const noFantasma = pontas.map(ateODesenho);
    const noAlvo = pontas.map((p) => Math.min(...alvo.map((r) => distancia(p, r))));
    // uma ponta é a do fantasminha e a outra é a do texto: vale o melhor par
    const [doFantasma, doTexto] =
      noFantasma[0] + noAlvo[1] <= noFantasma[1] + noAlvo[0] ? [noFantasma[0], noAlvo[1]] : [noFantasma[1], noAlvo[0]];
    let emCima = 0;
    // haste e ponta, com 3 px de espessura do traço: a ponta também não pode encostar em texto
    for (const traco of document.querySelectorAll<SVGPathElement>(`[data-hero-seta="${nome}"] path`)) {
      for (let i = 0; i <= 20; i++) {
        const p = traco.getPointAtLength((traco.getTotalLength() * i) / 20).matrixTransform(traco.getScreenCTM()!);
        if (obstaculos.some((r) => distancia(p, r) < 3)) emCima++;
      }
    }
    // onde fica a ponta do fantasminha: a altura (0 = alto da cabeça, 1 = base) e o lado (-1 esquerda, 1 direita)
    const ys = desenho.map((d) => d.y);
    const topo = ys.reduce((a, b) => Math.min(a, b), Infinity);
    const base = ys.reduce((a, b) => Math.max(a, b), -Infinity);
    const naPonta = pontas[noFantasma.indexOf(doFantasma)];
    const altura = Math.round(((naPonta.y - topo) / (base - topo)) * 100) / 100;
    const lado = Math.sign(naPonta.x - (moldura.left + moldura.width / 2));
    return { folga: Math.round(folga), doFantasma: Math.round(doFantasma), doTexto: Math.round(doTexto), emCima, altura, lado };
  }, seta);

const rolagemDaPagina = (page: Page) => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);

async function conferirSeta(page: Page, seta: "bilhete" | "comando", largura: number) {
  const m = await medirSeta(page, seta);
  const onde = `${seta} em ${largura}px: ${JSON.stringify(m)}`;
  expect(m.folga, onde).toBeGreaterThanOrEqual(6);
  expect(m.doFantasma, onde).toBeLessThanOrEqual(24);
  expect(m.doTexto, onde).toBeLessThanOrEqual(24);
  expect(m.emCima, onde).toBe(0);
  // como no computador: na lateral, na altura do rosto (nem no alto da cabeça, nem embaixo da base)
  expect(m.altura, onde).toBeGreaterThanOrEqual(0.35);
  expect(m.altura, onde).toBeLessThanOrEqual(0.7);
  expect(m.lado, onde).toBe(seta === "bilhete" ? -1 : 1);
}

// cenario: frase fica acima e comando abaixo do fantasminha no celular
test("frase fica acima e comando abaixo do fantasminha no celular", async ({ page }) => {
  for (const largura of [360, 390, 768]) {
    await abrir(page, largura);
    const fantasma = (await page.locator("[data-hero-ghost]").boundingBox())!;
    const textos = await page.locator("[data-hero-note] p").evaluateAll((els) => els.map((el) => el.getBoundingClientRect().bottom));
    const convite = (await page.locator("[data-hero-cta]").boundingBox())!;
    expect(Math.max(...textos), `${largura}px`).toBeLessThanOrEqual(fantasma.y + 1);
    expect(convite.y, `${largura}px`).toBeGreaterThanOrEqual(fantasma.y + fantasma.height - 1);
    expect(await rolagemDaPagina(page), `${largura}px`).toBeLessThanOrEqual(1);
  }
});

// cenario: seta do bilhete sai do fantasminha no celular
test("seta do bilhete sai do fantasminha no celular", async ({ page }) => {
  for (const largura of [360, 390]) {
    await abrir(page, largura);
    await conferirSeta(page, "bilhete", largura);
  }
});

// cenario: seta do comando sai do fantasminha no celular
test("seta do comando sai do fantasminha no celular", async ({ page }) => {
  for (const largura of [360, 390]) {
    await abrir(page, largura);
    await conferirSeta(page, "comando", largura);
    expect(await rolagemDaPagina(page), `${largura}px`).toBeLessThanOrEqual(1);
  }
});

// cenario: setas continuam saindo do fantasminha no tablet
test("setas continuam saindo do fantasminha no tablet", async ({ page }) => {
  await abrir(page, 768);
  await conferirSeta(page, "bilhete", 768);
  await conferirSeta(page, "comando", 768);
});

// cenario: setas ficam paradas enquanto o comando e digitado
test("setas ficam paradas enquanto o comando é digitado", async ({ page }) => {
  await abrir(page, 390);
  const medidas = new Set<string>();
  const textos = new Set<string>();
  for (let i = 0; i < 6; i++) {
    textos.add((await page.locator("[data-install] code > span").nth(1).textContent())!);
    medidas.add(
      await page.evaluate(() => {
        const seta = document.querySelector('[data-hero-seta="comando"]')!.getBoundingClientRect();
        const caixa = document.querySelector("[data-hero-cta] [data-install]")!.getBoundingClientRect();
        return [seta.x, seta.y, caixa.x, caixa.width].map(Math.round).join(" ");
      }),
    );
    await page.waitForTimeout(330);
  }
  expect(textos.size).toBeGreaterThan(1); // a digitação continua
  expect([...medidas]).toHaveLength(1);
});

// cenario: tela grande mantem as setas ao lado do fantasminha
test("tela grande mantém as setas ao lado do fantasminha", async ({ page }) => {
  await abrir(page, 1280);
  const setaDoBilhete = (await page.locator('[data-hero-seta="bilhete"]').boundingBox())!;
  const textos = await page.locator("[data-hero-note] p").evaluateAll((els) => els.map((el) => el.getBoundingClientRect().bottom));
  expect(setaDoBilhete.y).toBeGreaterThanOrEqual(Math.max(...textos) - 4);
  const setaDoComando = (await page.locator('[data-hero-seta="comando"]').boundingBox())!;
  const comando = (await page.locator("[data-hero-cta] [data-install]").boundingBox())!;
  expect(setaDoComando.x + setaDoComando.width).toBeLessThanOrEqual(comando.x + 1);
});

const cards = (page: Page) =>
  page.locator("#entregas [data-card]").evaluateAll((els) => {
    const lista = els[0].parentElement!;
    return {
      lista: { largura: lista.clientWidth, rolagem: lista.scrollWidth - lista.clientWidth },
      caixas: els.map((el) => el.getBoundingClientRect().toJSON() as DOMRect),
    };
  });

// cenario: cards das entregas ficam empilhados no celular
test("cards das entregas ficam empilhados no celular", async ({ page }) => {
  for (const largura of [360, 390]) {
    await abrir(page, largura);
    const { lista, caixas } = await cards(page);
    expect(caixas).toHaveLength(4);
    expect(lista.rolagem, `${largura}px`).toBeLessThanOrEqual(1);
    for (const [i, c] of caixas.entries()) {
      expect(Math.abs(c.width - lista.largura), `${largura}px`).toBeLessThanOrEqual(1);
      expect(Math.abs(c.x - caixas[0].x), `${largura}px`).toBeLessThanOrEqual(1);
      if (i) expect(c.y, `${largura}px`).toBeGreaterThanOrEqual(caixas[i - 1].bottom);
    }
  }
});

// cenario: entregas ficam em duas colunas no tablet
test("entregas ficam em duas colunas no tablet", async ({ page }) => {
  for (const largura of [640, 768]) {
    await abrir(page, largura);
    const { lista, caixas } = await cards(page);
    expect(lista.rolagem, `${largura}px`).toBeLessThanOrEqual(1);
    expect(new Set(caixas.map((c) => Math.round(c.y))).size, `${largura}px`).toBe(2);
    expect(new Set(caixas.map((c) => Math.round(c.x))).size, `${largura}px`).toBe(2);
    await expect(page.locator("#entregas button")).toHaveCount(0);
  }
});
