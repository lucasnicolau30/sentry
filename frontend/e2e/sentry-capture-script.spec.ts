import { test, expect } from "@playwright/test";
import { execFile, execFileSync } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { promisify } from "node:util";

// process.cwd(), não __dirname: o transform de TS do Playwright roda como ESM
// aqui (sem `__dirname` disponível), e o teste sempre executa com cwd em
// frontend/ -- é onde o playwright.config.ts mora e de onde `npx playwright
// test` é invocado.
// O script mora no pacote Python; como o Sentry faz, o teste o copia para o node_modules antes de rodar.
const SCRIPT_PATH = path.resolve(process.cwd(), "node_modules", ".sentry", "sentry-capture-e2e.mjs");
fs.mkdirSync(path.dirname(SCRIPT_PATH), { recursive: true });
fs.copyFileSync(path.resolve(process.cwd(), "..", "src", "sentrytest", "assets", "sentry-capture.mjs"), SCRIPT_PATH);
const BASE_URL = "http://localhost:5173";

function rodarCaptura(config: Record<string, unknown>) {
  const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "sentry-capture-"));
  const configPath = path.join(outDir, "config.json");
  fs.writeFileSync(configPath, JSON.stringify({ baseURL: BASE_URL, outDir, ...config }));
  const saida = execFileSync("node", [SCRIPT_PATH, configPath], { encoding: "utf-8" });
  return { outDir, manifesto: JSON.parse(saida) };
}

// cenario: script de captura fotografa uma rota real em desktop e mobile
test("script de captura fotografa uma rota real em desktop e mobile", () => {
  const { outDir, manifesto } = rodarCaptura({ routes: ["/"], login: null, video: false });
  try {
    expect(manifesto.erro).toBeNull();
    expect(manifesto.rotas).toHaveLength(1);
    expect(manifesto.rotas[0].erro).toBeUndefined();
    expect(fs.existsSync(path.join(outDir, "raiz", "desktop.png"))).toBe(true);
    expect(fs.existsSync(path.join(outDir, "raiz", "mobile.png"))).toBe(true);
  } finally {
    fs.rmSync(outDir, { recursive: true, force: true });
  }
});

// cenario: servidor inalcancavel produz mensagem amigavel por rota, sem travar a captura
test("servidor inalcançável produz mensagem amigável por rota, sem travar a captura", () => {
  // Porta que ninguém escuta: reproduz o erro real que o Playwright dá quando o
  // dev server não está no ar, sem depender de infraestrutura externa.
  const { outDir, manifesto } = rodarCaptura({
    baseURL: "http://localhost:59999",
    routes: ["/"],
    login: null,
    video: false,
  });
  try {
    expect(manifesto.erro).toBeNull();
    expect(manifesto.rotas).toHaveLength(1);
    expect(manifesto.rotas[0].erro).toMatch(/dev server está rodando/);
  } finally {
    fs.rmSync(outDir, { recursive: true, force: true });
  }
});

// cenario: captura espera as animacoes e fotografa a pagina ja revelada
for (const arquivo of ["desktop.png", "mobile.png"]) {
  test(`captura espera as animações e fotografa a página já revelada (${arquivo})`, async ({ page }) => {
    // /docs?tab=setup é longa e cada seção só aparece quando entra na janela:
    // sem o disparo das animações, o meio da página sai preto.
    const { outDir, manifesto } = rodarCaptura({ routes: ["/docs?tab=setup"], login: null, video: false });
    try {
      expect(manifesto.rotas[0].erro).toBeUndefined();
      const png = fs.readFileSync(path.join(outDir, "docs-tab-setup", arquivo)).toString("base64");
      await page.goto("about:blank");
      const claros = await page.evaluate(async (dados) => {
        const imagem = new Image();
        imagem.src = `data:image/png;base64,${dados}`;
        await imagem.decode();
        const tela = document.createElement("canvas");
        tela.width = imagem.width;
        tela.height = imagem.height;
        const contexto = tela.getContext("2d")!;
        contexto.drawImage(imagem, 0, 0);
        // A faixa do meio: bem abaixo da primeira tela e acima do rodapé.
        const topo = Math.floor(imagem.height * 0.35);
        const altura = Math.floor(imagem.height * 0.3);
        const pixels = contexto.getImageData(0, topo, imagem.width, altura).data;
        let total = 0;
        for (let i = 0; i < pixels.length; i += 4) {
          if (pixels[i] + pixels[i + 1] + pixels[i + 2] > 150) total += 1;
        }
        return total;
      }, png);
      expect(claros).toBeGreaterThan(500);
    } finally {
      fs.rmSync(outDir, { recursive: true, force: true });
    }
  });
}

