import { useEffect, useRef, useState } from "react";
import {
  animate,
  motion,
  useMotionValue,
  useMotionValueEvent,
  useReducedMotion,
  useScroll,
  useTransform,
  type MotionValue,
} from "motion/react";
import { useLanguage } from "../i18n/LanguageContext";
import { Reveal } from "./Reveal";

// "okraw": verde, mas sem o ✓ na frente (a linha real já traz o ✓ no meio do texto).
type Tone = "ok" | "okraw" | "warn" | "plain";
type Line = { tone: Tone; text: string };
type Step = {
  command: string;
  title: string;
  description: string;
  output: Line[];
};

/**
 * Oito passos: do pedido ao veredito (1 a 4) e do veredito à documentação (5 a 8). A saída é a REAL do Sentry rodando num
 * projeto de exemplo (`cadastro-de-cliente`, com um app local e um roteiro de três passos); só algumas linhas foram
 * omitidas, nenhuma foi inventada. A CLI só fala português, nos dois idiomas do site. Exceção: o `promo` chama o agente
 * e gasta tokens, então as linhas dele seguem o formato que o próprio comando imprime (cli.py, `_promo`), sem rodar o
 * agente de novo.
 */
const OUTPUT: Line[][] = [
  [
    { tone: "ok", text: "Spec criada em .sentry\\specs\\cadastro-de-cliente" },
    { tone: "ok", text: "Guardando o pedido — PROMPT.md" },
    { tone: "ok", text: "Gerando o template de casos — CASES.md" },
    { tone: "plain", text: "Depois rode sentry check cadastro-de-cliente até fechar limpo." },
  ],
  [
    { tone: "ok", text: ".sentry\\specs\\cadastro-de-cliente\\CASES.md: 3 caso(s), 0 campo(s)" },
    { tone: "ok", text: "Estrutura valida e catalogo de classes coberto." },
  ],
  [
    { tone: "plain", text: "Analisando…" },
    { tone: "okraw", text: "Análise 2de1e8d9-d07b-4e3e-b05b-edb0700b49fe: ✓ Aprovado" },
  ],
  [
    { tone: "plain", text: "Cobertura global: +0.22" },
    { tone: "plain", text: "Testes: passed 0, failed 0, skipped 0, not_run 0" },
    { tone: "plain", text: "Achados novos: nenhum" },
    { tone: "okraw", text: "Veredito: ✓ Aprovado -> ✓ Aprovado" },
  ],
  [
    { tone: "plain", text: "Gerando o manual…" },
    { tone: "ok", text: "seção cadastro criada em .sentry/manual/secoes/cadastro.md" },
    { tone: "ok", text: "manual (pt) em .sentry/manual/manual-pt.pdf" },
  ],
  [
    { tone: "plain", text: "Gravando e montando o vídeo de treinamento com as legendas…" },
    { tone: "ok", text: "vídeo de treinamento de cadastro (pt) em .sentry/video/training-cadastro-pt.mp4" },
  ],
  [{ tone: "ok", text: "slides de cadastro criados em .sentry/slides/cadastro.md" }],
  [
    { tone: "plain", text: "Gerando o vídeo promocional (pode levar vários minutos)…" },
    { tone: "ok", text: "vídeo promocional (pt) em .sentry/video/promo-pt.mp4" },
  ],
];

const COMMANDS = [
  "sentry new cadastro-de-cliente",
  "sentry check cadastro-de-cliente",
  "sentry run --spec cadastro-de-cliente --run-tests",
  "sentry history",
  "sentry manual cadastro",
  "sentry training cadastro",
  "sentry slides cadastro",
  "sentry promo",
];

