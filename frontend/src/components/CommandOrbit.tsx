import { useEffect, useRef, useState } from "react";
import { motion, useAnimationFrame, useInView, useMotionValue, useMotionValueEvent, useScroll, useTransform, type MotionValue } from "motion/react";
import { useLanguage } from "../i18n/LanguageContext";
import { CARDS, type CommandCard } from "./CommandCards";
import { useGhostTravel } from "./ScrollGhost";
import { Reveal } from "./Reveal";

const CARD_W = 256;
const CARD_H = 156;
const GAP = 16;
const GRID_W = CARD_W * 3 + GAP * 2;
const GRID_H = CARD_H * 3 + GAP * 2;
const HEAD = 190; // a altura reservada ao título dentro da área fixa

// A rolagem da seção, de 0 a 1: os cards surgem, orbitam, voam para a grade e ficam nela.
const ENTRA: [number, number] = [0, 0.09];
const FORMA: [number, number] = [0.55, 0.76];

const trecho = (p: number, [a, b]: [number, number]) => Math.min(1, Math.max(0, (p - a) / (b - a)));
const suave = (t: number) => t * t * (3 - 2 * t);
const mistura = (a: number, b: number, t: number) => a + (b - a) * t;

/** O passo das demonstrações: um só relógio para os nove cards, parado quando a seção está fora da tela. */
function useTick(ativo: boolean) {
  const [tick, setTick] = useState(0);
  useEffect(() => {
    if (!ativo) return;
    const id = window.setInterval(() => setTick((t) => t + 1), 650);
    return () => window.clearInterval(id);
  }, [ativo]);
  return tick;
}

/** O conteúdo do card: o nome, a demonstração e o comando. O hover é o mesmo dos outros cards do site. */
function CardFace({ card, tick, numero }: { card: CommandCard; tick: number; numero: number }) {
  const { lang } = useLanguage();
  return (
    <article
      tabIndex={0}
      className="glow-card flex h-full flex-col rounded-xl border border-white/10 bg-[#121214] p-3 shadow-[0_0_24px_-8px_rgba(0,0,0,0.6)] transition-colors duration-200 hover:border-[var(--accent)]/40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]"
    >
      <h3 className="truncate text-xs font-semibold text-[var(--text-h)]">
        {numero}. {card.title[lang]}
      </h3>
      <div aria-hidden="true" className="flex min-h-0 flex-1 items-center justify-center font-mono text-xs text-white/80">
        <div className="w-full max-w-[200px]">
          <card.Demo tick={tick + numero} />
        </div>
      </div>
      <p className="truncate font-mono text-[11px] text-[var(--accent)]">$ {card.command}</p>
      {/* Para leitores de tela: o que o comando faz. */}
      <p className="sr-only">{card.description[lang]}</p>
    </article>
  );
}

type Palco = { raioX: number; raioY: number; escala: number };

function medirPalco(): Palco {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  // a grade encolhe para caber em janelas baixas ou estreitas
  const escala = Math.min(1, (vh - HEAD - 16) / GRID_H, (vw - 64) / GRID_W);
  const tablet = vw < 1024;
  // no tablet, o card da ponta (o maior mede 1,04 da escala) tem que caber na tela
  const folga = tablet ? vw / 2 - (CARD_W / 2) * 1.04 * escala - 8 : Infinity;
  return {
    raioX: Math.min(500, vw * 0.37, folga),
    // em pé, a órbita ganha na altura o que perde na largura
    raioY: Math.max(150, Math.min(tablet ? 290 : 230, (vh - HEAD) * 0.36)),
    escala,
  };
}

/** Um card no palco: a posição vem da órbita (elipse em perspectiva) e, no fim, do lugar dele na grade. */
function CardNoPalco({ card, i, tick, progresso, giro, palco }: { card: CommandCard; i: number; tick: number; progresso: MotionValue<number>; giro: MotionValue<number>; palco: Palco }) {
  const estado = useTransform([progresso, giro], ([p, g]: number[]) => {
    const entra = suave(trecho(p, ENTRA));
    const forma = suave(trecho(p, FORMA));
    const angulo = (i / CARDS.length) * Math.PI * 2 + g + p * Math.PI * 1.6;
    const fundo = (Math.sin(angulo) + 1) / 2; // 0 atrás, 1 na frente
    const abre = mistura(0.45, 1, entra);
    const orbita = {
      x: Math.cos(angulo) * palco.raioX * abre,
      y: Math.sin(angulo) * palco.raioY * abre,
      escala: (0.7 + 0.34 * fundo) * palco.escala,
      giroY: -Math.cos(angulo) * 18,
      opacidade: 0.45 + 0.55 * fundo,
    };
    const grade = {
      x: ((i % 3) - 1) * (CARD_W + GAP) * palco.escala,
      y: (Math.floor(i / 3) - 1) * (CARD_H + GAP) * palco.escala,
    };
    return {
      x: mistura(orbita.x, grade.x, forma),
      y: mistura(orbita.y, grade.y, forma),
      escala: mistura(orbita.escala, palco.escala, forma),
      giroY: mistura(orbita.giroY, 0, forma),
      opacidade: entra * mistura(orbita.opacidade, 1, forma),
      desfoque: (1 - entra) * 10,
      camada: forma > 0.5 ? 20 : Math.round(fundo * 18) + 1,
    };
  });
  const x = useTransform(estado, (s) => s.x - CARD_W / 2);
  const y = useTransform(estado, (s) => s.y - CARD_H / 2);
  const scale = useTransform(estado, (s) => s.escala);
  const rotateY = useTransform(estado, (s) => s.giroY);
  const opacity = useTransform(estado, (s) => s.opacidade);
  const filter = useTransform(estado, (s) => (s.desfoque > 0.1 ? `blur(${s.desfoque}px)` : "none"));
  const zIndex = useTransform(estado, (s) => s.camada);
  return (
    <motion.li data-command-card className="absolute left-1/2 top-1/2" style={{ x, y, scale, rotateY, opacity, filter, zIndex, width: CARD_W, height: CARD_H }}>
      <CardFace card={card} tick={tick} numero={i + 1} />
    </motion.li>
  );
}