// cenario: captura espera as animacoes e fotografa a pagina ja revelada
test("captura espera o texto digitado letra a letra terminar", async ({ page }) => {
  // Uma barra que cresce 5% a cada 150 ms e só chega à borda direita aos 3 s: a
  // animação é de JavaScript, invisível para `document.getAnimations()`. Tirada cedo,
  // a borda direita sai preta.
  const html = `<body style="margin:0;background:#000"><div id="b" style="height:200px;width:0;background:#fff"></div>
    <script>let w=0;const t=setInterval(()=>{w+=5;document.getElementById("b").style.width=w+"%";if(w>=100)clearInterval(t)},150)</script></body>`;
  const servidor = http.createServer((_, resposta) => {
    resposta.setHeader("content-type", "text/html");
    resposta.end(html);
  });
  await new Promise<void>((resolver) => servidor.listen(0, "127.0.0.1", resolver));
  const porta = (servidor.address() as { port: number }).port;
  // Assíncrono de propósito: o `execFileSync` das outras capturas bloquearia este processo,
  // que é quem serve a página, e o navegador nunca receberia resposta.
  const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "sentry-capture-"));
  const configPath = path.join(outDir, "config.json");
  fs.writeFileSync(configPath, JSON.stringify({
    baseURL: `http://127.0.0.1:${porta}`, outDir, routes: ["/"], login: null, video: false,
  }));
  let manifesto;
  try {
    const { stdout } = await promisify(execFile)("node", [SCRIPT_PATH, configPath], { encoding: "utf-8" });
    manifesto = JSON.parse(stdout);
  } finally {
    servidor.close();
  }
  try {
    expect(manifesto.rotas[0].erro).toBeUndefined();
    const png = fs.readFileSync(path.join(outDir, "raiz", "desktop.png")).toString("base64");
    await page.goto("about:blank");
    const brilho = await page.evaluate(async (dados) => {
      const imagem = new Image();
      imagem.src = `data:image/png;base64,${dados}`;
      await imagem.decode();
      const tela = document.createElement("canvas");
      tela.width = imagem.width;
      tela.height = imagem.height;
      const contexto = tela.getContext("2d")!;
      contexto.drawImage(imagem, 0, 0);
      const [r, g, b] = contexto.getImageData(imagem.width - 5, 100, 1, 1).data;
      return r + g + b;
    }, png);
    expect(brilho).toBeGreaterThan(600);
  } finally {
    fs.rmSync(outDir, { recursive: true, force: true });
  }
});

// cenario: seção que só se revela pela rolagem aparece revelada e sem faixa vazia
test("seção presa à tela que só se revela pela rolagem sai revelada e sem faixa vazia", async ({ page }) => {
  // Faixa de 3000 px com uma seção de uma tela presa dentro (sticky). O conteúdo só
  // aparece quando a rolagem chega ao fim da faixa. Num print de página inteira
  // sem rolar, a faixa sai vazia e com os 3000 px.
  const html = `<body style="margin:0;background:#000">
    <div style="height:200px"></div>
    <div id="faixa" style="height:3000px"><div style="position:sticky;top:0;height:100vh">
      <div id="c" style="display:none;height:300px;background:#fff"></div></div></div>
    <div style="height:100px"></div>
    <script>
      const faixa = document.getElementById("faixa"), c = document.getElementById("c");
      const atualizar = () => {
        const fim = faixa.offsetTop + faixa.offsetHeight - innerHeight - 5;
        c.style.display = scrollY >= fim ? "block" : "none";
      };
      addEventListener("scroll", atualizar); atualizar();
    </script></body>`;
  const servidor = http.createServer((_, resposta) => {
    resposta.setHeader("content-type", "text/html");
    resposta.end(html);
  });
  await new Promise<void>((resolver) => servidor.listen(0, "127.0.0.1", resolver));
  const porta = (servidor.address() as { port: number }).port;
  const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "sentry-capture-"));
  const configPath = path.join(outDir, "config.json");
  fs.writeFileSync(configPath, JSON.stringify({
    baseURL: `http://127.0.0.1:${porta}`, outDir, routes: ["/"], login: null, video: false,
  }));
  let manifesto;
  try {
    const { stdout } = await promisify(execFile)("node", [SCRIPT_PATH, configPath], { encoding: "utf-8" });
    manifesto = JSON.parse(stdout);
  } finally {
    servidor.close();
  }
  try {
    expect(manifesto.rotas[0].erro).toBeUndefined();
    const png = fs.readFileSync(path.join(outDir, "raiz", "desktop.png")).toString("base64");
    await page.goto("about:blank");
    const medida = await page.evaluate(async (dados) => {
      const imagem = new Image();
      imagem.src = `data:image/png;base64,${dados}`;
      await imagem.decode();
      const tela = document.createElement("canvas");
      tela.width = imagem.width;
      tela.height = imagem.height;
      const contexto = tela.getContext("2d")!;
      contexto.drawImage(imagem, 0, 0);
      // O conteúdo fica no topo da seção presa, logo abaixo dos 200 px iniciais.
      const [r, g, b] = contexto.getImageData(640, 300, 1, 1).data;
      return { altura: imagem.height, brilho: r + g + b };
    }, png);
    expect(medida.brilho).toBeGreaterThan(600);
    expect(medida.altura).toBeLessThan(1500);
  } finally {
    fs.rmSync(outDir, { recursive: true, force: true });
  }
});

