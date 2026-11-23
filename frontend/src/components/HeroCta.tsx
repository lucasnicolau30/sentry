import type { CSSProperties } from "react";
import { motion, useReducedMotion } from "motion/react";
import "@fontsource/caveat/700.css";
import { InstallCommand } from "./InstallCommand";
import { useLanguage } from "../i18n/LanguageContext";

/**
 * O convite da hero: um bilhete escrito à mão, em verde, e uma setinha desenhada à mão que sai do lado do personagem e aponta
 * para o comando de instalação (que se copia com um clique). A seta se desenha sozinha depois do aceno.
 */
export function HeroCta({ className = "", style, side = "right" }: { className?: string; style?: CSSProperties; side?: "left" | "right" }) {
  const { t } = useLanguage();
  const reduce = useReducedMotion();
  const draw = (delay: number) =>
    reduce
      ? {}
      : { initial: { pathLength: 0, opacity: 0 }, animate: { pathLength: 1, opacity: 1 }, transition: { delay, duration: 0.8, ease: "easeOut" as const } };

  return (
    <motion.div
      initial={reduce ? false : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 4.0, duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
      data-hero-cta
      className={`flex items-end gap-2 ${side === "left" ? "flex-row-reverse" : ""} ${className}`}
      style={style}
    >
      <svg viewBox="0 0 100 80" fill="none" aria-hidden="true" className={`mb-[6px] w-[clamp(44px,5vw,78px)] shrink-0 overflow-visible ${side === "left" ? "-scale-x-100" : ""}`}>
        {/* A seta, com um pouco de tremido de mão: sai de baixo, faz a curva e termina apontando para o comando. */}
        <motion.path
          d="M8 73 C2 47 19 19 48 17 C68 15.5 83 26 92 40"
          stroke="var(--accent)"
          strokeWidth="5"
          strokeLinecap="round"
          strokeLinejoin="round"
          {...draw(4.2)}
        />
        <motion.path d="M89.9 24.2 L92 40 L77.7 32.9" stroke="var(--accent)" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" {...draw(4.9)} />
      </svg>

      <div className={`flex flex-col gap-1.5 ${side === "left" ? "items-end" : "items-start"}`}>
        <p className={`${side === "left" ? "rotate-[4deg] text-right" : "-rotate-[4deg]"} font-['Caveat',cursive] text-[clamp(27px,2.5vw,40px)] font-bold leading-[0.95] text-[var(--accent)] [text-shadow:0_0_30px_color-mix(in_srgb,var(--accent)_30%,transparent)]`}>
          {t("experimente em um comando:", "try it in one command:")}
        </p>
        <InstallCommand />
      </div>
    </motion.div>
  );
}
