import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { Reveal } from "./Reveal";
import { useLanguage } from "../i18n/LanguageContext";
import { GlowArrowLeftIcon, GlowArrowRightIcon } from "./ui/glow-icons";

/**
 * "Um roteiro, quatro entregas": manual, treino, slides e promo num carrossel de cards, cada um com uma ilustração em
 * linha tracejada. Fica entre "O que o Sentry confere" e o vídeo promocional. Para tirar da home, é só remover o
 * `<Deliverables />` de App.tsx: nada mais depende deste arquivo.
 */

const LINE = "rgba(255,255,255,0.28)";
const SOFT = "rgba(255,255,255,0.10)";
const ACCENT = "var(--accent)";

/** Moldura tracejada comum às quatro ilustrações. */
function Frame({ children }: { children: ReactNode }) {
  return (
    <svg viewBox="0 0 320 180" className="h-full w-full" fill="none" aria-hidden="true">
      <rect x="1" y="1" width="318" height="178" rx="10" stroke={LINE} strokeDasharray="2 4" />
      {children}
    </svg>
  );
}

function ManualArt() {
  return (
    <Frame>
      <rect x="112" y="22" width="96" height="136" rx="6" fill="#141414" stroke={LINE} />
      <rect x="124" y="36" width="44" height="6" rx="3" fill={ACCENT} />
      <rect x="124" y="52" width="72" height="4" rx="2" fill={SOFT} />
      <rect x="124" y="62" width="64" height="4" rx="2" fill={SOFT} />
      <rect x="124" y="76" width="72" height="34" rx="4" fill={SOFT} stroke={LINE} strokeDasharray="2 3" />
      <rect x="124" y="120" width="72" height="4" rx="2" fill={SOFT} />
      <rect x="124" y="130" width="52" height="4" rx="2" fill={SOFT} />
      <rect x="232" y="40" width="48" height="18" rx="4" fill="#141414" stroke={LINE} />
      <text x="256" y="53" textAnchor="middle" fontSize="10" fill={ACCENT} fontFamily="monospace">PDF</text>
      <path d="M208 52 H232" stroke={LINE} strokeDasharray="2 3" />
    </Frame>
  );
}

function TrainingArt() {
  return (
    <Frame>
      <rect x="52" y="24" width="216" height="132" rx="8" fill="#141414" stroke={LINE} />
      <circle cx="68" cy="38" r="3" fill="#ff5f56" />
      <circle cx="80" cy="38" r="3" fill="#ffbd2e" />
      <circle cx="92" cy="38" r="3" fill="#27c93f" />
      <rect x="68" y="54" width="70" height="8" rx="4" fill={SOFT} />
      <rect x="68" y="70" width="110" height="30" rx="4" fill={SOFT} stroke={LINE} strokeDasharray="2 3" />
      <rect x="196" y="76" width="56" height="18" rx="4" fill={ACCENT} />
      <path d="M232 98 l0 14 l5 -4 l4 8 l3 -1 l-4 -8 l6 0 z" fill="#fff" />
      <rect x="52" y="124" width="216" height="32" rx="0" fill="rgba(0,0,0,0.45)" />
      <rect x="72" y="136" width="130" height="6" rx="3" fill="#fff" opacity="0.8" />
    </Frame>
  );
}

function SlidesArt() {
  return (
    <Frame>
      {[
        { x: 52, y: 40, n: "1" },
        { x: 100, y: 30, n: "2" },
        { x: 148, y: 20, n: "3" },
      ].map((s) => (
        <g key={s.n}>
          <rect x={s.x} y={s.y} width="130" height="96" rx="6" fill="#141414" stroke={LINE} />
          <rect x={s.x + 12} y={s.y + 14} width="50" height="6" rx="3" fill={s.n === "3" ? ACCENT : SOFT} />
          <rect x={s.x + 12} y={s.y + 30} width="84" height="4" rx="2" fill={SOFT} />
          <rect x={s.x + 12} y={s.y + 40} width="70" height="4" rx="2" fill={SOFT} />
          <text x={s.x + 116} y={s.y + 14} textAnchor="middle" fontSize="9" fill={LINE} fontFamily="monospace">{s.n}</text>
        </g>
      ))}
      <rect x="160" y="82" width="42" height="18" rx="4" fill={ACCENT} />
    </Frame>
  );
}

function PromoArt() {
  return (
    <Frame>
      <rect x="56" y="22" width="208" height="116" rx="8" fill="#141414" stroke={LINE} />
      <circle cx="160" cy="76" r="22" fill={SOFT} stroke={ACCENT} />
      <path d="M153 64 L175 76 L153 88 Z" fill={ACCENT} />
      <rect x="72" y="122" width="176" height="4" rx="2" fill={SOFT} />
      <rect x="72" y="122" width="64" height="4" rx="2" fill={ACCENT} />
      <g stroke={LINE} strokeDasharray="2 3">
        {[0, 1, 2, 3, 4].map((i) => (
          <path key={i} d={`M${72 + i * 44} 150 V164`} />
        ))}
      </g>
    </Frame>
  );
}