// cenario: conteúdo que depende da rolagem sai completo mesmo sem seção presa
for (const arquivo of ["desktop.png", "mobile.png"]) {
  test(`conteúdo que depende da rolagem sai completo sem seção presa (${arquivo})`, async ({ page }) => {
    // Sem nada preso à tela: um bloco só fica completo (branco) depois que a rolagem passa de
    // 800 px, como um contador ou um passo a passo ligados ao scroll. Sem rolar, sai preto.
    const html = `<body style="margin:0;background:#000">
      <div id="c" style="margin-top:100px;height:200px;background:#000"></div>
      <div style="height:2400px"></div>
      <script>
        const c = document.getElementById("c");
        const atualizar = () => { c.style.background = scrollY >= 800 ? "#fff" : "#000"; };
        addEventListener("scroll", atualizar); atualizar();
      </script></body>`;
    const servidor = http.createServer((_, resposta) => {
      resposta.setHeader("content-type", "text/html");
      resposta.end(html);
    });
    await new Promise<void>((resolver) => servidor.listen(0, "127.0.0.1", resolver));
    const porta = (servidor.address() as { port: number }).port;
    const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "sentry-capture-"));
    const configPath = path.join(outDir, "config.json");
    fs.writeFileSync(configPath, JSON.stringify({
      baseURL: `http://127.0.0.1:${porta}`, outDir, routes: ["/"], login: null, video: false,
    }));
    let manifesto;
    try {
      const { stdout } = await promisify(execFile)("node", [SCRIPT_PATH, configPath], { encoding: "utf-8" });
      manifesto = JSON.parse(stdout);
    } finally {
      servidor.close();
    }
    try {
      expect(manifesto.rotas[0].erro).toBeUndefined();
      const png = fs.readFileSync(path.join(outDir, "raiz", arquivo)).toString("base64");
      await page.goto("about:blank");
      const brilho = await page.evaluate(async (dados) => {
        const imagem = new Image();
        imagem.src = `data:image/png;base64,${dados}`;
        await imagem.decode();
        const tela = document.createElement("canvas");
        tela.width = imagem.width;
        tela.height = imagem.height;
        const contexto = tela.getContext("2d")!;
        contexto.drawImage(imagem, 0, 0);
        const [r, g, b] = contexto.getImageData(150, 200, 1, 1).data;
        return r + g + b;
      }, png);
      expect(brilho).toBeGreaterThan(600);
    } finally {
      fs.rmSync(outDir, { recursive: true, force: true });
    }
  });
}

// cenario: a captura pede ao navegador para reduzir o movimento
for (const arquivo of ["desktop.png", "mobile.png"]) {
  test(`a captura pede ao navegador para reduzir o movimento (${arquivo})`, async ({ page }) => {
    // Um bloco só fica branco quando o navegador pede "reduzir movimento", como um personagem
    // que viaja com a rolagem e, nessa preferência, fica parado no topo.
    const html = `<body style="margin:0;background:#000">
      <style>#c{margin-top:100px;height:200px;background:#000}
        @media (prefers-reduced-motion: reduce){#c{background:#fff}}</style>
      <div id="c"></div></body>`;
    const servidor = http.createServer((_, resposta) => {
      resposta.setHeader("content-type", "text/html");
      resposta.end(html);
    });
    await new Promise<void>((resolver) => servidor.listen(0, "127.0.0.1", resolver));
    const porta = (servidor.address() as { port: number }).port;
    const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "sentry-capture-"));
    const configPath = path.join(outDir, "config.json");
    fs.writeFileSync(configPath, JSON.stringify({
      baseURL: `http://127.0.0.1:${porta}`, outDir, routes: ["/"], login: null, video: false,
    }));
    let manifesto;
    try {
      const { stdout } = await promisify(execFile)("node", [SCRIPT_PATH, configPath], { encoding: "utf-8" });
      manifesto = JSON.parse(stdout);
    } finally {
      servidor.close();
    }
    try {
      expect(manifesto.rotas[0].erro).toBeUndefined();
      const png = fs.readFileSync(path.join(outDir, "raiz", arquivo)).toString("base64");
      await page.goto("about:blank");
      const brilho = await page.evaluate(async (dados) => {
        const imagem = new Image();
        imagem.src = `data:image/png;base64,${dados}`;
        await imagem.decode();
        const tela = document.createElement("canvas");
        tela.width = imagem.width;
        tela.height = imagem.height;
        const contexto = tela.getContext("2d")!;
        contexto.drawImage(imagem, 0, 0);
        const [r, g, b] = contexto.getImageData(150, 200, 1, 1).data;
        return r + g + b;
      }, png);
      expect(brilho).toBeGreaterThan(600);
    } finally {
      fs.rmSync(outDir, { recursive: true, force: true });
    }
  });
}
