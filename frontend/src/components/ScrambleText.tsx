import { useEffect, useRef, useState } from "react";
import { useReducedMotion } from "motion/react";

const GLYPHS = "01<>/_#$%&*+=?";

/** Palavra que se "decodifica": letras embaralhadas se resolvem uma a uma, da esquerda para a direita. */
export function ScrambleText({
  children,
  className,
  delay = 0,
  duration = 1100,
}: {
  children: string;
  className?: string;
  delay?: number;
  duration?: number;
}) {
  const reduce = useReducedMotion();
  const [shown, setShown] = useState(reduce ? children : "");
  const raf = useRef(0);

  useEffect(() => {
    if (reduce) {
      setShown(children);
      return;
    }
    let start = 0;
    const timer = window.setTimeout(() => {
      const tick = (now: number) => {
        if (!start) start = now;
        const progress = Math.min(1, (now - start) / duration);
        const resolved = Math.floor(progress * children.length);
        let out = children.slice(0, resolved);
        for (let i = resolved; i < children.length; i++) {
          out += children[i] === " " || children[i] === "." ? children[i] : GLYPHS[Math.floor(Math.random() * GLYPHS.length)];
        }
        setShown(out);
        if (progress < 1) raf.current = requestAnimationFrame(tick);
        else setShown(children);
      };
      raf.current = requestAnimationFrame(tick);
    }, delay);
    return () => {
      window.clearTimeout(timer);
      cancelAnimationFrame(raf.current);
    };
  }, [children, delay, duration, reduce]);

  // O texto final fica invisível por baixo só para reservar a largura e a altura certas.
  return (
    <span className={`relative inline-block ${className ?? ""}`}>
      <span className="invisible">{children}</span>
      <span className="absolute inset-0 whitespace-nowrap text-left" aria-hidden="true">
        {shown}
      </span>
    </span>
  );
}
