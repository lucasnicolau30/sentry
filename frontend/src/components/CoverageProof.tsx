import { TerminalFrame } from "./TerminalFrame";
import { useEffect, useRef, useState } from "react";
import { useMotionValueEvent, useReducedMotion, useScroll } from "motion/react";
import { animate, svg, type JSAnimation } from "animejs";
import { useLanguage } from "../i18n/LanguageContext";

const CASES = {
  pt: ["rejeita e-mail em formato inválido", "aceita nome com acento", "bloqueia cadastro duplicado", "exige campo obrigatório vazio", "limita o nome a 80 caracteres"],
  en: ["rejects badly formatted e-mail", "accepts names with accents", "blocks duplicate sign-ups", "requires the empty mandatory field", "limits the name to 80 characters"],
};

// O X e o ✓ do Glow Icons (Outline): um caminho preenchido cada, para o morph.
const X_PATH = "M4.70711 3.29289C4.31658 2.90237 3.68342 2.90237 3.29289 3.29289C2.90237 3.68342 2.90237 4.31658 3.29289 4.70711L10.5858 12L3.29289 19.2929C2.90237 19.6834 2.90237 20.3166 3.29289 20.7071C3.68342 21.0976 4.31658 21.0976 4.70711 20.7071L12 13.4142L19.2929 20.7071C19.6834 21.0976 20.3166 21.0976 20.7071 20.7071C21.0976 20.3166 21.0976 19.6834 20.7071 19.2929L13.4142 12L20.7071 4.70711C21.0976 4.31658 21.0976 3.68342 20.7071 3.29289C20.3166 2.90237 19.6834 2.90237 19.2929 3.29289L12 10.5858L4.70711 3.29289Z";
const CHECK_PATH = "M21.5821 5.54289C21.9726 5.93342 21.9726 6.56658 21.5821 6.95711L10.2526 18.2867C9.86452 18.6747 9.23627 18.6775 8.84475 18.293L2.29929 11.8644C1.90527 11.4774 1.89956 10.8443 2.28655 10.4503C2.67354 10.0562 3.30668 10.0505 3.70071 10.4375L9.53911 16.1717L20.1679 5.54289C20.5584 5.15237 21.1916 5.15237 21.5821 5.54289Z";
const FAIL = "#ff5f56";
const OK = "#39ff14";
const SPAN = 1000;
const HOLD_IN = 0.1; // fração da rolagem fixa em que nada acontece ainda
const HOLD_OUT = 0.22; // e a em que o veredito já está dado e o personagem comemora

