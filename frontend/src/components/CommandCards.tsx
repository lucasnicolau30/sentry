import type { ReactNode } from "react";

/**
 * Os nove cards do "Como funciona": os oito comandos e o veredito, cada um com uma demonstração em laço. As linhas
 * de saída são as do Sentry rodando num projeto de exemplo (`cadastro-de-cliente`); nenhum número é inventado.
 */
export type CommandCard = {
  command: string;
  title: { pt: string; en: string };
  description: { pt: string; en: string };
  Demo: (props: { tick: number }) => ReactNode;
};

const verde = "text-[var(--accent)]";
const apagado = "text-white/35";

/** Linha que entra quando o passo da demonstração chega nela. */
function Linha({ on, children }: { on: boolean; children: ReactNode }) {
  return (
    <p className={`truncate transition-all duration-300 ${on ? "translate-y-0 opacity-100" : "translate-y-1 opacity-0"}`}>{children}</p>
  );
}

function Barra({ valor }: { valor: number }) {
  return (
    <div className="h-1 w-full overflow-hidden rounded-full bg-white/10">
      <div className="h-full rounded-full bg-[var(--accent)] transition-[width] duration-500 ease-linear" style={{ width: `${valor * 100}%` }} />
    </div>
  );
}

function Arquivos({ tick }: { tick: number }) {
  const n = tick % 5;
  return (
    <div className="space-y-1">
      <Linha on={n >= 1}><span className={verde}>✓</span> PROMPT.md</Linha>
      <Linha on={n >= 2}><span className={verde}>✓</span> CASES.md</Linha>
    </div>
  );
}

function Casos({ tick }: { tick: number }) {
  const n = tick % 5;
  return (
    <div className="space-y-1">
      {["e-mail inválido", "nome com acento", "cadastro duplicado"].map((caso, i) => (
        <p key={caso} className={`truncate transition-colors duration-300 ${n > i ? "text-white" : apagado}`}>
          <span className={n > i ? verde : "text-[#ff5f56]"}>{n > i ? "✓" : "✗"}</span> {caso}
        </p>
      ))}
    </div>
  );
}

function Testes({ tick }: { tick: number }) {
  const n = tick % 6;
  return (
    <div className="space-y-2">
      <Barra valor={Math.min(1, n / 4)} />
      <p className={n >= 4 ? verde : apagado}>{n >= 4 ? "✓ Aprovado" : "Analisando…"}</p>
    </div>
  );
}

function Rodadas({ tick }: { tick: number }) {
  const depois = tick % 4 >= 2;
  return (
    <div className="space-y-1">
      <p className={apagado}>Achados novos: nenhum</p>
      <p>
        Variação da cobertura global: <span className={`inline-block transition-transform duration-300 ${depois ? `${verde} scale-110` : "text-white"}`}>+0.22</span>
      </p>
    </div>
  );
}

function Manual({ tick }: { tick: number }) {
  const n = tick % 6;
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-14 w-11 shrink-0 flex-col gap-1 rounded border border-white/20 bg-white/5 p-1.5">
        {[100, 80, 90, 60].map((largura, i) => (
          <span key={i} className="h-1 rounded-full bg-white/50 transition-[width] duration-300" style={{ width: n > i ? `${largura}%` : "0%" }} />
        ))}
      </div>
      <p className={`truncate ${n >= 4 ? verde : apagado}`}>manual-pt.pdf</p>
    </div>
  );
}

function Treino({ tick }: { tick: number }) {
  const n = tick % 8;
  return (
    <div className="space-y-2">
      <div className="relative flex h-11 items-end justify-center overflow-hidden rounded border border-white/15 bg-white/5 pb-1">
        <span key={Math.floor(n / 3)} className="animate-[fadeInUp_0.3s_ease-out] rounded bg-black/80 px-2 text-[10px] text-white">
          Passo {Math.min(3, Math.floor(n / 3) + 1)} de 3
        </span>
      </div>
      <Barra valor={(n + 1) / 8} />
    </div>
  );
}