const ITEMS = {
  pt: [
    { art: <ManualArt />, title: "Manual em PDF", text: "Sai do roteiro, sem agente e sem gastar token." },
    { art: <TrainingArt />, title: "Vídeo de treinamento", text: "Grava o roteiro no navegador e legenda cada passo." },
    { art: <SlidesArt />, title: "Slides", text: "Mesma estrutura em todo projeto: só a marca muda." },
    { art: <PromoArt />, title: "Vídeo promocional", text: "O agente monta o vídeo do projeto, só quando você pede." },
  ],
  en: [
    { art: <ManualArt />, title: "PDF manual", text: "Comes from the script, with no agent and no tokens spent." },
    { art: <TrainingArt />, title: "Training video", text: "Records the script in the browser and captions every step." },
    { art: <SlidesArt />, title: "Slides", text: "Same structure in every project: only the brand changes." },
    { art: <PromoArt />, title: "Promo video", text: "The agent builds the project video, only when you ask." },
  ],
};

export function Deliverables() {
  const { lang, t } = useLanguage();
  const items = ITEMS[lang];
  const track = useRef<HTMLDivElement>(null);
  const [edge, setEdge] = useState({ start: true, end: false });

  const measure = useCallback(() => {
    const el = track.current;
    if (!el) return;
    setEdge({ start: el.scrollLeft <= 4, end: el.scrollLeft + el.clientWidth >= el.scrollWidth - 4 });
  }, []);

  useEffect(() => {
    measure();
    window.addEventListener("resize", measure);
    return () => window.removeEventListener("resize", measure);
  }, [measure]);

  const go = (dir: 1 | -1) => {
    const el = track.current;
    if (!el) return;
    const card = el.querySelector<HTMLElement>("[data-card]");
    el.scrollBy({ left: dir * ((card?.offsetWidth ?? 320) + 16), behavior: "smooth" });
  };

  const arrow =
    "absolute top-[38%] z-10 hidden h-10 w-10 -translate-y-1/2 items-center justify-center rounded-full border border-[var(--border)] bg-[var(--bg)]/90 text-[var(--text-h)] backdrop-blur transition-opacity duration-200 hover:border-[var(--accent)]/50 disabled:pointer-events-none disabled:opacity-0 md:flex";

  return (
    <section id="entregas" className="relative mx-auto max-w-6xl px-6 py-20">
      <Reveal>
        <h2 className="text-center text-3xl font-semibold uppercase tracking-normal sm:text-4xl">
          {t("Um roteiro, quatro entregas", "One script, four deliverables")}
        </h2>
        <p className="mx-auto mt-2 max-w-xl text-center text-base text-[var(--text)]/60 sm:text-lg">
          {t(
            "Manual, treino, slides e promo saem do mesmo repositório, com a mesma estrutura em todo projeto.",
            "Manual, training, slides and promo come from the same repository, with the same structure in every project.",
          )}
        </p>
      </Reveal>

      <Reveal className="relative mt-10">
        <button type="button" aria-label={t("Anterior", "Previous")} disabled={edge.start} onClick={() => go(-1)} className={`${arrow} left-1`}>
          <GlowArrowLeftIcon className="h-4 w-4" />
        </button>
        <button type="button" aria-label={t("Próximo", "Next")} disabled={edge.end} onClick={() => go(1)} className={`${arrow} right-1`}>
          <GlowArrowRightIcon className="h-4 w-4" />
        </button>

        <div
          ref={track}
          onScroll={measure}
          className="flex snap-x snap-mandatory gap-4 overflow-x-auto pb-2 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
        >
          {items.map((item) => (
            <Link
              key={item.title}
              to="/docs"
              data-card
              className="glow-card group flex w-[82%] shrink-0 snap-start cursor-pointer flex-col rounded-xl border border-[var(--border)] bg-[var(--bg-alt)] p-4 transition-colors duration-200 hover:border-[var(--accent)]/40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)] sm:w-[46%] lg:w-[calc((100%-3rem)/4)]"
            >
              <div className="aspect-[16/9] w-full">{item.art}</div>
              <div className="mt-5 flex items-start justify-between gap-3">
                <h3 className="text-lg font-semibold text-[var(--text-h)] transition-colors duration-150 ease-out group-hover:text-[var(--accent)]">{item.title}</h3>
                <svg
                  viewBox="0 0 16 16"
                  className="mt-1.5 h-4 w-4 shrink-0 text-[var(--text-h)] transition-[color,transform] duration-200 ease-out group-hover:-translate-y-0.5 group-hover:translate-x-0.5 group-hover:text-[var(--accent)] motion-reduce:transition-colors motion-reduce:group-hover:transform-none"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.5"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <path d="M4.5 11.5l7-7M5.5 4.5h6v6" />
                </svg>
              </div>
              <p className="mt-2 flex-1 text-[15px] leading-relaxed text-[var(--text)]/70">{item.text}</p>
            </Link>
          ))}
        </div>
      </Reveal>
    </section>
  );
}