const TEXTS: Record<"pt" | "en", { title: string; description: string }[]> = {
  pt: [
    { title: "Registra o pedido", description: "Guarda o seu pedido (PROMPT.md) e cria a lista de casos (CASES.md) para o agente preencher." },
    { title: "Confere os casos", description: "Valida a estrutura da lista e se faltou alguma situação que o catálogo cobra." },
    { title: "Roda os testes", description: "Executa a suíte, mede só o que você mudou e dá o veredito." },
    { title: "Compara rodadas", description: "Mostra o que melhorou ou piorou desde a rodada anterior: testes, cobertura e achados." },
    { title: "Monta o manual", description: "Gera o manual do usuário em PDF a partir do roteiro, sem agente e sem gastar token." },
    { title: "Grava o treino", description: "Grava o roteiro no navegador e legenda cada passo no vídeo, sem agente e sem gastar token." },
    { title: "Monta os slides", description: "Cria os slides do mesmo roteiro. Com --render, o agente monta o visual e o Sentry exporta o PDF." },
    { title: "Gera o promo", description: "Cria o vídeo promocional do projeto com o agente, só quando você pede." },
  ],
  en: [
    { title: "Records the request", description: "Keeps your request (PROMPT.md) and creates the list of cases (CASES.md) for the agent to fill in." },
    { title: "Checks the cases", description: "Validates the structure of the list and whether a situation the catalog requires is missing." },
    { title: "Runs the tests", description: "Runs the suite, measures only what you changed and gives the verdict." },
    { title: "Compares runs", description: "Shows what got better or worse since the previous run: tests, coverage and findings." },
    { title: "Builds the manual", description: "Builds the user manual as a PDF from the script, with no agent and no tokens spent." },
    { title: "Records the training", description: "Records the script in the browser and captions every step in the video, with no agent and no tokens spent." },
    { title: "Builds the slides", description: "Creates the slides from the same script. With --render, the agent builds the look and Sentry exports the PDF." },
    { title: "Makes the promo", description: "Creates the project's promo video with the agent, only when you ask." },
  ],
};

const STEPS: Record<"pt" | "en", Step[]> = {
  pt: COMMANDS.map((command, i) => ({ command, ...TEXTS.pt[i], output: OUTPUT[i] })),
  en: COMMANDS.map((command, i) => ({ command, ...TEXTS.en[i], output: OUTPUT[i] })),
};

const TONE_CLASS: Record<Tone, string> = {
  ok: "text-[var(--accent)]",
  okraw: "text-[var(--accent)]",
  warn: "text-[var(--warn)]",
  plain: "text-[var(--text)]/75",
};
const TONE_MARK: Record<Tone, string> = { ok: "✓ ", okraw: "", warn: "⚠ ", plain: "" };

function Terminal({ step }: { step: Step }) {
  return (
    <div className="overflow-hidden rounded-xl border border-[var(--border)] bg-[var(--bg-alt)] shadow-[0_0_60px_-20px_rgba(57,255,20,0.25)]">
      <div className="flex items-center gap-1.5 border-b border-[var(--border)] px-4 py-3">
        <span className="h-2.5 w-2.5 rounded-full bg-[#ff5f56]" />
        <span className="h-2.5 w-2.5 rounded-full bg-[#ffbd2e]" />
        <span className="h-2.5 w-2.5 rounded-full bg-[#27c93f]" />
        <span className="ml-3 text-xs text-[var(--text-muted)]">sentry</span>
      </div>
      <motion.div
        key={step.command}
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35 }}
        className="min-h-[200px] space-y-2 p-5 font-mono text-sm leading-relaxed"
      >
        <p className="break-all text-[var(--text-h)]">
          <span className="text-[var(--accent)]">$ </span>
          {step.command}
        </p>
        {step.output.map((line) => (
          <p key={line.text} className={TONE_CLASS[line.tone]}>
            {TONE_MARK[line.tone]}
            {line.text}
          </p>
        ))}
      </motion.div>
    </div>
  );
}

