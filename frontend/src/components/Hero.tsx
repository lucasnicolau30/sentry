import { useEffect, useState, type CSSProperties } from "react";
import { CenterGhost } from "./CenterGhost";
import { SpeechBubble } from "./SpeechBubble";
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
  const [talk, setTalk] = useState(0); // clicar no personagem reinicia a conversa

  return (
    <section
      className="relative overflow-hidden lg:h-[var(--hh)]"
      // A altura acompanha a janela, mas não cresce além da largura (telas altas e estreitas) nem some em janelas muito baixas.
      style={
        {
          "--hh": "clamp(480px, 100svh - 81px, 56vw + 100px)",
          "--bw": "min(clamp(330px, var(--hh) * 0.53, 580px), calc((50vw - var(--hh) * 0.2206 - 28px) / 1.05))",
        } as CSSProperties
      }
    >
      <h1 className="sr-only" key={`${lang}-h1`}>
        {t("Seu agente escreveu o código. O Sentry testa e padroniza.", "Your agent wrote the code. Sentry tests and standardizes.")}
      </h1>

      {desktop ? (
        <div aria-hidden="true" className="absolute inset-0 select-none">
          {/* A palavra gigante ao fundo */}
          <span className={`${WORD} absolute left-1/2 top-[9%] -translate-x-1/2 text-[clamp(190px,26vw,640px)]`}>SENTRY</span>

          <CenterGhost className="absolute bottom-[8%] left-1/2 z-20 h-[60%] -translate-x-1/2" onActivate={() => setTalk((n) => n + 1)} />

          {/* O balão de fala, colado nele à direita: a ponta aponta para onde seria a boca */}
          <SpeechBubble
            key={`${lang}-${talk}`}
            className="absolute z-30"
            style={{
              // A ponta (5% para fora do balão) fica a 12 px do corpo, na altura da boca; o resto do balão fica bem mais longe.
              left: "calc(50% + var(--hh) * 0.2206 + 12px + 0.05 * var(--bw))",
              bottom: "calc(var(--hh) * 0.404 - 4px)",
              width: "var(--bw)",
            }}
          />
        </div>
      ) : (
        /* Celular e tablet: a mesma ideia do desktop. O balão fica à direita do personagem, na altura da boca, com a ponta apontando para ela.
           Tudo nasce de duas medidas: --g (largura do personagem) e --bw (largura do balão, o que sobra ao lado dele). */
        <div
          className="relative px-[var(--pad)] pb-12"
          style={
            {
              "--pad": "clamp(16px, 4vw, 32px)",
              "--g": "clamp(112px, min(35vw, 60svh), 300px)",
              "--bw": "min(470px, calc((100vw - 2 * var(--pad) - 12px - 0.914 * var(--g)) / 1.05))",
            } as CSSProperties
          }
        >
          <div className="relative" style={{ paddingTop: "max(16px, calc(var(--bw) * 0.44 + 50px - var(--g) * 0.5213))" }}>
            <span aria-hidden="true" className={`${WORD} absolute left-1/2 top-[55%] -translate-x-1/2 -translate-y-1/2 text-[26vw]`}>
              SENTRY
            </span>
            <CenterGhost className="relative z-0 w-[var(--g)]" onActivate={() => setTalk((n) => n + 1)} />
            <SpeechBubble
              key={`${lang}-${talk}`}
              className="absolute z-10"
              style={{
                width: "var(--bw)",
                left: "calc(0.914 * var(--g) + 12px + 0.05 * var(--bw))",
                bottom: "calc(var(--g) * 0.612 - 3px)",
              }}
            />
          </div>
        </div>
      )}
    </section>
  );
}
