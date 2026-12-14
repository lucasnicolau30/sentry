import type { ReactNode } from "react";
import { Reveal } from "./Reveal";
import { useLanguage } from "../i18n/LanguageContext";
import { GlowChartUpIcon, GlowLinkIcon, GlowListIcon, GlowShieldIcon, GlowSlashIcon, GlowVideoIcon } from "./ui/glow-icons";

const icon = (Icon: (props: { className?: string }) => ReactNode) => <Icon className="h-[22px] w-[22px]" />;
const cmd = (name: string) => <span className="text-[var(--text-h)]">{name}</span>;

/**
 * A história em seis passos, em linguagem simples: o pedido vira casos, cada caso ganha um teste de verdade, a
 * porcentagem sobe com isso, e o veredito sai pronto. Há testes que fixam o título "Zero chamada de IA no veredito",
 * a frase "usam o agente" e a frase do `sentry manual`: mexa nelas junto com `tests/test_docs_*.py`.
 */
const featuresByLang = {
  pt: [
    {
      icon: icon(GlowListIcon),
      title: "Do seu pedido aos casos",
      description: (
        <>
          Você escreve o que precisa em texto livre: o prompt. O seu agente de IA o transforma numa lista de casos, em
          português simples, como “aceita nome com acento” e “recusa e-mail inválido”. O {cmd("Sentry")} guarda o
          pedido e confere se a lista está completa.
        </>
      ),
    },
    {
      icon: icon(GlowLinkIcon),
      title: "Cada caso precisa de um teste de verdade",
      description: (
        <>
          Um comentário no teste liga ele ao caso. Sem esse vínculo, o caso aparece como “não coberto”: o{" "}
          {cmd("Sentry")} não aceita um “confia em mim”. Teste vazio não conta como prova.
        </>
      ),
    },
    {
      icon: icon(GlowChartUpIcon),
      title: "A porcentagem sobe quando os casos viram testes",
      description: (
        <>
          Cada caso ligado a um teste que roda faz a cobertura subir. E ela mede só o código que você acabou de mudar,
          não a média do projeto inteiro, que esconde a linha nova sem nenhum teste.
        </>
      ),
    },
    {
      icon: icon(GlowShieldIcon),
      title: "Veredito que trava o merge",
      description: (
        <>
          O resultado sai pronto: aprovado, reprovado ou inconclusivo, como código de saída. Se algo falhar, o merge
          trava, desde que o check do Sentry seja obrigatório no serviço. Cada rodada fica salva, então uma queda de cobertura aparece no dia em que aconteceu, não
          três sprints depois.
        </>
      ),
    },
    {
      icon: icon(GlowSlashIcon),
      title: "Zero chamada de IA no veredito",
      description: (
        <>
          O {cmd("Sentry")} não usa IA para julgar: o mesmo commit sempre dá o mesmo resultado, de graça, sem gastar
          token. Só o vídeo promocional, o treino com --agent e a renderização dos slides usam o agente, e só quando você pede; o veredito,
          nunca.
        </>
      ),
    },
    {
      icon: icon(GlowVideoIcon),
      title: "Manual, vídeo e slides saem do repositório",
      description: (
        <>
          Documentar costuma ficar para depois. O <span className="text-[var(--text-h)]">sentry manual</span> monta o
          manual do usuário em PDF a partir do mesmo roteiro, sem agente e sem gastar token. O{" "}
          <span className="text-[var(--text-h)]">sentry training</span> grava a tela e legenda cada passo, também sem
          agente. O <span className="text-[var(--text-h)]">sentry slides</span> monta a apresentação e o{" "}
          <span className="text-[var(--text-h)]">sentry promo</span> gera o vídeo do projeto. O vídeo mostra, só o
          veredito certifica.
        </>
      ),
    },
  ],
  en: [
    {
      icon: icon(GlowListIcon),
      title: "From your request to cases",
      description: (
        <>
          You write what you need in plain text: the prompt. Your AI agent turns it into a list of cases, in simple
          language, like “accepts a name with accents” and “rejects an invalid e-mail”. {cmd("Sentry")} keeps the
          request and checks the list is complete.
        </>
      ),
    },
    {
      icon: icon(GlowLinkIcon),
      title: "Every case needs a real test",
      description: (
        <>
          A comment on the test links it to the case. Without that link, the case shows as “not covered”:{" "}
          {cmd("Sentry")} doesn't accept a “trust me”. An empty test doesn't count as proof.
        </>
      ),
    },
    {
      icon: icon(GlowChartUpIcon),
      title: "The percentage rises as cases become tests",
      description: (
        <>
          Every case linked to a test that runs raises coverage. And it measures only the code you just changed, not
          the average of the whole project, which hides the new line with no test at all.
        </>
      ),
    },
    {
      icon: icon(GlowShieldIcon),
      title: "A verdict that blocks the merge",
      description: (
        <>
          The result comes out ready: passed, failed or inconclusive, as an exit code. If something fails, the merge
          blocks, as long as the Sentry check is required on the service. Every run is saved, so a coverage drop shows up the day it happened, not three sprints
          later.
        </>
      ),
    },
    {
      icon: icon(GlowSlashIcon),
      title: "Zero AI calls in the verdict",
      description: (
        <>
          {cmd("Sentry")} doesn't use AI to judge: the same commit always gives the same result, for free, with no
          tokens spent. Only the promo video, the training with --agent and the rendered slides use the agent, and only when you ask; the verdict
          never does.
        </>
      ),
    },
    {
      icon: icon(GlowVideoIcon),
      title: "Manual, video and slides come from the repository",
      description: (
        <>
          Documenting usually gets pushed to later. <span className="text-[var(--text-h)]">sentry manual</span> builds
          the user manual as a PDF from the same script, with no agent and no tokens spent.{" "}
          <span className="text-[var(--text-h)]">sentry training</span> records the screen and captions every step,
          also with no agent. <span className="text-[var(--text-h)]">sentry slides</span> builds the presentation and{" "}
          <span className="text-[var(--text-h)]">sentry promo</span> makes the project video. The video shows, only the
          verdict certifies.
        </>
      ),
    },
  ],
};