/** Prova de cobertura, num terminal: ao rolar, cada caso da saída do `sentry check` troca ✗ por ✓ (morph de SVG) e a cobertura sobe a 100%. */
export function CoverageProof() {
  const { lang, t } = useLanguage();
  const reduce = useReducedMotion();
  const cases = CASES[lang];
  const rows = useRef<(HTMLLIElement | null)[]>([]);
  const section = useRef<HTMLElement>(null);
  const icons = useRef<(SVGPathElement | null)[]>([]);
  const target = useRef<SVGPathElement>(null);
  const anims = useRef<JSAnimation[]>([]);
  const [p, setP] = useState(reduce ? 1 : 0);
  const [onScreen, setOnScreen] = useState(false); // a seção está na janela? (o humor do personagem só vale enquanto ela está)

  const { scrollY } = useScroll();
  // Telas grandes: a seção fica fixa na janela (como o "Como funciona") e a rolagem só avança a prova, com uma pausa antes e outra depois.
  // Telas pequenas: sem fixar; a prova corre enquanto a seção cruza a janela.
  useMotionValueEvent(scrollY, "change", () => {
    const el = section.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const vh = window.innerHeight;
    setOnScreen(r.bottom > 0 && r.top < vh);
    let v: number;
    if (window.matchMedia("(min-width: 1024px)").matches) {
      const q = -r.top / Math.max(1, r.height - vh);
      v = (q - HOLD_IN) / (1 - HOLD_IN - HOLD_OUT);
    } else {
      v = (0.82 * vh - r.top) / (0.4 * vh + r.height / 2);
    }
    setP(Math.min(1, Math.max(0, v)));
  });

  // Monta uma animação pausada por ícone e uma para o fio; a rolagem só move o cursor delas.
  useEffect(() => {
    const check = target.current;
    if (!check) return;
    anims.current = icons.current.map((el) =>
      el
        ? animate(el, { d: svg.morphTo(check), fill: [FAIL, OK], duration: SPAN, ease: "inOutQuad", autoplay: false })
        : (null as unknown as JSAnimation),
    );
    return () => {
      anims.current.forEach((a) => a?.revert());
    };
  }, [cases.length]);

  useEffect(() => {
    const n = cases.length;
    anims.current.forEach((a, i) => {
      if (!a) return;
      const local = Math.min(1, Math.max(0, p * n - i * 0.85));
      a.seek(local * SPAN);
    });
  }, [p, cases.length]);

  const done = Math.round(p * 100);
  const doneCases = Math.min(cases.length, Math.floor(p * cases.length + 0.001));
  const approved = done >= 100;

  // Com o veredito aprovado, o personagem fica feliz; se a rolagem volta, ele volta ao normal. Ao sair da seção (para baixo
  // ou para cima), também: o rostinho feliz não acompanha o resto da página.
  const happy = approved && onScreen;
  useEffect(() => {
    window.dispatchEvent(new CustomEvent("sentry:mood", { detail: happy ? "happy" : null }));
    return () => {
      window.dispatchEvent(new CustomEvent("sentry:mood", { detail: null }));
    };
  }, [happy]);

  // O personagem olha para o caso que acabou de ficar ✓ e depois volta a seguir o mouse.
  useEffect(() => {
    if (doneCases === 0) return;
    const box = rows.current[doneCases - 1]?.getBoundingClientRect();
    if (!box) return;
    window.dispatchEvent(new CustomEvent("sentry:gaze", { detail: { x: box.left + box.width / 2, y: box.top + box.height / 2 } }));
    const back = window.setTimeout(() => window.dispatchEvent(new CustomEvent("sentry:gaze", { detail: null })), 1400);
    return () => window.clearTimeout(back);
  }, [doneCases]);

  // Em tela grande o painel fica centrado na janela, e a sobra embaixo dele somava ao espaço padrão entre seções: puxa a
  // seção seguinte para cima até o vão ficar igual ao das outras (62px de sobra + o respiro do título seguinte).
  const stick = useRef<HTMLDivElement>(null);
  const panel = useRef<HTMLDivElement>(null);
  const [pull, setPull] = useState(0);
  const [pullTop, setPullTop] = useState(0); // o mesmo vão, entre o trilho do "Como funciona" e o título daqui
  useEffect(() => {
    const fit = () => {
      const s = stick.current;
      const c = panel.current;
      if (!s || !c) return;
      const grande = window.innerWidth >= 1024;
      const slack = s.getBoundingClientRect().bottom - c.getBoundingClientRect().bottom;
      setPull(grande ? Math.max(0, Math.round(slack - 62)) : 0);
      setPullTop(0); // sem a órbita (celular), não há vão a compensar
      const howStick = document.querySelector<HTMLElement>("[data-how-track] .sticky");
      const rail = document.querySelector<HTMLElement>("[data-how-rail]");
      const h2 = s.querySelector("h2");
      if (howStick && rail && h2) {
        const below = howStick.getBoundingClientRect().bottom - rail.getBoundingClientRect().bottom;
        // em tela grande o título se mede dentro da área fixa; no tablet, que não a fixa, a partir do alto da seção
      const above = h2.getBoundingClientRect().top - (grande ? s : section.current!).getBoundingClientRect().top;
        setPullTop(Math.max(0, Math.round(below + above - (grande ? 160 : 120))));
      }
    };
    fit();
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, []);

  return (
    <section ref={section} data-cover-track className="relative px-6 py-14 sm:pb-20 sm:pt-[6.125rem] lg:h-[320vh] lg:py-0" style={pull || pullTop ? { marginBottom: -pull, marginTop: -pullTop } : undefined}>
      <div ref={stick} data-cover-stick className="relative mx-auto max-w-6xl lg:sticky lg:top-0 lg:flex lg:h-screen lg:flex-col lg:justify-center">
        <h2 className="text-center text-3xl font-semibold uppercase tracking-normal sm:text-4xl">{t("O que o Sentry confere", "What Sentry checks")}</h2>
        <p className="mx-auto mt-2 max-w-xl text-center text-base text-[var(--text-muted)] sm:text-lg">
          {t("Cada caso só vira ", "A case only turns ")}
          <span className="font-semibold text-[var(--accent)]">✓</span>
          {t(" quando existe um teste que o prova.", " when a test proves it.")}
        </p>

        <div ref={panel} className="relative mt-12">
          {/* O terminal: a mesma janela do "Como funciona", agora com a saída do `sentry check`. */}
          <TerminalFrame data-home-terminal className="mx-auto max-w-2xl">
            <div className="space-y-2 p-5 font-mono text-sm leading-relaxed">
              <p className="break-all text-[var(--text-h)]">
                <span className="text-[var(--accent)]">$ </span>sentry check cadastro-de-cliente
              </p>
              <p className="text-[var(--text)]/75">
                {cases.length} {t("caso(s), 1 campo(s)", "case(s), 1 field(s)")}
              </p>
              <ul className="space-y-2 py-1">
                {cases.map((name, i) => (
                  <li
                    key={name}
                    ref={(el) => {
                      rows.current[i] = el;
                    }}
                    className={`flex items-center gap-3 transition-colors duration-500 ${i < doneCases ? "text-[var(--text-h)]" : "text-[var(--text)]/55"}`}
                  >
                    <svg viewBox="0 0 24 24" className="h-5 w-5 shrink-0" aria-hidden="true">
                      <path ref={(el) => { icons.current[i] = el; }} d={reduce ? CHECK_PATH : X_PATH} fill={reduce ? OK : FAIL} />
                    </svg>
                    {name}
                  </li>
                ))}
              </ul>
              <div className="pt-2">
                <p className="text-[var(--text)]/75">
                  {t("Cobertura do código alterado", "Changed-code coverage")}: <span className={approved ? "text-[var(--accent)]" : "text-[var(--text-h)]"}>{done}%</span>
                  <span className="text-[var(--text)]/50"> ({doneCases}/{cases.length} {t("casos cobertos", "cases covered")})</span>
                </p>
                <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/10">
                  <div className="h-full rounded-full bg-[var(--accent)]" style={{ width: `${done}%` }} />
                </div>
              </div>
              <p className={`text-[var(--accent)] transition-opacity duration-500 ${approved ? "opacity-100" : "opacity-0"}`} aria-hidden={!approved}>
                ✓ {t("Veredito: aprovado.", "Verdict: approved.")}
              </p>
            </div>
          </TerminalFrame>

          {/* Onde o personagem pousa (telas grandes): ao lado do terminal, de olho na lista. */}
          <div
            data-ghost-slot-2
            aria-hidden="true"
            className="pointer-events-none absolute bottom-0 right-0 hidden w-[clamp(110px,12vw,176px)] lg:block"
            style={{ aspectRatio: "900 / 1020" }}
          />
        </div>
      </div>

      {/* Destino do morph: o caminho do ✓ nunca aparece, só serve de molde. */}
      <svg width="0" height="0" aria-hidden="true" className="absolute">
        <path ref={target} d={CHECK_PATH} />
      </svg>
    </section>
  );
}
