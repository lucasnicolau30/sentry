import { useEffect, useState } from "react";
import { useReducedMotion } from "motion/react";
import { useLanguage } from "../i18n/LanguageContext";

/* ── Quatro terminais pequenos: cada um mostra um comando real da CLI trabalhando ───────── */

type Line = { ok?: boolean; text: string };
type Script = { title: { pt: string; en: string }; command: string; output: { pt: Line[]; en: Line[] } };

const SCRIPTS: Script[] = [
  {
    title: { pt: "testes", en: "tests" },
    command: "sentry review",
    output: {
      pt: [{ ok: true, text: "matriz de casos completa" }, { text: "cobertura: 100%" }, { ok: true, text: "veredito: aprovado" }],
      en: [{ ok: true, text: "case matrix complete" }, { text: "coverage: 100%" }, { ok: true, text: "verdict: approved" }],
    },
  },
  {
    title: { pt: "vídeo", en: "video" },
    command: "sentry promo",
    output: {
      pt: [{ text: "lendo o site do projeto..." }, { ok: true, text: "vídeo promocional pronto" }, { text: ".sentry/video/promo-pt.mp4" }],
      en: [{ text: "reading the project site..." }, { ok: true, text: "promo video ready" }, { text: ".sentry/video/promo-en.mp4" }],
    },
  },
  {
    title: { pt: "manual", en: "manual" },
    command: "sentry manual",
    output: {
      pt: [{ text: "9 seções a partir dos roteiros" }, { ok: true, text: "manual em PDF atualizado" }, { text: ".sentry/manual/manual-pt.pdf" }],
      en: [{ text: "9 sections from the scripts" }, { ok: true, text: "PDF manual updated" }, { text: ".sentry/manual/manual-pt.pdf" }],
    },
  },
  {
    title: { pt: "slides", en: "slides" },
    command: "sentry slides",
    output: {
      pt: [{ text: "roteiro lido: 10 slides" }, { ok: true, text: "apresentação montada" }, { text: "sentry-uso-pt.pdf" }],
      en: [{ text: "script read: 10 slides" }, { ok: true, text: "deck assembled" }, { text: "sentry-uso-pt.pdf" }],
    },
  },
  {
    title: { pt: "novo", en: "new" },
    command: "sentry new login",
    output: {
      pt: [{ text: "pedido guardado em PROMPT.md" }, { ok: true, text: "CASES.md pronto" }],
      en: [{ text: "request saved to PROMPT.md" }, { ok: true, text: "CASES.md ready" }],
    },
  },
  {
    title: { pt: "matriz", en: "matrix" },
    command: "sentry check login",
    output: {
      pt: [{ text: "6 casos, 2 campos" }, { ok: true, text: "estrutura válida" }, { ok: true, text: "classes cobertas" }],
      en: [{ text: "6 cases, 2 fields" }, { ok: true, text: "valid structure" }, { ok: true, text: "classes covered" }],
    },
  },
  {
    title: { pt: "mapa", en: "map" },
    command: "sentry status",
    output: {
      pt: [{ text: "mapa da aplicação inteira" }, { text: "onde nenhum teste alcança" }, { ok: true, text: "lacunas listadas no relatório" }],
      en: [{ text: "whole-application map" }, { text: "where no test reaches" }, { ok: true, text: "gaps listed in the report" }],
    },
  },
  {
    title: { pt: "treinamento", en: "training" },
    command: "sentry training",
    output: {
      pt: [{ text: "gravando o roteiro no Playwright" }, { ok: true, text: "vídeo de treinamento pronto" }, { text: "training-sentry-uso-pt.mp4" }],
      en: [{ text: "recording the script in Playwright" }, { ok: true, text: "training video ready" }, { text: "training-sentry-uso-pt.mp4" }],
    },
  },
];

type Frame = { typed: number; shown: number };

const rand = (min: number, max: number) => min + Math.random() * (max - min);

/** Cada terminal some, espera um tempo sorteado, reaparece e digita. Como o sorteio muda a cada ciclo, a ordem em que eles surgem muda sempre. */
function useTerminalLoop(command: string, total: number, still: boolean): Frame {
  const [frame, setFrame] = useState<Frame>(still ? { typed: command.length, shown: total } : { typed: -1, shown: 0 });

  useEffect(() => {
    if (still) return;
    const { typed, shown } = frame;
    let id: ReturnType<typeof setTimeout>;
    if (typed < 0) {
      id = setTimeout(() => setFrame({ typed: 0, shown: 0 }), rand(300, 4200));
    } else if (typed < command.length) {
      id = setTimeout(() => setFrame({ typed: typed + 1, shown }), 55);
    } else if (shown < total) {
      id = setTimeout(() => setFrame({ typed, shown: shown + 1 }), shown === 0 ? 500 : 420);
    } else {
      id = setTimeout(() => setFrame({ typed: -1, shown: 0 }), rand(3500, 5500));
    }
    return () => clearTimeout(id);
  }, [frame, command, total, still]);

  return frame;
}

