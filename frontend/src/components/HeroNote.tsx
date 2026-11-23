import type { CSSProperties } from "react";
import { motion, useReducedMotion } from "motion/react";
import "@fontsource/caveat/700.css";
import { useLanguage } from "../i18n/LanguageContext";

/**
 * Um bilhete escrito à mão, com a frase do personagem: o agente jura que testou, ele confere, e ainda deixa vídeo, manual e slides prontos.
 * Uma seta desenhada à mão liga o bilhete ao personagem. Em `side="left"` (desktop), o bilhete fica à esquerda dele e a seta, do mesmo
 * tamanho da do convite, fica embaixo do texto, com a barriguinha para baixo, apontando para ele. Na versão padrão (celular), a seta
 * fica ao lado do texto; em `flip`, aponta para cima.
 */
export function HeroNote({ className = "", style, flip = false, side = "right" }: { className?: string; style?: CSSProperties; flip?: boolean; side?: "left" | "right" }) {
  const { t } = useLanguage();
  const reduce = useReducedMotion();
  const draw = (delay: number) =>
    reduce
      ? {}
      : { initial: { pathLength: 0, opacity: 0 }, animate: { pathLength: 1, opacity: 1 }, transition: { delay, duration: 0.8, ease: "easeOut" as const } };
  const stroke = { stroke: "var(--accent)", strokeWidth: 5, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };

  const text = (
    <div className={`w-[clamp(200px,21vw,320px)] font-['Caveat',cursive] font-bold ${side === "left" ? "-rotate-[3deg] text-right" : "rotate-[3deg]"}`}>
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

  if (side === "left") {
    return (
      <motion.div data-hero-note {...enter} className={`flex flex-col items-end gap-1 ${className}`} style={style}>
        {text}
        {/* A seta sai de baixo do texto, desce, faz a barriguinha e sobe apontando para o personagem. */}
        <svg viewBox="0 0 100 80" fill="none" aria-hidden="true" className="mr-1 w-[clamp(44px,5vw,78px)] shrink-0 overflow-visible">
          <motion.path d="M10 8 C8 36 14 62 40 64 C62 65.5 78 56 90 44" {...stroke} {...draw(5.6)} />
          <motion.path d="M74.6 48.7 L90 44 L85.3 59.4" {...stroke} {...draw(6.3)} />
        </svg>
      </motion.div>
    );
  }

  return (
    <motion.div data-hero-note {...enter} className={`flex items-start gap-1.5 ${className}`} style={style}>
      <svg viewBox="0 0 100 80" fill="none" aria-hidden="true" className={`mt-1 w-[clamp(40px,4.4vw,66px)] shrink-0 overflow-visible ${flip ? "-scale-y-100" : ""}`}>
        {/* A seta sai do bilhete, faz a curva e termina apontando para o personagem. */}
        <motion.path d="M92 12 C72 0 30 6 13 38" {...stroke} {...draw(5.6)} />
        <motion.path d="M25.9 30.2 L12 38 L13.3 22.1" {...stroke} {...draw(6.3)} />
      </svg>
      {text}
    </motion.div>
  );
}
