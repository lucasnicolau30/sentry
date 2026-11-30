import type { CSSProperties } from "react";
import { motion, useReducedMotion } from "motion/react";
import "@fontsource/caveat/700.css";
import { useLanguage } from "../i18n/LanguageContext";

/**
 * Um bilhete escrito à mão, com a frase do personagem: o agente jura que testou, ele confere, e ainda deixa vídeo, manual e slides prontos.
 * Uma seta desenhada à mão liga o bilhete ao personagem. Em `side="left"` (desktop), o bilhete fica à esquerda dele e a seta, do mesmo
 * tamanho da do convite, fica embaixo do texto, com a barriguinha para baixo, apontando para ele. Em `side="above"` (celular e
 * tablet), o texto fica acima do personagem e a mesma seta (`HeroNoteArrow`) é posicionada junto dele.
 */
export function HeroNoteArrow({ className = "", style, alta = false }: { className?: string; style?: CSSProperties; alta?: boolean }) {
  const reduce = useReducedMotion();
  const draw = (delay: number) =>
    reduce
      ? {}
      : { initial: { pathLength: 0, opacity: 0 }, animate: { pathLength: 1, opacity: 1 }, transition: { delay, duration: 0.8, ease: "easeOut" as const } };
  const stroke = { stroke: "var(--accent)", strokeWidth: alta ? 2.6 : 5, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };

  /* A seta sai de baixo do texto, desce, faz a barriguinha e sobe apontando para o personagem. */
  return (
    <svg data-hero-seta="bilhete" viewBox={alta ? "0 0 60 140" : "0 0 100 80"} fill="none" aria-hidden="true" className={`shrink-0 overflow-visible ${className}`} style={style}>
      <motion.path d={alta ? "M12 4 C2 40 0 104 26 112 C38 115 47 110 54 100" : "M10 8 C8 36 14 62 40 64 C62 65.5 78 56 90 44"} {...stroke} {...draw(5.6)} />
      <motion.path d={alta ? "M40.6 104.1 L54 100 L54.7 114" : "M74.6 48.7 L90 44 L85.3 59.4"} {...stroke} {...draw(6.3)} />
    </svg>
  );
}

export function HeroNote({ className = "", style, side = "left" }: { className?: string; style?: CSSProperties; side?: "left" | "above" }) {
  const { t } = useLanguage();
  const reduce = useReducedMotion();
  const above = side === "above";

  const text = (
    <div className={`-rotate-[3deg] font-['Caveat',cursive] font-bold ${above ? "w-[clamp(260px,76vw,340px)] text-center" : "w-[clamp(200px,21vw,320px)] text-right"}`}>
      {/* A tensão: o agente diz que testou; o Sentry confere. */}
      <p className="text-[clamp(30px,2.8vw,46px)] leading-[0.95] text-[var(--text-h)]">
        {t("seu agente jura que testou. eu confiro.", "your agent swears it tested. I check.")}
      </p>
      {/* O resto do que ele faz, bem menor. */}
      <p className="mt-2 text-[clamp(21px,1.75vw,29px)] leading-[0.98] text-[var(--text-h)]/75">
        {t("e ainda deixo o vídeo, o manual e os slides com a cara do seu app.", "and I leave the video, manual and slides in your app's own look.")}
      </p>
    </div>
  );

  const enter = {
    initial: reduce ? (false as const) : { opacity: 0, y: 8 },
    animate: { opacity: 1, y: 0 },
    transition: { delay: 5.4, duration: 0.6, ease: [0.16, 1, 0.3, 1] as [number, number, number, number] },
  };

  return (
    <motion.div data-hero-note {...enter} className={`flex flex-col gap-1 ${above ? "items-center" : "items-end"} ${className}`} style={style}>
      {text}
      {!above && <HeroNoteArrow className="mr-1 w-[clamp(44px,5vw,78px)]" />}
    </motion.div>
  );
}
