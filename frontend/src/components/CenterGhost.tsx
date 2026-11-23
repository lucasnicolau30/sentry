import { useEffect, useRef, useState } from "react";
import { animate, motion, useMotionValue, useReducedMotion, useSpring } from "motion/react";
import body from "../assets/sentry-hero-ghost-body.png";

/* O fantasma montado em camadas, no espaço da imagem do corpo (900 x 1020). */
const BODY_W = 900;
const BODY_H = 1020;
const EYES = [
  { x: 337, y: 363 },
  { x: 569, y: 363 },
];
const EYE_RX = 42;
const LOOK_X = 40; // o quanto cada olho pode andar (no espaço do desenho), sem tocar as bochechas
const LOOK_Y = 30;
const EYE_RY = 62;
const LEFT_HAND = { x: 194, y: 713 };
const RIGHT_HAND = { x: 713, y: 713 };
const HAND_RX = 62;
const HAND_RY = 95;
const SHOULDER = { x: 800, y: 690 };
const HAND_UP = { x: 965, y: 470 };
const WAVE_MS = 2600;
const INK = "#0a2118";
const SKIN = "#f5f3ee";

const easeOut = (x: number) => 1 - Math.pow(1 - x, 3);
const easeIn = (x: number) => x * x * x;

/** Mão direita em cada instante t (0..1): sobe, acena quatro vezes e volta a segurar o notebook. */
function pose(t: number) {
  let f = 1;
  if (t < 0.18) f = easeOut(t / 0.18);
  else if (t > 0.82) f = 1 - easeIn((t - 0.82) / 0.18);
  const s = Math.min(1, Math.max(0, (t - 0.18) / 0.64));
  const envelope = Math.min(1, s * 5, (1 - s) * 5);
  const swing = 17 * Math.sin(2 * Math.PI * 4 * s) * (t > 0.18 && t < 0.82 ? envelope : 0);
  const px = RIGHT_HAND.x + (HAND_UP.x - RIGHT_HAND.x) * f;
  const py = RIGHT_HAND.y + (HAND_UP.y - RIGHT_HAND.y) * f;
  const rad = (swing * Math.PI) / 180;
  const dx = px - SHOULDER.x;
  const dy = py - SHOULDER.y;
  return {
    x: SHOULDER.x + dx * Math.cos(rad) - dy * Math.sin(rad),
    y: SHOULDER.y + dx * Math.sin(rad) + dy * Math.cos(rad),
    tilt: 35 + swing * 1.2 - f * 25,
  };
}

/**
 * O personagem no centro da hero. Ao entrar, ele levanta a mão e dá um oi; depois os olhos passam a seguir o mouse
 * (e piscam de vez em quando). Clicar nele faz acenar de novo.
 */