/** Mesmo padrão dos terminais da aplicação (TerminalWindow): card escuro, três bolinhas, título "sentry" e texto monoespaçado. */
function MiniTerminal({ script, still, className = "" }: { script: Script; still: boolean; className?: string }) {
  const { lang } = useLanguage();
  const lines = script.output[lang];
  const { typed, shown } = useTerminalLoop(script.command, lines.length, still);
  const waiting = typed < 0 || typed < script.command.length || shown === 0;
  const visible = typed >= 0;

  return (
    <div
      data-terminal-card
      className={`overflow-hidden rounded-xl border border-[var(--border)] text-left bg-[var(--bg-alt)] shadow-[0_0_24px_-8px_rgba(0,0,0,0.6)] transition-[opacity,transform] duration-500 ease-out [container-type:inline-size] ${
        visible ? "translate-y-0 opacity-100" : "translate-y-3 opacity-0"
      } ${className}`}
    >
      <div className="flex items-center gap-[2.4cqw] border-b border-[var(--border)] px-[5.5cqw] py-[3cqw]">
        <span className="h-[3.2cqw] w-[3.2cqw] min-h-2 min-w-2 rounded-full bg-[#ff5f56]" />
        <span className="h-[3.2cqw] w-[3.2cqw] min-h-2 min-w-2 rounded-full bg-[#ffbd2e]" />
        <span className="h-[3.2cqw] w-[3.2cqw] min-h-2 min-w-2 rounded-full bg-[#27c93f]" />
        <span className="ml-[2cqw] font-mono text-[4.4cqw] text-[var(--text)]/60">sentry</span>
      </div>
      <div className="h-[42cqw] px-[5.5cqw] py-[4cqw] font-mono text-[5.2cqw] leading-[1.55]">
        <p className="whitespace-nowrap text-[var(--text-h)]">
          <span className="text-[var(--accent)]">$ </span>
          {typed < 0 ? "" : script.command.slice(0, typed)}
          {waiting && <span className="ml-0.5 inline-block h-[1em] w-[2px] translate-y-[2px] animate-caret-blink bg-[var(--accent)]" />}
        </p>
        {lines.slice(0, shown).map((line) => (
          <p key={line.text} className={`truncate ${line.ok ? "text-[var(--accent)]" : "text-[var(--text)]/70"}`}>
            {line.ok ? "✓ " : "  "}
            {line.text}
          </p>
        ))}
      </div>
    </div>
  );
}

/* Telas grandes: os oito terminais ficam nas bordas da hero, em posições propositalmente irregulares: cada um tem o centro (em % do hero),
 * um tamanho relativo, uma inclinação e um ritmo de flutuação próprios. Ordem de SCRIPTS: review, promo, manual, slides, new, check, status, training.
 * Nenhum encosta no outro nem no texto (conferido em 1024 a 1920 px). */
type Spot = { x: number; y: number; scale: number; tilt: number; float: number };
const SPOTS: Spot[] = [
  { x: 10, y: 80, scale: 0.96, tilt: 1.6, float: 7.4 }, // review
  { x: 91.5, y: 78, scale: 0.9, tilt: -1.2, float: 6.2 }, // promo
  { x: 10, y: 35, scale: 1.0, tilt: -1.8, float: 8.1 }, // manual
  { x: 90, y: 33, scale: 0.92, tilt: 1.1, float: 6.8 }, // slides
  { x: 9.8, y: 13, scale: 1.0, tilt: -0.9, float: 7.7 }, // new
  { x: 90.2, y: 12, scale: 0.98, tilt: 2, float: 6.5 }, // check
  { x: 76, y: 90, scale: 0.94, tilt: -1.4, float: 8.4 }, // status
  { x: 26, y: 90, scale: 0.94, tilt: 1.5, float: 7 }, // training
];

/** Camada de fundo do hero (só telas grandes): terminais em octógono em volta do texto. */
export function HeroTerminals() {
  const still = !!useReducedMotion();
  return (
    <div className="pointer-events-none absolute inset-0 hidden lg:block" aria-hidden="true">
      {SCRIPTS.map((script, i) => (
        <div
          key={script.command}
          data-terminal
          className={`absolute -translate-x-1/2 -translate-y-1/2 ${i >= 6 ? "max-xl:hidden" : ""}`}
          style={{
            left: `${SPOTS[i].x}%`,
            top: `${SPOTS[i].y}%`,
            width: `calc(clamp(182px, 15.5vw, 236px) * ${SPOTS[i].scale})`,
            rotate: `${SPOTS[i].tilt}deg`,
          }}
        >
          <div
            className={still ? "" : "animate-[sentry-float_7s_ease-in-out_infinite] motion-reduce:animate-none"}
            style={{ animationDelay: `${i * 0.7}s`, animationDuration: `${SPOTS[i].float}s` }}
          >
            <MiniTerminal script={script} still={still} />
          </div>
        </div>
      ))}
    </div>
  );
}

/** Celular e tablet: os mesmos terminais, em grade abaixo do subtítulo. */
export function HeroTerminalsGrid() {
  const still = !!useReducedMotion();
  return (
    <div className="mt-10 grid w-full max-w-xl grid-cols-1 gap-4 px-6 sm:grid-cols-2 lg:hidden" aria-hidden="true">
      {SCRIPTS.slice(0, 4).map((script) => (
        <MiniTerminal key={script.command} script={script} still={still} />
      ))}
    </div>
  );
}