/** Computador e tablet: a seção fica fixa e a rolagem leva os cards da órbita até a grade. */
function Orbita({ heading }: { heading: React.ReactNode }) {
  const track = useRef<HTMLDivElement>(null);
  const visivel = useInView(track);
  const tick = useTick(visivel);
  const { scrollYProgress } = useScroll({ target: track, offset: ["start start", "end end"] });
  const giro = useMotionValue(0);
  const parado = useRef(false);
  const [palco, setPalco] = useState(medirPalco);

  useEffect(() => {
    const on = () => setPalco(medirPalco());
    window.addEventListener("resize", on);
    return () => window.removeEventListener("resize", on);
  }, []);

  // A órbita anda sozinha; para com o mouse em cima de um card, para dar para ler.
  useAnimationFrame((_, delta) => {
    if (visivel && !parado.current) giro.set(giro.get() + delta * 0.00015);
  });
  useMotionValueEvent(scrollYProgress, "change", (p) => {
    if (p >= FORMA[1]) parado.current = false;
  });

  return (
    <div ref={track} data-how-track className="relative h-[340vh]">
      <div className="sticky top-0 flex h-screen flex-col overflow-hidden pt-[4.5vh]">
        <div>{heading}</div>
        <div className="relative flex-1">
          {/* O lugar do fantasminha, no meio da órbita (ver ScrollGhost). */}
          <div data-ghost-orbit aria-hidden="true" className="absolute left-1/2 top-1/2 aspect-[900/1020] w-[clamp(130px,13vw,200px)] -translate-x-1/2 -translate-y-1/2" />
          {/* A área da grade: o "O que o Sentry confere" mede por ela o vão até o título dele. */}
          <div data-how-rail aria-hidden="true" className="pointer-events-none absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2" style={{ width: GRID_W * palco.escala, height: GRID_H * palco.escala }} />
          <ol
            className="absolute inset-0 [perspective:1400px]"
            onPointerOver={(e) => {
              if ((e.target as HTMLElement).closest("article")) parado.current = true;
            }}
            onPointerOut={() => {
              parado.current = false;
            }}
          >
            {CARDS.map((card, i) => (
              <CardNoPalco key={card.command} card={card} i={i} tick={tick} progresso={scrollYProgress} giro={giro} palco={palco} />
            ))}
          </ol>
        </div>
      </div>
    </div>
  );
}

/** Celular, janela baixa ou "reduzir movimento": os mesmos cards numa grade parada. */
function Grade({ heading, animar }: { heading: React.ReactNode; animar: boolean }) {
  const area = useRef<HTMLDivElement>(null);
  const tick = useTick(useInView(area) && animar);
  return (
    <div ref={area} data-how-grid className="mx-auto max-w-5xl pb-14 pt-10 sm:pb-20">
      <Reveal>{heading}</Reveal>
      <ol className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {CARDS.map((card, i) => (
          <li key={card.command} data-command-card style={{ height: CARD_H }}>
            {/* parada, cada demonstração mostra o quadro já completo */}
            <CardFace card={card} tick={animar ? tick : 4 - (i + 1) + 60} numero={i + 1} />
          </li>
        ))}
      </ol>
    </div>
  );
}

export function CommandOrbit() {
  const { t } = useLanguage();
  const orbita = useGhostTravel(); // computador ou tablet, sem "reduzir movimento"
  const reduce = typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const heading = (
    <>
      <h2 className="text-center text-3xl font-semibold uppercase tracking-normal sm:text-4xl">{t("Como funciona", "How it works")}</h2>
      <p className="mx-auto mt-2 max-w-xl text-center text-base text-[var(--text-muted)] sm:text-lg">
        {t("Do pedido ao veredito, e do veredito à documentação.", "From request to verdict, and from verdict to documentation.")}
      </p>
    </>
  );
  return <section className="px-6">{orbita ? <Orbita heading={heading} /> : <Grade heading={heading} animar={!reduce} />}</section>;
}