export function CenterGhost({ className = "", onActivate }: { className?: string; onActivate?: () => void }) {
  const reduce = useReducedMotion();
  const root = useRef<HTMLDivElement>(null);
  const arm = useRef<SVGLineElement>(null);
  const hand = useRef<SVGGElement>(null);
  const [following, setFollowing] = useState(!!reduce);
  const [happy, setHappy] = useState(false); // o rostinho do "aprovado": olhos sorrindo e ✓ no notebook (evento "sentry:mood")
  const [worried, setWorried] = useState(false); // o do "reprovado": ✗ no notebook (evento "sentry:mood" com "worried")
  const busy = useRef(false);
  const raf = useRef(0);

  // Cada olho calcula a própria direção até o mouse (assim os dois "convergem" para ele), com a própria mola.
  const look = [
    { x: useMotionValue(0), y: useMotionValue(0) },
    { x: useMotionValue(0), y: useMotionValue(0) },
  ];
  const eye = look.map((l) => ({ x: useSpring(l.x, { stiffness: 260, damping: 22 }), y: useSpring(l.y, { stiffness: 260, damping: 22 }) }));
  const pointer = useRef<{ x: number; y: number } | null>(null);
  const gaze = useRef<{ x: number; y: number } | null>(null);
  const blink = useMotionValue(1);

  function wave() {
    if (busy.current || reduce) return;
    busy.current = true;
    setFollowing(false);
    look.forEach((l) => {
      l.x.set(0);
      l.y.set(0);
    });
    const start = performance.now();
    const step = (now: number) => {
      const k = Math.min(1, (now - start) / WAVE_MS);
      const p = pose(k);
      arm.current?.setAttribute("x2", String(p.x));
      arm.current?.setAttribute("y2", String(p.y));
      hand.current?.setAttribute("transform", `translate(${p.x} ${p.y}) rotate(${p.tilt})`);
      if (k < 1) raf.current = requestAnimationFrame(step);
      else {
        window.setTimeout(() => {
          busy.current = false;
          setFollowing(true);
        }, 450);
      }
    };
    step(start);
  }

  // O primeiro oi, logo depois de o personagem entrar.
  useEffect(() => {
    if (reduce) return;
    const id = window.setTimeout(wave, 1300);
    return () => {
      window.clearTimeout(id);
      cancelAnimationFrame(raf.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [reduce]);

  // Os olhos seguem o mouse (só depois do oi). Também se ajustam quando o personagem se mexe com a rolagem.
  useEffect(() => {
    if (!following || reduce) return;
    const aim = () => {
      const el = root.current;
      const m = gaze.current ?? pointer.current; // um olhar dirigido (evento "sentry:gaze") vence o mouse enquanto durar
      if (!el) return;
      const r = el.getBoundingClientRect();
      EYES.forEach((e, i) => {
        if (!m) {
          look[i].x.set(0);
          look[i].y.set(0);
          return;
        }
        const cx = r.left + (e.x / BODY_W) * r.width;
        const cy = r.top + (e.y / BODY_H) * r.height;
        const dx = m.x - cx;
        const dy = m.y - cy;
        const dist = Math.hypot(dx, dy) || 1;
        // a deflexão chega ao máximo quando o mouse está a menos de meio personagem de distância: acompanha de perto, em qualquer tamanho
        const mag = Math.min(1, dist / (r.width * 0.45));
        look[i].x.set((dx / dist) * mag * LOOK_X);
        look[i].y.set((dy / dist) * mag * LOOK_Y);
      });
    };
    const onMove = (e: PointerEvent) => {
      pointer.current = { x: e.clientX, y: e.clientY };
      aim();
    };
    const onLeave = () => {
      pointer.current = null;
      aim();
    };
    const onGaze = (e: Event) => {
      gaze.current = (e as CustomEvent<{ x: number; y: number } | null>).detail;
      aim();
    };
    window.addEventListener("sentry:gaze", onGaze);
    window.addEventListener("pointermove", onMove);
    window.addEventListener("scroll", aim, { passive: true });
    window.addEventListener("resize", aim);
    document.documentElement.addEventListener("pointerleave", onLeave);
    aim();
    return () => {
      window.removeEventListener("sentry:gaze", onGaze);
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("scroll", aim);
      window.removeEventListener("resize", aim);
      document.documentElement.removeEventListener("pointerleave", onLeave);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [following, reduce]);

  // O humor vem de fora: quem mostra um veredito avisa com `sentry:mood` ("happy", "worried" ou nada).
  useEffect(() => {
    const onMood = (e: Event) => {
      const mood = (e as CustomEvent<string | null>).detail;
      setHappy(mood === "happy");
      setWorried(mood === "worried");
    };
    window.addEventListener("sentry:mood", onMood);
    return () => window.removeEventListener("sentry:mood", onMood);
  }, []);

  // Piscar.
  useEffect(() => {
    if (reduce) return;
    let id: number;
    const loop = () => {
      id = window.setTimeout(async () => {
        await animate(blink, 0.1, { duration: 0.08 });
        await animate(blink, 1, { duration: 0.12 });
        loop();
      }, 2600 + Math.random() * 3200);
    };
    loop();
    return () => window.clearTimeout(id);
  }, [reduce, blink]);

  return (
    <motion.div
      ref={root}
      initial={reduce ? false : { y: "40%", opacity: 0, scale: 0.9 }}
      animate={{ y: 0, opacity: 1, scale: 1 }}
      transition={{ type: "spring", stiffness: 110, damping: 16, delay: 0.25 }}
      onClick={() => {
        wave();
        onActivate?.();
      }}
      className={`cursor-pointer select-none ${className}`}
      style={{ aspectRatio: `${BODY_W} / ${BODY_H}` }}
    >
      <svg viewBox={`0 0 ${BODY_W} ${BODY_H}`} className="absolute inset-0 h-full w-full overflow-visible" aria-hidden="true">
        {/* Braço: fica atrás do corpo, então nasce escondido por ele. */}
        <line ref={arm} x1={SHOULDER.x} y1={SHOULDER.y} x2={RIGHT_HAND.x} y2={RIGHT_HAND.y} stroke={SKIN} strokeWidth="96" strokeLinecap="round" />
        <image href={body} width={BODY_W} height={BODY_H} />
        {/* Prompt do notebook */}
        <motion.polyline points="415,612 495,667 415,722" fill="none" stroke={SKIN} strokeWidth="32" strokeLinecap="round" strokeLinejoin="round" animate={{ opacity: happy || worried ? 0 : 1 }} transition={{ duration: 0.2 }} />
        {/* Reprovado: um X no lugar do prompt */}
        <motion.path d="M385 600 L555 722" fill="none" stroke={SKIN} strokeWidth="48" strokeLinecap="round" initial={false} animate={{ pathLength: worried ? 1 : 0, opacity: worried ? 1 : 0 }} transition={{ duration: 0.3, delay: worried ? 0.1 : 0 }} />
        <motion.path d="M555 600 L385 722" fill="none" stroke={SKIN} strokeWidth="48" strokeLinecap="round" initial={false} animate={{ pathLength: worried ? 1 : 0, opacity: worried ? 1 : 0 }} transition={{ duration: 0.3, delay: worried ? 0.3 : 0 }} />
        <motion.path d="M372 647 L437 727 L563 578" fill="none" stroke={SKIN} strokeWidth="48" strokeLinecap="round" strokeLinejoin="round" initial={false} animate={{ pathLength: happy ? 1 : 0, opacity: happy ? 1 : 0 }} transition={{ duration: 0.45, delay: happy ? 0.15 : 0 }} />
        {/* Mão esquerda, sempre no notebook */}
        <ellipse cx={LEFT_HAND.x} cy={LEFT_HAND.y} rx={HAND_RX} ry={HAND_RY} fill={SKIN} transform={`rotate(-35 ${LEFT_HAND.x} ${LEFT_HAND.y})`} style={{ filter: "drop-shadow(0 4px 5px rgba(0,0,0,0.22))" }} />
        {/* Mão direita: segura o notebook e, no oi, sobe e acena */}
        <g ref={hand} transform={`translate(${RIGHT_HAND.x} ${RIGHT_HAND.y}) rotate(35)`} style={{ filter: "drop-shadow(0 4px 5px rgba(0,0,0,0.22))" }}>
          <ellipse cx="0" cy="0" rx={HAND_RX} ry={HAND_RY} fill={SKIN} />
        </g>
        {/* Olhos: seguem o mouse e piscam */}
        {EYES.map((e, i) => (
          <motion.g key={e.x} style={{ x: eye[i].x, y: eye[i].y }}>
            <motion.ellipse cx={e.x} cy={e.y} rx={EYE_RX} ry={EYE_RY} fill={INK} style={{ scaleY: blink, transformBox: "fill-box", transformOrigin: "center" }} animate={{ opacity: happy ? 0 : 1 }} transition={{ duration: 0.15 }} />
            {/* Feliz: o olho vira um arco, "sorrindo" */}
            <motion.path d={`M${e.x - 50} ${e.y + 26} A50 50 0 0 1 ${e.x + 50} ${e.y + 26}`} fill="none" stroke={INK} strokeWidth="36" strokeLinecap="round" initial={false} animate={{ opacity: happy ? 1 : 0 }} transition={{ duration: 0.2 }} />
          </motion.g>
        ))}
      </svg>
    </motion.div>
  );
}
