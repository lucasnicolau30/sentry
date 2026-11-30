import { useEffect, useRef, useState } from "react";
import { motion, useMotionValue, useMotionValueEvent, useReducedMotion, useScroll } from "motion/react";
import { CenterGhost } from "./CenterGhost";

/** Computador e tablet em pé. No celular (estreito) ou deitado (baixo) os cards da órbita ficariam pequenos demais. */
const COM_ORBITA = "(min-width: 1024px), (min-width: 640px) and (min-height: 700px)";

/** Nessas telas, e sem "reduzir movimento", o personagem viaja com a rolagem; no resto, fica parado na hero. */
export function useGhostTravel() {
  const reduce = useReducedMotion();
  const [cabe, setCabe] = useState(() => typeof window !== "undefined" && window.matchMedia(COM_ORBITA).matches);
  useEffect(() => {
    const mq = window.matchMedia(COM_ORBITA);
    const on = () => setCabe(mq.matches);
    on();
    mq.addEventListener("change", on);
    return () => mq.removeEventListener("change", on);
  }, []);
  return cabe && !reduce;
}

type Geo = {
  x0: number; // onde o personagem está na hero (posição na página)
  y0: number;
  w0: number;
  x1: number; // onde ele pousa no "Como funciona" (posição na janela)
  y1: number;
  w1: number;
  land: number; // rolagem em que o "Como funciona" fixa na janela
  release: number; // rolagem em que o "Como funciona" se solta e sobe
  stops: { x: number; y: number; w: number; s: number; fixed?: boolean }[]; // depois do "fixa": paradas na página (x, topo, largura) e a rolagem em que chega a cada uma; a primeira é a saída da seção fixa
  s2?: { x: number; w: number; off: number; land: number; rel: number }; // seção seguinte, que fica fixa: x e largura do lugar, altura dele dentro da área fixa, e as rolagens em que fixa e solta
};

const smooth = (t: number) => t * t * (3 - 2 * t);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

type Stop = Geo["stops"][number];

/**
 * Uma parada pode ficar dentro de uma seção que fixa na janela (`data-sticky-track` e `data-sticky-stick`, como a
 * prova de cobertura): nesse caso ela vira quatro pontos, que levam o personagem da página para a janela (enquanto a
 * seção fixa), o mantêm ali até ela soltar e o devolvem à página.
 */
function buildStops(first: Stop, els: HTMLElement[], rects: DOMRect[], sy: number, vh: number): Stop[][] {
  const groups: Stop[][] = [[first]];
  els.forEach((el, i) => {
    const r = rects[i];
    const prev = groups[groups.length - 1];
    const last = prev[prev.length - 1];
    const track = el.closest<HTMLElement>("[data-sticky-track]");
    const stick = el.closest<HTMLElement>("[data-sticky-stick]");
    if (!track || !stick) {
      const top = r.top + sy;
      // chega quando a parada está um pouco abaixo do topo da janela (ou, com `data-ghost-center`, quando o meio dela está
      // na parte de baixo da janela: assim o personagem já está no lugar quando a pessoa para de rolar, em vez de
      // chegar só depois de a parada passar pelo centro), e sempre depois da anterior
      const arrive = el.hasAttribute("data-ghost-center") ? top + r.height / 2 - vh * 0.72 : top - vh * 0.3;
      groups.push([{ x: r.left, y: top, w: r.width, s: Math.max(last.s + 200, arrive) }]);
      return;
    }
    const tr = track.getBoundingClientRect();
    const top = tr.top + sy; // onde a seção fixa (rolagem em que o topo dela encosta na janela)
    const off = r.top - stick.getBoundingClientRect().top; // altura da parada dentro da área fixa
    const rel = top + tr.height - vh; // rolagem em que a seção solta
    const base = { x: r.left, w: r.width };
    const arrive = Math.max(last.s + 200, top + off - vh * 0.3);
    const land = Math.max(arrive + 1, top);
    const leave = Math.max(land + 1, rel);
    groups.push([
      { ...base, y: top + off, s: arrive },
      { ...base, y: off, s: land, fixed: true },
      { ...base, y: off, s: leave, fixed: true },
      { ...base, y: leave + off, s: leave + 1 },
    ]);
  });
  return groups;
}

