import { useEffect, useState, type CSSProperties } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { useLanguage } from "../i18n/LanguageContext";

const LINES = {
  pt: [
    "Oi! Eu sou o Sentry.",
    "Seu agente escreveu o código. Eu confiro se ele foi testado.",
    "Valido os casos de teste, olho o que mudou e dou o veredito.",
    "E ainda deixo o vídeo, o manual e os slides com a cara da sua aplicação.",
  ],
  en: [
    "Hi! I'm Sentry.",
    "Your agent wrote the code. I check that it was tested.",
    "I validate the test cases, look at what changed and give the verdict.",
    "And I make the video, manual and slides look like your application.",
  ],
};

/** O balão de fala do personagem: digita uma frase de cada vez, passa para a próxima sozinho e termina na frase sobre o que ele entrega. */
export function SpeechBubble({ className = "", style }: { className?: string; style?: CSSProperties }) {
  const { lang } = useLanguage();
  const reduce = useReducedMotion();
  const lines = LINES[lang];
  const last = lines.length - 1;
  const [shown, setShown] = useState(false);
  const [line, setLine] = useState(reduce ? last : 0);
  const [typed, setTyped] = useState(reduce ? lines[last].length : 0);

  // O balão aparece junto com o aceno.
  useEffect(() => {
    if (reduce) {
      setShown(true);
      return;
    }
    const id = window.setTimeout(() => setShown(true), 1400);
    return () => window.clearTimeout(id);
  }, [reduce]);

  // Digita a frase atual e, quando termina, espera e passa para a próxima.
  useEffect(() => {
    if (!shown || reduce) return;
    const text = lines[line];
    if (typed < text.length) {
      const id = window.setTimeout(() => setTyped((n) => n + 1), 26);
      return () => window.clearTimeout(id);
    }
    if (line < last) {
      const id = window.setTimeout(() => {
        setLine((n) => n + 1);
        setTyped(0);
      }, 1900);
      return () => window.clearTimeout(id);
    }
  }, [shown, typed, line, lines, last, reduce]);

  const done = line === last && typed >= lines[last].length;

  return (
    <AnimatePresence>
      {shown && (
        <motion.div
          initial={{ opacity: 0, scale: 0.85, y: 12 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          transition={{ type: "spring", stiffness: 260, damping: 20 }}
          style={{ transformOrigin: "0% 100%", containerType: "inline-size", ...style }}
          className={`text-left text-white ${className}`}
        >
          {/* O contorno do balão: uma elipse com a ponta curva embaixo à esquerda, num único traço.
              O traço mantém a espessura mesmo quando o balão estica (non-scaling-stroke). */}
          <svg aria-hidden="true" viewBox="0 0 100 100" preserveAspectRatio="none" className="pointer-events-none absolute inset-0 h-full w-full overflow-visible">
            <path
              d="M41.5 87.3 A49 43 0 1 0 21.9 80.2 L-5 97.8 C22 96.2 33 92.5 41.5 87.3 Z"
              fill="#0a0a0a"
              stroke="#ffffff"
              strokeLinejoin="round"
              vectorEffect="non-scaling-stroke"
              style={{ strokeWidth: "clamp(2px, 1cqw, 4.5px)" }}
            />
          </svg>

          <div className="relative px-[14cqw] pb-[16cqw] pt-[11cqw]">
            {/* O texto completo, invisível, reserva o tamanho do balão para ele não pular a cada letra. */}
            <p className="invisible text-[clamp(13px,4.5cqw,23px)] font-semibold leading-snug tracking-[-0.01em]" aria-hidden="true">
              {lines[line]}
            </p>
            <p className="absolute inset-x-[14cqw] top-[11cqw] text-[clamp(13px,4.5cqw,23px)] font-semibold leading-snug tracking-[-0.01em]" aria-hidden="true">
              {lines[line].slice(0, typed)}
              {!done && <span className="ml-0.5 inline-block h-[1em] w-[2px] translate-y-[2px] animate-caret-blink bg-white" />}
            </p>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
