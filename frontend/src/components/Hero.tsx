import { useEffect, useState, type CSSProperties } from "react";
import { CenterGhost } from "./CenterGhost";
import { HeroCta } from "./HeroCta";
import { HeroNote } from "./HeroNote";
import { useGhostTravel } from "./ScrollGhost";
import { useLanguage } from "../i18n/LanguageContext";

function useMedia(query: string) {
  const [yes, setYes] = useState(() => typeof window !== "undefined" && window.matchMedia(query).matches);
  useEffect(() => {
    const mq = window.matchMedia(query);
    const on = () => setYes(mq.matches);
    on();
    mq.addEventListener("change", on);
    return () => mq.removeEventListener("change", on);
  }, [query]);
  return yes;
}

const WORD =
  "pointer-events-none select-none whitespace-nowrap bg-gradient-to-b from-[color-mix(in_srgb,var(--accent)_30%,#000)] to-[color-mix(in_srgb,var(--accent)_5%,#000)] bg-clip-text font-sans font-extrabold leading-none tracking-[-0.05em] text-transparent";

export function Hero() {
  const { lang, t } = useLanguage();
  const desktop = useMedia("(min-width: 1024px)");
  const travel = useGhostTravel(); // o personagem viaja com a rolagem (ver ScrollGhost); senão fica aqui

  return (
    <section
      className="relative overflow-hidden lg:h-[var(--hh)]"
      // A altura acompanha a janela, mas não cresce além da largura (telas altas e estreitas) nem some em janelas muito baixas.
      style={{ "--hh": "clamp(480px, 100svh - 81px, 56vw + 100px)" } as CSSProperties}
    >
      <h1 className="sr-only" key={`${lang}-h1`}>
        {t("Seu agente escreveu o código. O Sentry testa e padroniza.", "Your agent wrote the code. Sentry tests and standardizes.")}
      </h1>

      {desktop ? (
        <div aria-hidden="true" className="absolute inset-0 select-none">
          {/* A palavra gigante ao fundo */}
          <span className={`${WORD} absolute left-1/2 top-[9%] -translate-x-1/2 text-[clamp(190px,26vw,640px)]`}>SENTRY</span>
          {travel ? (
            // Só o lugar do personagem: quem o desenha é o ScrollGhost, que o leva até o "Como funciona" ao rolar.
            <div data-ghost-slot className="absolute bottom-[8%] left-1/2 z-20 aspect-[900/1020] h-[60%] -translate-x-1/2" />
          ) : (
            <CenterGhost className="absolute bottom-[8%] left-1/2 z-20 h-[60%] -translate-x-1/2" />
          )}
          {/* O convite, à direita do personagem: a seta sai do lado dele e aponta para o comando de instalação */}
          <HeroCta
            className="pointer-events-auto absolute z-30"
            style={{ left: "calc(50% + var(--hh) * 0.2206 + 14px)", bottom: "calc(var(--hh) * 0.404 - 14px)" }}
          />

          {/* O que ele faz, à esquerda do personagem, com outra seta apontando para ele */}
          <HeroNote
            side="left"
            className="absolute z-30"
            style={{ right: "calc(50% + var(--hh) * 0.2206 + clamp(24px, 3vw, 48px))", bottom: "calc(var(--hh) * 0.404 + 30px - clamp(44px, 5vw, 78px) * 0.8 - 8px)" }}
          />
        </div>
      ) : (
        /* Celular e tablet: o personagem no centro, sobre a palavra gigante. */
        <div className="relative px-4 pb-12 pt-10">
          <span aria-hidden="true" className={`${WORD} absolute left-1/2 top-[36%] -translate-x-1/2 -translate-y-1/2 text-[26vw]`}>SENTRY</span>
          <div aria-hidden="true">
            <CenterGhost className="relative z-10 mx-auto w-[clamp(170px,min(54vw,50svh),300px)]" />
          </div>
          <HeroNote flip className="relative z-10 mx-auto mt-5 w-fit max-w-full" />
          <HeroCta className="relative z-10 mx-auto mt-6 w-fit max-w-full" />
        </div>
      )}
    </section>
  );
}