/**
 * Uma parada marcada com `data-ghost-hold` prende o personagem naquele ponto da página: ele não acompanha a janela e sai
 * de cena com a rolagem. Perto da próxima parada ele volta, em linha reta e na altura em que ela estará, entrando pela
 * lateral direita (ou pela esquerda, se a parada tem `data-ghost-from-left`).
 * `holds[i]` diz se a parada `i` do DOM (o grupo `i + 1`, já que o primeiro é a saída da seção fixa) tem a marca.
 */
function withHolds(groups: Stop[][], holds: boolean[], fromLeft: boolean[], vw: number): Stop[] {
  const out: Stop[] = [];
  groups.forEach((group, i) => {
    out.push(...group);
    const next = groups[i + 1]?.[0];
    const last = group[group.length - 1];
    if (!holds[i - 1] || !next) return;
    const holdEnd = next.s - Math.min(240, (next.s - last.s) / 2); // a entrada dura 240 px de rolagem
    // preso até aqui (a mesma posição da página) e, no instante seguinte, já fora da janela, do lado de onde ele vai entrar
    const x = fromLeft[i] ? -next.w - 40 : vw + 40;
    // entra na altura em que a parada estará quando ele chegar, então o caminho é horizontal (e não sobe de baixo)
    const y = next.y - next.s;
    out.push(
      { ...last, s: holdEnd },
      { x, y, w: next.w, s: holdEnd + 1, fixed: true },
      { x: next.x, y, w: next.w, s: next.s, fixed: true },
    );
  });
  return out;
}

/**
 * O personagem da home, num plano fixo: começa no centro da hero (no lugar marcado por `[data-ghost-slot]`),
 * desce e encolhe enquanto a página rola e pousa no meio da órbita do "Como funciona" (`[data-how-track]`).
 * Quando essa seção se solta, ele sobe junto com ela.
 */