/** Paginação: pílula branca no passo atual, pontinhos nos outros. Clicável só se receber `onSelect`. */
function Dots({ count, index, onSelect }: { count: number; index: number; onSelect?: (i: number) => void }) {
  const { t } = useLanguage();
  return (
    <div className="flex items-center justify-center gap-2" role={onSelect ? "group" : undefined} aria-hidden={onSelect ? undefined : true}>
      {Array.from({ length: count }, (_, i) => {
        const cls = `h-1.5 rounded-full transition-all duration-300 ${i === index ? "w-5 bg-[var(--text-h)]" : "w-1.5 bg-white/25"}`;
        return onSelect ? (
          <button
            key={i}
            type="button"
            onClick={() => onSelect(i)}
            aria-label={`${t("Ir para o passo", "Go to step")} ${i + 1}`}
            aria-current={i === index}
            className={cls}
          />
        ) : (
          <span key={i} className={cls} />
        );
      })}
    </div>
  );
}

const TURN = { duration: 0.65, ease: [0.65, 0, 0.35, 1] as [number, number, number, number] };

/** Move `pos` (a posição, em passos, do cubo) até `target`, com a curva do giro. */
function useTurnTo(pos: MotionValue<number>, target: number) {
  const reduce = useReducedMotion();
  useEffect(() => {
    if (reduce) pos.set(target);
    else {
      const controls = animate(pos, target, TURN);
      return () => controls.stop();
    }
  }, [pos, target, reduce]);
}

/** Uma face do cubo: fica a (i - pos) quartos de volta da frente. Só as vizinhas aparecem, e o lado
 * que se afasta escurece. */
function CubeFace({ item, i, pos, active }: { item: Step; i: number; pos: MotionValue<number>; active: boolean }) {
  const transform = useTransform(pos, (p) => `rotateY(${(i - p) * 90}deg) translateZ(50cqw)`);
  const opacity = useTransform(pos, (p) => (Math.abs(i - p) <= 1 ? 1 : 0));
  const shade = useTransform(pos, (p) => Math.min(Math.abs(i - p), 1) * 0.65);
  return (
    <motion.div className="absolute inset-0 [backface-visibility:hidden]" style={{ transform, opacity }} aria-hidden={!active}>
      <Terminal step={item} />
      <motion.div style={{ opacity: shade }} className="pointer-events-none absolute inset-0 rounded-xl bg-black" />
    </motion.div>
  );
}

/** A "bolinha do dedo": um círculo translúcido que arrasta o cubo. Só aparece enquanto o cubo está
 * entre duas faces, e anda da direita para a esquerda no mesmo ritmo do giro (e de volta, ao voltar). */
function TouchBall({ pos }: { pos: MotionValue<number> }) {
  const frac = useTransform(pos, (p) => p - Math.floor(p));
  const left = useTransform(frac, (f) => `${82 - f * 58}%`);
  const opacity = useTransform(frac, (f) => Math.min(1, Math.sin(Math.PI * f) * 2.2));
  const scale = useTransform(frac, (f) => 0.82 + 0.22 * Math.sin(Math.PI * f));
  const ripple = useTransform(frac, (f) => 1 + 0.9 * Math.sin(Math.PI * f));
  const rippleOpacity = useTransform(frac, (f) => 0.55 * Math.sin(Math.PI * f));
  return (
    <motion.div aria-hidden="true" style={{ left, opacity }} className="pointer-events-none absolute top-[58%] z-10 -translate-x-1/2 -translate-y-1/2">
      <motion.span style={{ scale: ripple, opacity: rippleOpacity }} className="absolute inset-0 rounded-full border-2 border-white/80" />
      <motion.span
        style={{ scale }}
        className="block h-11 w-11 rounded-full border-2 border-white/70 bg-white/25 shadow-[0_0_18px_rgba(255,255,255,0.25)] backdrop-blur-[1px]"
      />
    </motion.div>
  );
}

/** Cubo de 4 faces que gira em torno do centro. Com mais de 4 passos as faces se revezam: só a frente
 * e as duas vizinhas existem de cada vez, então qualquer quantidade de terminais cabe no mesmo cubo. */