function Slides({ tick }: { tick: number }) {
  const atual = Math.floor(tick / 2) % 3;
  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative h-11 w-24">
        {[0, 1, 2].map((i) => {
          const fundo = (i - atual + 3) % 3;
          return (
            <span
              key={i}
              className="absolute inset-0 rounded border border-white/25 bg-[#1f1f21] p-1.5 transition-all duration-500"
              style={{ transform: `translate(${fundo * 8}px, ${fundo * -3}px) scale(${1 - fundo * 0.08})`, zIndex: 3 - fundo, opacity: 1 - fundo * 0.3 }}
            >
              <span className="block h-1 w-2/3 rounded-full bg-[var(--accent)]" />
              <span className="mt-1.5 block h-1 w-full rounded-full bg-white/30" />
            </span>
          );
        })}
      </div>
      <p className={apagado}>cadastro.md</p>
    </div>
  );
}

function Promo({ tick }: { tick: number }) {
  const n = tick % 8;
  return (
    <div className="space-y-2">
      <div className="flex h-11 items-center justify-center rounded border border-white/15 bg-white/5">
        <span className={`flex h-6 w-6 items-center justify-center rounded-full bg-[var(--accent)] pl-0.5 text-[9px] text-black transition-transform duration-500 ${n % 2 ? "scale-110" : "scale-100"}`}>
          ▶
        </span>
      </div>
      <Barra valor={(n + 1) / 8} />
    </div>
  );
}

function Veredito({ tick }: { tick: number }) {
  const n = tick % 6;
  return (
    <div className="flex items-center gap-3">
      <span className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-full border-2 text-lg transition-all duration-500 ${n >= 2 ? "scale-100 border-[var(--accent)] text-[var(--accent)]" : "scale-90 border-white/20 text-transparent"}`}>
        ✓
      </span>
      <p className={n >= 2 ? "text-white" : apagado}>{n >= 2 ? "Aprovado" : "Relatório…"}</p>
    </div>
  );
}

export const CARDS: CommandCard[] = [
  {
    command: "sentry new",
    title: { pt: "Registra o pedido", en: "Records the request" },
    description: { pt: "Guarda o seu pedido e cria a lista de casos para o agente preencher.", en: "Keeps your request and creates the list of cases for the agent to fill in." },
    Demo: Arquivos,
  },
  {
    command: "sentry check",
    title: { pt: "Confere os casos", en: "Checks the cases" },
    description: { pt: "Valida a lista e se faltou alguma situação que o catálogo cobra.", en: "Validates the list and whether a situation the catalog requires is missing." },
    Demo: Casos,
  },
  {
    command: "sentry run",
    title: { pt: "Roda os testes", en: "Runs the tests" },
    description: { pt: "Executa a suíte, mede só o que você mudou e dá o veredito.", en: "Runs the suite, measures only what you changed and gives the verdict." },
    Demo: Testes,
  },
  {
    command: "sentry history",
    title: { pt: "Compara rodadas", en: "Compares runs" },
    description: { pt: "Mostra o que melhorou ou piorou desde a rodada anterior.", en: "Shows what got better or worse since the previous run." },
    Demo: Rodadas,
  },
  {
    command: "sentry manual",
    title: { pt: "Monta o manual", en: "Builds the manual" },
    description: { pt: "Gera o manual em PDF a partir do roteiro, sem agente e sem gastar token.", en: "Builds the PDF manual from the script, with no agent and no tokens." },
    Demo: Manual,
  },
  {
    command: "sentry training",
    title: { pt: "Grava o treino", en: "Records the training" },
    description: { pt: "Grava o roteiro no navegador e legenda cada passo, sem agente.", en: "Records the script in the browser and captions every step, with no agent." },
    Demo: Treino,
  },
  {
    command: "sentry slides",
    title: { pt: "Monta os slides", en: "Builds the slides" },
    description: { pt: "Cria os slides do mesmo roteiro. Com --render, o agente monta o visual.", en: "Creates the slides from the same script. With --render, the agent builds the look." },
    Demo: Slides,
  },
  {
    command: "sentry promo",
    title: { pt: "Gera o promo", en: "Makes the promo" },
    description: { pt: "Cria o vídeo promocional com o agente, só quando você pede.", en: "Creates the promo video with the agent, only when you ask." },
    Demo: Promo,
  },
  {
    command: "sentry report",
    title: { pt: "Mostra o veredito", en: "Shows the verdict" },
    description: { pt: "O relatório da última análise, com o veredito e os achados.", en: "The report of the latest analysis, with the verdict and findings." },
    Demo: Veredito,
  },
];