export function ScrollGhost() {
  const { scrollY } = useScroll();
  const geo = useRef<Geo | null>(null);
  const [ready, setReady] = useState(false);
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const w = useMotionValue(0);
  const opacity = useMotionValue(1);

  const update = () => {
    const g = geo.current;
    if (!g) return;
    const sy = window.scrollY;
    const t = smooth(Math.min(1, Math.max(0, sy / Math.max(1, g.land))));
    // dentro da seção fixa, ele dá lugar à grade de cards; depois que ela solta, reaparece a caminho da próxima
    const naSecao = (sy - g.land) / Math.max(1, g.release - g.land);
    const some = Math.min(1, Math.max(0, (naSecao - 0.55) / 0.1));
    const volta = Math.min(1, Math.max(0, (sy - g.release) / 240));
    // sem lugar para pousar depois (telas menores), ele não volta: subiria por cima da grade
    opacity.set(sy <= g.release ? 1 - some : g.s2 ? volta : 0);
    w.set(lerp(g.w0, g.w1, t));
    x.set(lerp(g.x0, g.x1, t));
    if (!g.s2 || sy <= g.release) {
      // a posição vertical parte da página (y0 - rolagem inicial 0) e chega na janela (y1); sem destino seguinte, sobe com a seção
      y.set(lerp(g.y0, g.y1, t) - (g.s2 ? 0 : Math.max(0, sy - g.release)));
      return;
    }
    if (sy > g.s2.rel && g.stops.length) {
      // depois da seção fixa, ele segue pela página de parada em parada: ao rolar, desliza de uma até a próxima e rola junto com a página
      const pts = g.stops;
      let i = 1;
      while (i < pts.length - 1 && sy > pts[i].s) i++;
      const a = pts[Math.max(0, i - 1)];
      const b = pts[Math.min(i, pts.length - 1)];
      const u = a === b ? 1 : smooth(Math.min(1, Math.max(0, (sy - a.s) / Math.max(1, b.s - a.s))));
      w.set(lerp(a.w, b.w, u));
      x.set(lerp(a.x, b.x, u));
      // `fixed`: y é da janela (ele anda na margem sem rolar com a página); senão, y é da página
      y.set(lerp(a.fixed ? a.y : a.y - sy, b.fixed ? b.y : b.y - sy, u));
      return;
    }
    // depois que o "Como funciona" se solta, ele atravessa até o lugar marcado na seção seguinte (que fica fixa na janela):
    // chega quando ela fixa, fica parado enquanto ela está fixa e sobe junto quando ela se solta
    const sticky = sy < g.s2.land ? g.s2.land - sy : sy > g.s2.rel ? g.s2.rel - sy : 0;
    const u = smooth(Math.min(1, (sy - g.release) / Math.max(1, g.s2.land - g.release)));
    w.set(lerp(g.w1, g.s2.w, u));
    x.set(lerp(g.x1, g.s2.x, u));
    y.set(lerp(g.y1, g.s2.off + sticky, u));
  };

  useEffect(() => {
    const measure = () => {
      const slot = document.querySelector<HTMLElement>("[data-ghost-slot]");
      const track = document.querySelector<HTMLElement>("[data-how-track]");
      if (!slot || !track) return;
      const sy = window.scrollY;
      const s = slot.getBoundingClientRect();
      const tr = track.getBoundingClientRect();
      const vw = window.innerWidth;
      const vh = window.innerHeight;
      const trackTop = tr.top + sy;
      const slot2 = document.querySelector<HTMLElement>("[data-ghost-slot-2]");
      const track2 = document.querySelector<HTMLElement>("[data-cover-track]");
      const stick2 = document.querySelector<HTMLElement>("[data-cover-stick]");
      const r2 = slot2?.getBoundingClientRect();
      const t2 = track2?.getBoundingClientRect();
      const k2 = stick2?.getBoundingClientRect();
      const stopEls = [...document.querySelectorAll<HTMLElement>("[data-ghost-stop]")].filter((el) => el.getBoundingClientRect().width > 0);
      const stopRects = stopEls.map((el) => el.getBoundingClientRect());
      const holds = stopEls.map((el) => el.hasAttribute("data-ghost-hold"));
      const fromLeft = stopEls.map((el) => el.hasAttribute("data-ghost-from-left"));
      const release = trackTop + tr.height - vh;
      // Pousa no meio da órbita dos cards; a posição vertical é medida dentro da área fixa.
      const centro = track.querySelector<HTMLElement>("[data-ghost-orbit]");
      const pane = track.firstElementChild as HTMLElement | null;
      if (!centro || !pane) return;
      const c = centro.getBoundingClientRect();
      const w1 = c.width;
      const x1 = c.left;
      const y1 = c.top - pane.getBoundingClientRect().top;
      geo.current = {
        x0: s.left,
        y0: s.top + sy,
        w0: s.width,
        x1,
        y1,
        w1,
        land: trackTop,
        release,
        stops:
          r2 && t2 && k2 && r2.width > 0
            ? withHolds(
                buildStops(
                  { x: r2.left, y: r2.top - k2.top + t2.top + sy + t2.height - vh, w: r2.width, s: t2.top + sy + t2.height - vh },
                  stopEls,
                  stopRects,
                  sy,
                  vh,
                ),
                holds,
                fromLeft,
                vw,
              )
            : [],
        s2:
          r2 && t2 && k2 && r2.width > 0
            ? { x: r2.left, w: r2.width, off: r2.top - k2.top, land: Math.max(release + 120, t2.top + sy), rel: t2.top + sy + t2.height - vh }
            : undefined,
      };
      update();
      setReady(true);
    };
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(document.documentElement);
    window.addEventListener("resize", measure);
    // as fontes e as imagens mudam a altura da página depois do primeiro desenho
    const late = window.setTimeout(measure, 800);
    return () => {
      ro.disconnect();
      window.removeEventListener("resize", measure);
      window.clearTimeout(late);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useMotionValueEvent(scrollY, "change", update);

  return (
    <motion.div
      aria-hidden="true"
      className="pointer-events-none fixed left-0 top-0 z-30 will-change-transform"
      style={{ x, y, width: w, opacity, visibility: ready ? "visible" : "hidden" }}
    >
      <CenterGhost className="w-full" />
    </motion.div>
  );
}