function CubeCarousel({ items, pos, active, ball = false }: { items: Step[]; pos: MotionValue<number>; active: number; ball?: boolean }) {
  return (
    <div className="relative [container-type:inline-size] [perspective:1500px]">
      <div className="relative h-[17rem] [transform-style:preserve-3d] [transform:translateZ(-50cqw)]">
        {items.map((item, i) => (
          <CubeFace key={item.command} item={item} i={i} pos={pos} active={i === active} />
        ))}
      </div>
      {ball && <TouchBall pos={pos} />}
    </div>
  );
}

/** Telas pequenas: o cubo acompanha o dedo; soltar passa para a face mais perto. Setas e pontos também trocam. */
function MobileCube({ items }: { items: Step[] }) {
  const { t } = useLanguage();
  const [index, setIndex] = useState(0);
  const pos = useMotionValue(0);
  const area = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; from: number } | null>(null);
  const last = items.length - 1;
  const go = (to: number) => setIndex(Math.min(last, Math.max(0, to)));
  const step = items[index];

  useTurnTo(pos, index);

  return (
    <div className="mt-10 overflow-hidden lg:hidden">
      <div
        ref={area}
        className="touch-pan-y select-none"
        onPointerDown={(e) => {
          drag.current = { x: e.clientX, from: pos.get() };
          e.currentTarget.setPointerCapture(e.pointerId);
        }}
        onPointerMove={(e) => {
          if (!drag.current) return;
          const width = area.current?.clientWidth ?? 1;
          const dx = e.clientX - drag.current.x;
          pos.set(Math.min(last, Math.max(0, drag.current.from - dx / width)));
        }}
        onPointerUp={() => {
          if (!drag.current) return;
          const delta = pos.get() - drag.current.from;
          drag.current = null;
          const next = Math.min(last, Math.max(0, index + (Math.abs(delta) > 0.15 ? Math.sign(delta) : 0)));
          if (next === index) animate(pos, index, TURN);
          setIndex(next);
        }}
        onPointerCancel={() => {
          drag.current = null;
          animate(pos, index, TURN);
        }}
      >
        <CubeCarousel items={items} pos={pos} active={index} ball />
      </div>

      <div className="mt-6 text-center">
        <p className="text-base font-semibold">
          {index + 1}. {step.title}
        </p>
        <p className="mx-auto mt-1 max-w-sm text-sm text-[var(--text-muted)]">{step.description}</p>
      </div>

      <div className="mt-5 flex items-center justify-center gap-4">
        <button
          type="button"
          onClick={() => go(index - 1)}
          disabled={index === 0}
          aria-label={t("Passo anterior", "Previous step")}
          className="flex h-10 w-10 items-center justify-center rounded-full border border-[var(--border)] text-[var(--text-h)] disabled:opacity-30"
        >
          <span aria-hidden="true">‹</span>
        </button>
        <Dots count={items.length} index={index} onSelect={go} />
        <button
          type="button"
          onClick={() => go(index + 1)}
          disabled={index === last}
          aria-label={t("Próximo passo", "Next step")}
          className="flex h-10 w-10 items-center justify-center rounded-full border border-[var(--border)] text-[var(--text-h)] disabled:opacity-30"
        >
          <span aria-hidden="true">›</span>
        </button>
      </div>
    </div>
  );
}