/** Quantas das 6 colunas cada cartão ocupa no desktop: 3 + 2 + 1 linhas, com o último de largura inteira. */
const spans = ["md:col-span-2", "md:col-span-2", "md:col-span-2", "md:col-span-3", "md:col-span-3", "md:col-span-6"];

export function FeatureGrid() {
  const { lang, t } = useLanguage();
  const features = featuresByLang[lang];

  return (
    <section className="relative mx-auto max-w-6xl px-6 py-14 sm:py-20">
      <Reveal>
        <h2 className="text-center text-3xl font-semibold uppercase tracking-normal sm:text-4xl">
          {t("Por que o Sentry", "Why Sentry")}
        </h2>
        <p className="mx-auto mt-2 max-w-xl text-center text-base text-[var(--text)]/60 sm:text-lg">
          {t(
            "Você descreve o que quer, e o Sentry prova que foi feito.",
            "You describe what you want, and Sentry proves it was done.",
          )}
        </p>
      </Reveal>

      <div role="list" className="relative mt-10 grid grid-cols-1 gap-4 md:grid-cols-6">
        {/* O personagem para aqui, em pé na borda de cima dos cartões; sai com a rolagem e volta pela direita nos terminais. */}
        <div data-ghost-stop data-ghost-hold aria-hidden="true" className="pointer-events-none absolute hidden w-[clamp(84px,8vw,118px)] lg:block left-8 top-0 -translate-y-full" style={{ aspectRatio: "900 / 1020" }} />
        {features.map((feature, index) => {
          const wide = index === features.length - 1;
          return (
            <Reveal key={index} delay={index * 0.06} className={`h-full ${spans[index]}`}>
              <div
                role="listitem"
                className={`glow-card flex h-full flex-col rounded-xl border border-[var(--border)] bg-[var(--bg-alt)] px-7 py-6 transition-colors duration-200 hover:border-[var(--accent)]/40 ${
                  wide ? "md:grid md:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] md:gap-x-10 md:p-8" : ""
                }`}
              >
                <div>
                  <div className="mb-3 text-[var(--accent)]">{feature.icon}</div>
                  <h3 className="mb-3 text-lg font-semibold">{feature.title}</h3>
                  <div className="mb-4 h-px w-6 bg-[var(--border)]" />
                </div>
                <p className={`text-left sm:text-justify text-base leading-relaxed text-[var(--text)]/70 ${wide ? "md:mt-0" : ""}`}>
                  {feature.description}
                </p>
              </div>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
}