/** Trilho dos passos (telas grandes): um nó por passo, ligados por uma linha que enche até o passo atual; embaixo, a descrição dele. */
function StepRail({ items, active }: { items: Step[]; active: number }) {
  return (
    <div data-how-rail className="mx-auto mt-10 w-full max-w-6xl">
      <ol className="relative grid" style={{ gridTemplateColumns: `repeat(${items.length}, minmax(0, 1fr))` }}>
        <span aria-hidden="true" className="absolute top-[7px] h-px bg-white/15" style={{ left: `${50 / items.length}%`, right: `${50 / items.length}%` }} />
        <span
          aria-hidden="true"
          className="absolute top-[7px] h-px bg-[var(--accent)] transition-[width] duration-500"
          style={{ left: `${50 / items.length}%`, width: `${(active / (items.length - 1)) * (100 - 100 / items.length)}%` }}
        />
        {items.map((step, i) => (
          <li key={step.command} aria-current={i === active ? "step" : undefined} className="relative flex flex-col items-center gap-3 text-center">
            <span
              className={`h-[15px] w-[15px] rounded-full border-2 transition-all duration-300 ${
                i < active
                  ? "border-[var(--accent)] bg-[var(--accent)]"
                  : i === active
                    ? "border-[var(--accent)] bg-[var(--bg)] shadow-[0_0_14px_var(--accent)]"
                    : "border-white/25 bg-[var(--bg)]"
              }`}
            />
            <span className={`px-1 text-sm font-semibold transition-opacity duration-300 ${i === active ? "opacity-100" : "opacity-40"}`}>
              {i + 1}. {step.title}
            </span>
          </li>
        ))}
      </ol>
      <p key={active} className="mx-auto mt-5 min-h-[2.75rem] max-w-md text-center text-sm leading-relaxed text-[var(--text-muted)]">
        {items[active].description}
      </p>
    </div>
  );
}

export function HowItWorks() {
  const { lang, t } = useLanguage();
  const items = STEPS[lang];
  const track = useRef<HTMLDivElement>(null);
  const terminal = useRef<HTMLDivElement>(null);
  const [active, setActive] = useState(0);
  const pos = useMotionValue(0);
  useTurnTo(pos, active);
  const { scrollYProgress } = useScroll({ target: track, offset: ["start start", "end end"] });

  // Quando o passo muda com a rolagem, o personagem olha para o terminal por um instante e depois volta a seguir o mouse.
  const firstStep = useRef(true);
  useEffect(() => {
    if (firstStep.current) {
      firstStep.current = false;
      return;
    }
    const box = terminal.current?.getBoundingClientRect();
    if (!box) return;
    window.dispatchEvent(new CustomEvent("sentry:gaze", { detail: { x: box.left + box.width / 2, y: box.top + box.height / 2 } }));
    const back = window.setTimeout(() => window.dispatchEvent(new CustomEvent("sentry:gaze", { detail: null })), 1600);
    return () => window.clearTimeout(back);
  }, [active]);

  useMotionValueEvent(scrollYProgress, "change", (v) => {
    setActive(Math.min(items.length - 1, Math.max(0, Math.floor(v * items.length))));
  });

  const heading = (
    <>
      <h2 className="text-center text-3xl font-semibold uppercase tracking-normal sm:text-4xl">
        {t("Como funciona", "How it works")}
      </h2>
      <p className="mx-auto mt-2 max-w-xl text-center text-base text-[var(--text-muted)] sm:text-lg">
        {t("Do pedido ao veredito, e do veredito à documentação: oito comandos.", "From request to verdict, and from verdict to documentation: eight commands.")}
      </p>
    </>
  );

  return (
    <section className="px-6">
      <div className="mx-auto max-w-6xl pb-20 pt-10 lg:hidden">
        <Reveal>{heading}</Reveal>
        <MobileCube items={items} />
      </div>

      {/* Telas grandes: a seção fica fixa e cada rolagem acende o próximo comando. */}
      <div ref={track} data-how-track className="relative mx-auto hidden max-w-6xl lg:block" style={{ height: `${items.length * 55 + 30}vh` }}>
        <div className="sticky top-0 flex h-screen flex-col justify-center">
          <div>{heading}</div>
          <div ref={terminal} className="mx-auto mt-10 w-full max-w-2xl">
            <CubeCarousel items={items} pos={pos} active={active} />
          </div>

          {/* Os passos numa linha só: a linha verde enche conforme a rolagem e o passo atual acende. */}
          <StepRail items={items} active={active} />
        </div>
      </div>
    </section>
  );
}
