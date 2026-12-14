import type { ReactNode } from "react";
import { Fragment, useEffect, useMemo, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { AnimatePresence, motion } from "motion/react";
import { DocsTabs, docsTabIcons } from "./DocsTabs";
import {
  GlowAlertIcon,
  GlowArchiveIcon,
  GlowArrowLeftIcon,
  GlowArrowRightIcon,
  GlowBoxIcon,
  GlowCheckIcon,
  GlowChevronDownIcon,
  GlowClockIcon,
  GlowCodeIcon,
  GlowCopyIcon,
  GlowDocIcon,
  GlowDownloadIcon,
  GlowEditIcon,
  GlowExternalLinkIcon,
  GlowFilmIcon,
  GlowFlowIcon,
  GlowLayersIcon,
  GlowPlayIcon,
  GlowQuoteIcon,
  GlowRepeatIcon,
  GlowSearchIcon,
  GlowShareIcon,
  GlowSlidersIcon,
  GlowTrashIcon,
} from "./ui/glow-icons";
import { menuItem, menuPanel } from "../lib/menuMotion";
import { TerminalWindow } from "./TerminalWindow";
import { TerminalFrame } from "./TerminalFrame";
import { Reveal } from "./Reveal";
import { BlurReveal } from "./blur-reveal";
import { TextMarquee } from "./TextMarquee";
import { useLanguage } from "../i18n/LanguageContext";

const SCROLL_SPY_OFFSET = 120;

function useScrollSpy(ids: string[]) {
  const [activeId, setActiveId] = useState(ids[0]);

  useEffect(() => {
    setActiveId(ids[0]);

    function update() {
      const atBottom =
        window.innerHeight + window.scrollY >=
        document.documentElement.scrollHeight - 2;
      if (atBottom) {
        setActiveId(ids[ids.length - 1]);
        return;
      }

      let current = ids[0];
      for (const id of ids) {
        const el = document.getElementById(id);
        if (el && el.getBoundingClientRect().top <= SCROLL_SPY_OFFSET) {
          current = id;
        }
      }
      setActiveId(current);
    }

    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    return () => {
      window.removeEventListener("scroll", update);
      window.removeEventListener("resize", update);
    };
  }, [ids]);

  return activeId;
}

function DocsSidebar({
  sections,
  label,
}: {
  sections: { id: string; label: string }[];
  label: string;
}) {
  const ids = useMemo(() => sections.map((s) => s.id), [sections]);
  const activeId = useScrollSpy(ids);
  const [hoverId, setHoverId] = useState<string | null>(null);
  const [indicator, setIndicator] = useState({ top: 0, height: 0 });
  const itemRefs = useRef<Record<string, HTMLAnchorElement | null>>({});
  const targetId = hoverId ?? activeId;
  const recolhivel = useRef<HTMLDetailsElement>(null);

  useEffect(() => {
    const el = itemRefs.current[targetId];
    if (el) {
      setIndicator({ top: el.offsetTop, height: el.offsetHeight });
    }
  }, [targetId, sections]);

  return (
    <>
    {/* Celular e tablet: o mesmo índice, recolhido, no topo da aba. */}
    <nav data-docs-indice aria-label={label} className="order-first lg:hidden">
      <details ref={recolhivel} className="group rounded-xl border border-[var(--border)] bg-[var(--bg-alt)] text-sm">
        <summary className="flex min-h-11 cursor-pointer list-none items-center gap-2 px-4 text-[var(--text-h)] [&::-webkit-details-marker]:hidden">
          <span className="text-[var(--accent)]">
            <TerminalIcon />
          </span>
          {label}
          <GlowChevronDownIcon width={16} height={16} className="ml-auto shrink-0 text-[var(--accent)] transition-transform duration-200 group-open:rotate-180" />
        </summary>
        <ul className="border-t border-[var(--border)] px-4 py-1">
          {sections.map((section) => (
            <li key={section.id}>
              <a
                href={`#${section.id}`}
                onClick={() => recolhivel.current?.removeAttribute("open")}
                className="flex min-h-11 cursor-pointer items-center text-[var(--text)]/70 transition-colors hover:text-[var(--accent)]"
              >
                {section.label}
              </a>
            </li>
          ))}
        </ul>
      </details>
    </nav>
    <aside data-docs-lateral className="hidden w-48 shrink-0 lg:block">
      <div className="sticky top-6">
        <p className="mb-3 flex items-center gap-1.5 text-xs text-[var(--text)]/50">
          <span className="text-[var(--accent)]">
            <TerminalIcon />
          </span>{" "}
          {label}
        </p>
        <ul
          className="relative space-y-2.5 border-l border-[var(--border)] pl-4 text-sm"
          onMouseLeave={() => setHoverId(null)}
        >
          <span
            aria-hidden="true"
            className="pointer-events-none absolute -left-px w-[1.5px] rounded-full bg-[var(--accent)] transition-all duration-200 ease-out"
            style={{ top: indicator.top, height: indicator.height }}
          />
          {sections.map((section) => (
            <li key={section.id}>
              <a
                href={`#${section.id}`}
                ref={(el) => {
                  itemRefs.current[section.id] = el;
                }}
                onMouseEnter={() => setHoverId(section.id)}
                className={`inline-block cursor-pointer transition-all duration-150 active:scale-95 ${
                  activeId === section.id
                    ? "font-medium text-[var(--accent)]"
                    : "text-[var(--text)]/60 hover:text-[var(--accent)]"
                }`}
              >
                {section.label}
              </a>
            </li>
          ))}
        </ul>
      </div>
    </aside>
    </>
  );
}

const wordmarkLines = [
  "███████╗███████╗███╗   ██╗████████╗██████╗ ██╗   ██╗",
  "██╔════╝██╔════╝████╗  ██║╚══██╔══╝██╔══██╗╚██╗ ██╔╝",
  "███████╗█████╗  ██╔██╗ ██║   ██║   ██████╔╝ ╚████╔╝ ",
  "╚════██║██╔══╝  ██║╚██╗██║   ██║   ██╔══██╗  ╚██╔╝  ",
  "███████║███████╗██║ ╚████║   ██║   ██║  ██║   ██║   ",
  "╚══════╝╚══════╝╚═╝  ╚═══╝   ╚═╝   ╚═╝  ╚═╝   ╚═╝",
];

// Degradê do branco ao verde do site, um tom por linha, como na CLI
// (`_WORDMARK_GRADIENT` em src/sentrytest/adapters/terminal.py).
const wordmarkTones = [
  "banner-1",
  "banner-2",
  "banner-3",
  "banner-4",
  "banner-5",
  "banner-bright",
] as const;

// As cinco primeiras linhas saem diretas; a sexta vem com a versão no mesmo
// parágrafo, porque a CLI também cola a versão na mesma linha do rodapé.
const wordmarkLine = (index: number) => ({
  text: wordmarkLines[index],
  tone: wordmarkTones[index],
});

const wordmarkFooter = {
  tone: "banner-bright" as const,
  segments: [
    { text: wordmarkLines[5], tone: "banner-bright" as const },
    { text: "  v2.4.0", tone: "banner-bright" as const },
  ],
};

const heroLines = {
  pt: [
    { text: "sentry init", tone: "command" as const },
    { text: "", tone: "muted" as const },
    ...[0, 1, 2, 3, 4].map(wordmarkLine),
    wordmarkFooter,
    {
      text: "[INFO] Criando .sentry/, sentry.toml e as skills...",
      tone: "info" as const,
    },
    {
      text: "[SUCCESS] Repositório pronto para declarar intenção.",
      tone: "success" as const,
    },
  ],
  en: [
    { text: "sentry init", tone: "command" as const },
    { text: "", tone: "muted" as const },
    ...[0, 1, 2, 3, 4].map(wordmarkLine),
    wordmarkFooter,
    {
      text: "[INFO] Creating .sentry/, sentry.toml and the skills...",
      tone: "info" as const,
    },
    {
      text: "[SUCCESS] Repository ready to declare intent.",
      tone: "success" as const,
    },
  ],
};

const ExternalIcon = () => (
  <GlowExternalLinkIcon
    width={14}
    height={14}
    className="transition-transform duration-200 ease-out group-hover:-translate-y-0.5 group-hover:translate-x-0.5 motion-reduce:transition-none motion-reduce:group-hover:transform-none"
  />
);

const DownloadIcon = () => <GlowDownloadIcon width={18} height={18} />;

const SlidersIcon = () => <GlowSlidersIcon width={18} height={18} />;

const FilmIcon = () => <GlowFilmIcon width={18} height={18} />;

const PlayIcon = () => <GlowPlayIcon width={18} height={18} />;

const DocIcon = () => <GlowDocIcon width={18} height={18} />;

const LayersIcon = () => <GlowLayersIcon width={18} height={18} />;

const ClearIcon = () => <GlowTrashIcon width={18} height={18} />;

const FlowIcon = () => <GlowFlowIcon width={18} height={18} />;

const TerminalIcon = () => <GlowCodeIcon width={18} height={18} />;

const PenIcon = () => <GlowEditIcon width={18} height={18} />;

const ScanIcon = () => <GlowSearchIcon width={18} height={18} />;

const RunIcon = () => <GlowPlayIcon width={18} height={18} />;

const ReportIcon = () => <GlowDocIcon width={18} height={18} />;

const HistoryIcon = () => <GlowClockIcon width={18} height={18} />;

const BranchIcon = () => <GlowShareIcon width={18} height={18} />;

const PackageIcon = () => <GlowBoxIcon width={18} height={18} />;

const IssueIcon = () => <GlowAlertIcon width={18} height={18} />;

const ArchiveIcon = () => <GlowArchiveIcon width={18} height={18} />;

const CopyIcon = () => <GlowCopyIcon width={14} height={14} />;

const CheckIcon = () => <GlowCheckIcon width={14} height={14} />;

function CodeBlock({ lines }: { lines: string[] }) {
  const { t } = useLanguage();
  const [copied, setCopied] = useState(false);

  async function handleCopy() {
    await navigator.clipboard.writeText(lines[0]);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  return (
    <TerminalFrame
      action={
        <button
          type="button"
          onClick={handleCopy}
          aria-label={t("Copiar comando", "Copy command")}
          // a área de toque tem 44 px; as margens negativas mantêm a barra do terminal na mesma altura
          className="-my-4 -mr-3 flex h-11 w-11 shrink-0 cursor-pointer items-center justify-center text-[var(--accent)] transition-colors hover:text-[var(--text-h)]"
        >
          {copied ? <CheckIcon /> : <CopyIcon />}
        </button>
      }
    >
      <div className="space-y-0.5 px-4 py-3.5 font-mono text-base">
        {lines.map((line, index) => (
          <p
            key={index}
            className={`whitespace-pre-wrap break-words ${index === 0 ? "text-[var(--text-h)]" : "text-[var(--text)]/50"}`}
          >
            {index === 0 ? (
              <span className="text-[var(--accent)]">$ </span>
            ) : null}
            {index === 0 ? line : `# ${line}`}
          </p>
        ))}
      </div>
    </TerminalFrame>
  );
}

/** Os botões de seção (Anterior, Próxima e Voltar) seguem as abas: ícone + texto, verde no hover; só a seta se move. */
const pagerButton =
  "group mt-1 inline-flex min-h-11 cursor-pointer items-center gap-2 rounded-md text-sm font-medium sm:text-base text-[var(--text-h)] transition-colors duration-200 hover:text-[var(--accent)] active:scale-95 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]";

function PageFooter({
  prevLabel,
  onPrevClick,
  nextLabel,
  onNextClick,
  className = "mt-16",
}: {
  prevLabel?: string;
  onPrevClick?: () => void;
  nextLabel?: string;
  onNextClick?: () => void;
  className?: string;
}) {
  const { t } = useLanguage();
  return (
    <div
      data-docs-pager
      className={`${className} flex items-start justify-between gap-4 border-t border-[var(--border)] pt-6`}
    >
      {prevLabel && onPrevClick ? (
        <div className="min-w-0 flex-1 text-left">
          <p className="text-xs text-[var(--accent)]">
            {t("Anterior", "Previous")}
          </p>
          <button
            type="button"
            onClick={onPrevClick}
            className={pagerButton}
          >
            <GlowArrowLeftIcon className="h-[22px] w-[22px] shrink-0 transition-transform duration-300 ease-[cubic-bezier(0.34,1.56,0.64,1)] group-hover:-translate-x-1" />
            <span className="text-left">{prevLabel}</span>
          </button>
        </div>
      ) : (
        <span />
      )}

      {nextLabel && onNextClick ? (
        <div className="min-w-0 flex-1 text-right">
          <p className="text-xs text-[var(--accent)]">{t("Próxima", "Next")}</p>
          <button
            type="button"
            onClick={onNextClick}
            className={pagerButton}
          >
            <span className="text-right">{nextLabel}</span>
            <GlowArrowRightIcon className="h-[22px] w-[22px] shrink-0 transition-transform duration-300 ease-[cubic-bezier(0.34,1.56,0.64,1)] group-hover:translate-x-1" />
          </button>
        </div>
      ) : (
        <span />
      )}
    </div>
  );
}

type Card = {
  icon: ReactNode;
  title: ReactNode;
  description: ReactNode;
  external?: boolean;
  href?: string;
  className?: string;
};

function Cmd({ children }: { children: ReactNode }) {
  return (
    <span className="whitespace-nowrap">
      <span className="text-[var(--accent)]">$</span>&nbsp;
      <span className="text-[var(--text-h)]">{children}</span>
    </span>
  );
}

function DocCard({ icon, title, description, external, href, className = "" }: Card) {
  const content = (
    <>
      <div className="mb-3 flex items-center justify-between text-[var(--accent)]">
        {icon}
        {external && <ExternalIcon />}
      </div>
      <h3 className="mb-3 text-base font-semibold text-[var(--text-h)]">
        {title}
      </h3>
      <div className="mb-4 h-px w-6 bg-[var(--border)]" />
      <p className="text-left sm:text-justify text-base leading-relaxed text-[var(--text)]/70">
        {description}
      </p>
    </>
  );

  if (href) {
    return (
      <a
        href={href}
        target="_blank"
        rel="noreferrer"
        className={`glow-card group flex h-full flex-col rounded-xl border border-[var(--border)] bg-[var(--bg-alt)] px-6 py-5 transition-colors duration-200 hover:border-[var(--accent)]/40 ${className}`}
      >
        {content}
      </a>
    );
  }

  return (
    <div
      className={`glow-card flex h-full flex-col rounded-xl border border-[var(--border)] bg-[var(--bg-alt)] px-6 py-5 transition-colors duration-200 hover:border-[var(--accent)]/40 ${className}`}
    >
      {content}
    </div>
  );
}

const tabs = [
  { id: "start", pt: "Comece aqui", en: "Getting started" },
  { id: "setup", pt: "Setup e configuração", en: "Setup & configuration" },
  { id: "workflow", pt: "O fluxo de trabalho", en: "The workflow" },
  { id: "videos", pt: "Vídeos", en: "Videos" },
  { id: "commands", pt: "Comandos e Habilidades", en: "Commands & Skills" },
  { id: "papers", pt: "Papers", en: "Papers" },
];

const principlesByLang: Record<"pt" | "en", Card[]> = {
  pt: [
    {
      icon: <PenIcon />,
      title: "O markdown é a fonte da intenção",
      description: (
        <>
          <span className="text-[var(--text-h)]">CASES.md</span> e{" "}
          <span className="text-[var(--text-h)]">PROMPT.md</span> vivem em{" "}
          <span className="text-[var(--text-h)]">.sentry/specs/</span> como
          markdown puro. A CLI lê e valida esses arquivos; ela nunca os escreve.
        </>
      ),
    },
    {
      icon: <SlidersIcon />,
      title: "Determinístico e auditável",
      description: (
        <>
          Treze regras com severidade configurável. O{" "}
          <span className="text-[var(--text-h)]">Sentry</span> nunca chama um
          modelo para chegar ao veredito, então cada veredito é reproduzível. Os vídeos
          opcionais gastam tokens, só quando você pede, e ficam fora disso.
        </>
      ),
    },
  ],
  en: [
    {
      icon: <PenIcon />,
      title: "Markdown is the source of intent",
      description: (
        <>
          <span className="text-[var(--text-h)]">CASES.md</span> and{" "}
          <span className="text-[var(--text-h)]">PROMPT.md</span> live in{" "}
          <span className="text-[var(--text-h)]">.sentry/specs/</span> as plain
          markdown. The CLI reads and validates these files; it never writes
          them.
        </>
      ),
    },
    {
      icon: <SlidersIcon />,
      title: "Deterministic and auditable",
      description: (
        <>
          Thirteen rules with configurable severity.{" "}
          <span className="text-[var(--text-h)]">Sentry</span> never calls a
          model to reach a verdict, so every verdict is reproducible. The optional
          videos spend tokens, only when you ask, and sit outside that.
        </>
      ),
    },
  ],
};

const actionsByLang: Record<"pt" | "en", Card[]> = {
  pt: [
    {
      icon: <TerminalIcon />,
      title: "Inicialize o repositório",
      description: (
        <>
          <Cmd>sentry init</Cmd> cria{" "}
          <span className="text-[var(--text-h)]">.sentry/</span>,{" "}
          <span className="text-[var(--text-h)]">sentry.toml</span>, o guia de
          agente e as skills, sem sobrescrever o que já existe.
        </>
      ),
    },
    {
      icon: <ScanIcon />,
      title: "Declare a intenção",
      description: (
        <>
          <Cmd>sentry new "nome"</Cmd> cria a pasta da spec com{" "}
          <span className="text-[var(--text-h)]">PROMPT.md</span> preservado e{" "}
          <span className="text-[var(--text-h)]">CASES.md</span> em branco.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      title: "Valide a estrutura",
      description: (
        <>
          <Cmd>sentry check</Cmd> confere vocabulário, estrutura e cobrança das
          classes de equivalência antes de rodar.
        </>
      ),
    },
    {
      icon: <RunIcon />,
      title: "Feche o loop",
      description: (
        <>
          <Cmd>sentry watch</Cmd> reavalia a cada salvamento sem custo, e{" "}
          <Cmd>sentry review</Cmd> dá o veredito completo antes de commitar.
        </>
      ),
    },
    {
      icon: <ReportIcon />,
      title: "Leia o veredito",
      description: (
        <>
          <Cmd>sentry report</Cmd> exibe o último relatório com as cinco
          dimensões de cobertura e a evidência de cada achado.
        </>
      ),
    },
    {
      icon: <HistoryIcon />,
      title: "Compare o histórico",
      description: (
        <>
          <Cmd>sentry history</Cmd> lista execuções e compara as duas últimas:
          cobertura, testes e achados lado a lado.
        </>
      ),
    },
    {
      icon: <ArchiveIcon />,
      title: "Arquive a evidência",
      description: (
        <>
          <Cmd>sentry archive</Cmd> versiona print, vídeo e veredito por
          módulo, por specs certificadas ou por rota fotografada de verdade.
        </>
      ),
    },
    {
      icon: <IssueIcon />,
      title: "Enxergue a aplicação inteira",
      description: (
        <>
          <Cmd>sentry status</Cmd> mede tudo contra toda spec declarada, sempre
          pela suíte completa: a fotografia periódica, não o loop do dia a dia.
        </>
      ),
    },
    {
      icon: <PlayIcon />,
      title: "Gere o vídeo promocional",
      description: (
        <>
          <Cmd>sentry promo</Cmd> gera o vídeo promocional do projeto com a
          skill brag. Usa o agente e gasta tokens, só quando você pede; o
          veredito não muda. Detalhes na aba Vídeos.
        </>
      ),
    },
    {
      icon: <FilmIcon />,
      title: "Grave o treinamento",
      description: (
        <>
          <Cmd>sentry training</Cmd> grava o vídeo de treinamento de um módulo a
          partir do roteiro, sem agente e sem gastar token. Com{" "}
          <Cmd>--agent</Cmd>, o agente monta o vídeo e gasta tokens.
        </>
      ),
    },
    {
      icon: <DocIcon />,
      title: "Monte o manual do usuário",
      description: (
        <>
          <Cmd>sentry manual</Cmd> mantém o manual do usuário em PDF, com uma
          seção por módulo, a partir do mesmo roteiro. Sem agente e sem gastar
          token.
        </>
      ),
    },
    {
      icon: <LayersIcon />,
      title: "Monte os slides",
      description: (
        <>
          <Cmd>sentry slides</Cmd> monta os slides de um módulo a partir do
          mesmo roteiro. Sem <Cmd>--render</Cmd>, grava só o esqueleto, sem
          gastar token. Com ele, o agente monta o HTML e o <span className="text-[var(--text-h)]">Sentry</span> exporta o PDF.
        </>
      ),
    },
    {
      icon: <BranchIcon />,
      title: "Entregue as lacunas ao agente",
      description: (
        <>
          <Cmd>sentry context --json</Cmd> emite em JSON as lacunas da última
          análise, para o agente de IA corrigir: linhas descobertas, caminhos de
          erro sem teste e testes que falham.
        </>
      ),
    },
    {
      icon: <ClearIcon />,
      title: "Limpe o histórico",
      description: (
        <>
          <Cmd>sentry clear</Cmd> poda as execuções e os relatórios antigos. Sem{" "}
          <Cmd>--yes</Cmd>, só mostra o que sairia. Nunca apaga o relatório de
          uma task.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      title: "Edite os prompts",
      description: (
        <>
          <Cmd>sentry prompts eject TIPO</Cmd> copia o modelo de prompt do{" "}
          <Cmd>promo</Cmd>, do <Cmd>training</Cmd> ou dos <Cmd>slides</Cmd> para{" "}
          <span className="text-[var(--text-h)]">.sentry/prompts/</span>, onde
          você o edita.
        </>
      ),
    },
  ],
  en: [
    {
      icon: <TerminalIcon />,
      title: "Initialize the repository",
      description: (
        <>
          <Cmd>sentry init</Cmd> creates{" "}
          <span className="text-[var(--text-h)]">.sentry/</span>,{" "}
          <span className="text-[var(--text-h)]">sentry.toml</span>, the agent
          guide and the skills, without overwriting what's already there.
        </>
      ),
    },
    {
      icon: <ScanIcon />,
      title: "Declare intent",
      description: (
        <>
          <Cmd>sentry new "name"</Cmd> creates the spec folder with{" "}
          <span className="text-[var(--text-h)]">PROMPT.md</span> preserved and
          a blank <span className="text-[var(--text-h)]">CASES.md</span>.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      title: "Validate the structure",
      description: (
        <>
          <Cmd>sentry check</Cmd> checks vocabulary, structure and required
          equivalence classes before running anything.
        </>
      ),
    },
    {
      icon: <RunIcon />,
      title: "Close the loop",
      description: (
        <>
          <Cmd>sentry watch</Cmd> re-evaluates on every save at no cost, and{" "}
          <Cmd>sentry review</Cmd> gives the full verdict before you commit.
        </>
      ),
    },
    {
      icon: <ReportIcon />,
      title: "Read the verdict",
      description: (
        <>
          <Cmd>sentry report</Cmd> shows the latest report with the five
          coverage dimensions and evidence for each finding.
        </>
      ),
    },
    {
      icon: <HistoryIcon />,
      title: "Compare history",
      description: (
        <>
          <Cmd>sentry history</Cmd> lists runs and compares the last two:
          coverage, tests and findings side by side.
        </>
      ),
    },
    {
      icon: <ArchiveIcon />,
      title: "Archive the evidence",
      description: (
        <>
          <Cmd>sentry archive</Cmd> versions screenshot, video and verdict per
          module, either by certified specs or by a truly photographed route.
        </>
      ),
    },
    {
      icon: <IssueIcon />,
      title: "See the whole application",
      description: (
        <>
          <Cmd>sentry status</Cmd> measures everything against every declared
          spec, always via the full suite: the periodic snapshot, not the
          day-to-day loop.
        </>
      ),
    },
    {
      icon: <PlayIcon />,
      title: "Make the promo video",
      description: (
        <>
          <Cmd>sentry promo</Cmd> makes the project's promo video with the brag
          skill. It uses the agent and spends tokens, only when you ask; the
          verdict doesn't change. Details in the Videos tab.
        </>
      ),
    },
    {
      icon: <FilmIcon />,
      title: "Record the training",
      description: (
        <>
          <Cmd>sentry training</Cmd> records a module's training video from the
          script, with no agent and no tokens. With <Cmd>--agent</Cmd>, the
          agent builds the video and spends tokens.
        </>
      ),
    },
    {
      icon: <DocIcon />,
      title: "Build the user manual",
      description: (
        <>
          <Cmd>sentry manual</Cmd> keeps the user manual as a PDF, one section
          per module, from the same script. No agent and no tokens.
        </>
      ),
    },
    {
      icon: <LayersIcon />,
      title: "Build the slides",
      description: (
        <>
          <Cmd>sentry slides</Cmd> builds a module's slides from the same
          script. Without <Cmd>--render</Cmd>, it writes only the skeleton, with
          no tokens. With it, the agent builds the HTML and <span className="text-[var(--text-h)]">Sentry</span> exports the
          PDF.
        </>
      ),
    },
    {
      icon: <BranchIcon />,
      title: "Hand the gaps to the agent",
      description: (
        <>
          <Cmd>sentry context --json</Cmd> emits the last analysis' gaps as
          JSON, for the AI agent to fix: uncovered lines, error paths without a
          test and failing tests.
        </>
      ),
    },
    {
      icon: <ClearIcon />,
      title: "Clear the history",
      description: (
        <>
          <Cmd>sentry clear</Cmd> prunes old runs and reports. Without{" "}
          <Cmd>--yes</Cmd>, it only shows what would go. It never deletes a
          task's report.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      title: "Edit the prompts",
      description: (
        <>
          <Cmd>sentry prompts eject TYPE</Cmd> copies the prompt template of{" "}
          <Cmd>promo</Cmd>, <Cmd>training</Cmd> or <Cmd>slides</Cmd> to{" "}
          <span className="text-[var(--text-h)]">.sentry/prompts/</span>, where
          you edit it.
        </>
      ),
    },
  ],
};

const firstStepsByLang: Record<"pt" | "en", Card[]> = {
  pt: [
    {
      icon: <DownloadIcon />,
      title: "Instalação",
      description: (
        <>
          <Cmd>pip install sentry-test</Cmd>. Requer Python 3.11+; confirme com{" "}
          <Cmd>sentry --version</Cmd>.
        </>
      ),
    },
    {
      icon: <SlidersIcon />,
      title: "Setup",
      description: (
        <>
          <Cmd>sentry init [--install]</Cmd> prepara o repositório e escreve o
          fluxo para o seu agente de IA.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      title: "O fluxo de trabalho",
      description:
        "Os seis passos: declarar, preencher, validar, ligar ao teste, rodar e comparar histórico.",
    },
    {
      icon: <TerminalIcon />,
      title: "Comandos e Habilidades",
      description: (
        <>
          Referência completa de{" "}
          <span className="text-[var(--text-h)]">init</span>,{" "}
          <span className="text-[var(--text-h)]">new</span>,{" "}
          <span className="text-[var(--text-h)]">check</span>,{" "}
          <span className="text-[var(--text-h)]">run</span>,{" "}
          <span className="text-[var(--text-h)]">review</span>,{" "}
          <span className="text-[var(--text-h)]">watch</span>,{" "}
          <span className="text-[var(--text-h)]">status</span>,{" "}
          <span className="text-[var(--text-h)]">context</span>,{" "}
          <span className="text-[var(--text-h)]">report</span>,{" "}
          <span className="text-[var(--text-h)]">history</span>,{" "}
          <span className="text-[var(--text-h)]">archive</span>,{" "}
          <span className="text-[var(--text-h)]">promo</span>,{" "}
          <span className="text-[var(--text-h)]">training</span>,{" "}
          <span className="text-[var(--text-h)]">manual</span>,{" "}
          <span className="text-[var(--text-h)]">prompts</span>,{" "}
          <span className="text-[var(--text-h)]">slides</span>,{" "}
          <span className="text-[var(--text-h)]">hook</span> e{" "}
          <span className="text-[var(--text-h)]">clear</span>.
        </>
      ),
    },
  ],
  en: [
    {
      icon: <DownloadIcon />,
      title: "Installation",
      description: (
        <>
          <Cmd>pip install sentry-test</Cmd>. Requires Python 3.11+; confirm
          with <Cmd>sentry --version</Cmd>.
        </>
      ),
    },
    {
      icon: <SlidersIcon />,
      title: "Setup",
      description: (
        <>
          <Cmd>sentry init [--install]</Cmd> prepares the repository and writes
          the flow for your AI agent.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      title: "The workflow",
      description:
        "Six steps: declare, fill in, validate, link to test, run and compare history.",
    },
    {
      icon: <TerminalIcon />,
      title: "Commands & Skills",
      description: (
        <>
          Full reference for <span className="text-[var(--text-h)]">init</span>,{" "}
          <span className="text-[var(--text-h)]">new</span>,{" "}
          <span className="text-[var(--text-h)]">check</span>,{" "}
          <span className="text-[var(--text-h)]">run</span>,{" "}
          <span className="text-[var(--text-h)]">review</span>,{" "}
          <span className="text-[var(--text-h)]">watch</span>,{" "}
          <span className="text-[var(--text-h)]">status</span>,{" "}
          <span className="text-[var(--text-h)]">context</span>,{" "}
          <span className="text-[var(--text-h)]">report</span>,{" "}
          <span className="text-[var(--text-h)]">history</span>,{" "}
          <span className="text-[var(--text-h)]">archive</span>,{" "}
          <span className="text-[var(--text-h)]">promo</span>,{" "}
          <span className="text-[var(--text-h)]">training</span>,{" "}
          <span className="text-[var(--text-h)]">manual</span>,{" "}
          <span className="text-[var(--text-h)]">prompts</span>,{" "}
          <span className="text-[var(--text-h)]">slides</span>,{" "}
          <span className="text-[var(--text-h)]">hook</span> and{" "}
          <span className="text-[var(--text-h)]">clear</span>.
        </>
      ),
    },
  ],
};

const learnMoreByLang: Record<"pt" | "en", Card[]> = {
  pt: [
    {
      icon: <BranchIcon />,
      title: "Repositório",
      description: "Leia o código-fonte, veja o histórico e dê uma estrela no GitHub.",
      href: "https://github.com/lucasnicolau30/sentry",
      external: true,
    },
    {
      icon: <PackageIcon />,
      title: "Pacote PyPI",
      description: (
        <>
          Instale o <span className="text-[var(--text-h)]">sentry-test</span>{" "}
          direto do índice do PyPI.
        </>
      ),
      href: "https://pypi.org/project/sentry-test/",
      external: true,
    },
    {
      icon: <IssueIcon />,
      title: "Reporte um problema",
      description:
        "Encontrou um bug ou tem uma ideia? Abra uma issue no GitHub.",
      href: "https://github.com/lucasnicolau30/sentry/issues",
      external: true,
    },
  ],
  en: [
    {
      icon: <BranchIcon />,
      title: "Repository",
      description: "Read the source, follow the history and star it on GitHub.",
      href: "https://github.com/lucasnicolau30/sentry",
      external: true,
    },
    {
      icon: <PackageIcon />,
      title: "PyPI package",
      description: (
        <>
          Install <span className="text-[var(--text-h)]">sentry-test</span>{" "}
          straight from the PyPI index.
        </>
      ),
      href: "https://pypi.org/project/sentry-test/",
      external: true,
    },
    {
      icon: <IssueIcon />,
      title: "Report an issue",
      description: "Found a bug or have an idea? Open an issue on GitHub.",
      href: "https://github.com/lucasnicolau30/sentry/issues",
      external: true,
    },
  ],
};

function GetStartedContent({ onNextClick }: { onNextClick: () => void }) {
  const { lang, t } = useLanguage();

  return (
    <div className="mx-auto max-w-5xl px-6 py-14">
      <Reveal>
        <h2 className="text-xl font-semibold text-[var(--text-h)]">
          {t("O que é o Sentry?", "What is Sentry?")}
        </h2>
        <p className="mt-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
          {lang === "pt" ? (
            <>
              Seu agente de IA diz que testou. O{" "}
              <span className="text-[var(--text-h)]">Sentry</span> confere se é
              verdade: roda os testes, mede o que a mudança cobriu e dá um
              veredito que você pode auditar. Cada caso declarado precisa de um
              teste que rodou, o teste de um caso novo tem de falhar sem o
              código novo, e o commit que reprova não sai.
            </>
          ) : (
            <>
              Your AI agent says it tested it.{" "}
              <span className="text-[var(--text-h)]">Sentry</span> checks
              whether that's true: it runs the tests, measures what the change
              covered and gives a verdict you can audit. Each declared case
              needs a test that ran, the test of a new case has to fail without
              the new code, and a commit that fails doesn't go out.
            </>
          )}
        </p>

        <div className="mx-auto mt-5 max-w-2xl">
          <ArvoreDoSentry />
        </div>
      </Reveal>

      <Reveal>
        <h2 className="mt-14 text-xl font-semibold text-[var(--text-h)]">
          {t("Princípios do Sentry", "Sentry's principles")}
        </h2>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
          {principlesByLang[lang].map((card) => (
            <DocCard key={String(card.title)} {...card} />
          ))}
        </div>
      </Reveal>

      <Reveal>
        <h2 className="mt-14 text-xl font-semibold text-[var(--text-h)]">
          {t("O que você pode fazer", "What you can do")}
        </h2>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {actionsByLang[lang].map((card) => (
            <DocCard key={String(card.title)} {...card} />
          ))}
        </div>
      </Reveal>

      <Reveal>
        <h2 className="mt-14 text-xl font-semibold text-[var(--text-h)]">
          {t("Primeiros passos", "First steps")}
        </h2>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
          {firstStepsByLang[lang].map((card) => (
            <DocCard key={String(card.title)} {...card} />
          ))}
        </div>
      </Reveal>

      <Reveal>
        <h2 className="mt-14 text-xl font-semibold text-[var(--text-h)]">
          {t("Saiba mais sobre o Sentry", "Learn more about Sentry")}
        </h2>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {learnMoreByLang[lang].map((card) => (
            <DocCard key={String(card.title)} {...card} />
          ))}
        </div>
      </Reveal>

      <PageFooter
        nextLabel={t("Setup e configuração", "Setup & configuration")}
        onNextClick={onNextClick}
        className="mt-14"
      />
    </div>
  );
}

const setupSectionsByLang = {
  pt: [
    { id: "prepare-o-ambiente", label: "Prepare o ambiente" },
    { id: "instale-a-cli", label: "Instale a CLI" },
    { id: "inicialize-o-repositorio", label: "Inicialize o repositório" },
    { id: "dependencias", label: "Dependências ausentes" },
    { id: "sentry-toml", label: "Configure o sentry.toml" },
    { id: "stacks-suportadas", label: "Stacks suportadas" },
    { id: "gitignore", label: "O que fica versionado" },
  ],
  en: [
    { id: "prepare-o-ambiente", label: "Prepare the environment" },
    { id: "instale-a-cli", label: "Install the CLI" },
    { id: "inicialize-o-repositorio", label: "Initialize the repository" },
    { id: "dependencias", label: "Missing dependencies" },
    { id: "sentry-toml", label: "Configure sentry.toml" },
    { id: "stacks-suportadas", label: "Supported stacks" },
    { id: "gitignore", label: "What gets versioned" },
  ],
};

/** Uma linha da árvore do `.sentry/`. `onde` vale para a pasta e para tudo dentro dela, até outra marca. */
type LinhaArvore = { nome: string; nivel: number; onde?: "git" | "local"; nota?: string };

/**
 * Tudo o que o Sentry cria em `.sentry/`, com a marca de cada item: vai para o Git ou fica só na máquina. As marcas
 * seguem o `.gitignore` que o `init` escreve (há um teste que compara as duas listas).
 */
function arvoreSentry(t: (pt: string, en: string) => string): LinhaArvore[] {
  return [
    { nome: "specs/", nivel: 0, onde: "git" },
    { nome: t("cadastro", "signup") + "/", nivel: 1 },
    { nome: "PROMPT.md", nivel: 2 },
    { nome: "CASES.md", nivel: 2 },
    { nome: "reports/", nivel: 0 },
    { nome: t("latest-NOME.md", "latest-NAME.md"), nivel: 1, onde: "git", nota: t("o relatório de cada task, sobe no push", "each task's report, goes up with the push") },
    { nome: "latest.md", nivel: 1, onde: "local", nota: t("o de run, status, watch e archive", "from run, status, watch and archive") },
    { nome: "slides/", nivel: 0, onde: "git" },
    { nome: t("pagamento", "payment") + ".md", nivel: 1 },
    { nome: "prompts/", nivel: 0, onde: "git", nota: t("só depois do sentry prompts eject", "only after sentry prompts eject") },
    { nome: "promo.md", nivel: 0, onde: "git", nota: t("o briefing opcional do vídeo promocional", "the optional briefing for the promo video") },
    { nome: "storage/", nivel: 0, onde: "git" },
    { nome: t("pagamento", "payment") + "-1.0.0/", nivel: 1 },
    { nome: "README.md", nivel: 2 },
    { nome: "media/", nivel: 2 },
    { nome: "manual/", nivel: 0 },
    { nome: "manual-pt.pdf", nivel: 1, onde: "git", nota: t("o manual do usuário, um PDF por idioma", "the user manual, one PDF per language") },
    { nome: "manual-en.pdf", nivel: 1, onde: "git" },
    { nome: "secoes/", nivel: 1, onde: "local" },
    { nome: "fotos/", nivel: 1, onde: "local" },
    { nome: "generated.json", nivel: 0, onde: "git", nota: t("o que o init instalou", "what init installed") },
    { nome: "training/", nivel: 0, onde: "local", nota: t("os roteiros", "the scripts") },
    { nome: "video/", nivel: 0, onde: "local" },
    { nome: t("promo-pt.mp4", "promo-en.mp4"), nivel: 1, nota: t("pode ser versionado", "can be versioned") },
    { nome: "composition/", nivel: 1, nota: t("o roteiro e a composição que geram o promo", "the script and composition that make the promo") },
    { nome: "share-copy.txt", nivel: 1 },
    { nome: t("training-pagamento-pt.mp4", "training-payment-en.mp4"), nivel: 1, nota: t("pode ser versionado", "can be versioned") },
    { nome: "brand.md", nivel: 0, onde: "local", nota: t("a identidade do projeto", "the project identity") },
    { nome: "brand/", nivel: 0, onde: "local" },
    { nome: "sentry.db", nivel: 0, onde: "local", nota: t("o banco local", "the local database") },
    { nome: "runs/", nivel: 0, onde: "local" },
    { nome: "test-plans/", nivel: 0, onde: "local" },
  ];
}

const ESPACO = "\u00a0";

/** A parte da esquerda de cada linha: os traços que ligam o item à pasta dele. */
function prefixosDaArvore(linhas: LinhaArvore[]): string[] {
  const ultimo = (i: number) => {
    for (let j = i + 1; j < linhas.length; j++) {
      if (linhas[j].nivel < linhas[i].nivel) return true;
      if (linhas[j].nivel === linhas[i].nivel) return false;
    }
    return true;
  };
  return linhas.map((linha, i) => {
    let esquerda = "";
    for (let nivel = 0; nivel < linha.nivel; nivel++) {
      let pai = i - 1;
      while (linhas[pai].nivel !== nivel) pai--;
      esquerda += ultimo(pai) ? ESPACO.repeat(4) : "│" + ESPACO.repeat(3);
    }
    return esquerda + (ultimo(i) ? "└── " : "├── ").replace(/ /g, ESPACO);
  });
}

function ArvoreDoSentry() {
  const { t } = useLanguage();
  const linhas = arvoreSentry(t);
  const prefixos = prefixosDaArvore(linhas);
  const marca = { git: t("vai para o Git", "goes to Git"), local: t("só na máquina", "local only") };
  return (
    <TerminalWindow title="tree">
      <p className="text-[var(--text-h)]">.sentry/</p>
      {linhas.map((linha, i) => (
        <p key={`${i}-${linha.nome}`} className={`whitespace-pre-wrap break-words ${linha.nome.endsWith("/") ? "text-[var(--text)]/70" : "text-[var(--text-h)]"}`}>
          {prefixos[i]}
          {linha.nome}
          {(linha.onde || linha.nota) && (
            <span className={linha.onde === "git" ? "text-[var(--accent)]/80" : "text-[var(--text)]/50"}>
              {"  # "}
              {[linha.onde ? marca[linha.onde] : null, linha.nota].filter(Boolean).join("; ")}
            </span>
          )}
        </p>
      ))}
    </TerminalWindow>
  );
}

const stacksSupportByLang = {
  pt: [
    {
      capability: "Execução da suíte",
      support:
        "qualquer comando com saída JUnit XML: pytest, Jest, Vitest, go test (gotestsum), Surefire, dotnet test, RSpec, PHPUnit",
    },
    {
      capability: "Cobertura",
      support:
        "lcov (nyc, c8, Jest, simplecov), Cobertura XML (JaCoCo, coverlet), coverage.py (JSON), detectados pelo conteúdo",
    },
    {
      capability: "Rastreabilidade caso↔teste",
      support:
        ".py, .js/.jsx/.ts/.tsx, .go, .java/.kt, .cs, .rb, .php, .rs; marcador cenario: funciona em qualquer comentário",
    },
    {
      capability: "Caminhos de erro",
      support:
        "por AST em Python; por padrão sintático (throw, catch, panic, rescue, panic!) nas demais linguagens",
    },
  ],
  en: [
    {
      capability: "Suite execution",
      support:
        "any command with JUnit XML output: pytest, Jest, Vitest, go test (gotestsum), Surefire, dotnet test, RSpec, PHPUnit",
    },
    {
      capability: "Coverage",
      support:
        "lcov (nyc, c8, Jest, simplecov), Cobertura XML (JaCoCo, coverlet), coverage.py (JSON), detected by content",
    },
    {
      capability: "Case↔test traceability",
      support:
        ".py, .js/.jsx/.ts/.tsx, .go, .java/.kt, .cs, .rb, .php, .rs; the cenario: marker works in any comment",
    },
    {
      capability: "Error paths",
      support:
        "via AST in Python; via syntactic pattern (throw, catch, panic, rescue, panic!) in other languages",
    },
  ],
};

function SetupContent({
  onPrevClick,
  onNextClick,
}: {
  onPrevClick: () => void;
  onNextClick: () => void;
}) {
  const { lang, t } = useLanguage();
  const stacksSupport = stacksSupportByLang[lang];

  return (
    <div className="mx-auto max-w-5xl px-6 pb-14 pt-6">
      <div className="flex flex-col gap-6 lg:flex-row lg:gap-12">
        <div className="min-w-0 flex-1">
          <Reveal>
            <h1 className="text-3xl font-semibold uppercase tracking-normal text-[var(--text-h)]">
              {t("Setup e configuração", "Setup & configuration")}
            </h1>
            {lang === "pt" ? (
              <p className="mt-6 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Três comandos preparam o repositório para o ciclo intenção →
                veredito: instalar a CLI, rodar{" "}
                <span className="whitespace-nowrap text-[var(--text-h)]">
                  <span className="text-[var(--accent)]">$</span> sentry init
                </span>{" "}
                e, se quiser, ajustar o{" "}
                <span className="text-[var(--text-h)]">sentry.toml</span>. Nada
                disso é destrutivo:{" "}
                <span className="text-[var(--text-h)]">init</span> é idempotente
                e nunca sobrescreve configuração existente. Ele também mantém a
                skill e o guia que você editou, e avisa. Para pegar a versão
                nova, guarde o que quiser manter, apague o arquivo e rode o
                comando de novo. As análises não rodam o{" "}
                <span className="text-[var(--text-h)]">init</span>.
              </p>
            ) : (
              <p className="mt-6 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Three commands prepare the repository for the intent → verdict
                cycle: install the CLI, run{" "}
                <span className="whitespace-nowrap text-[var(--text-h)]">
                  <span className="text-[var(--accent)]">$</span> sentry init
                </span>{" "}
                and, if you want, tweak{" "}
                <span className="text-[var(--text-h)]">sentry.toml</span>. None
                of it is destructive:{" "}
                <span className="text-[var(--text-h)]">init</span> is idempotent
                and never overwrites existing configuration. It also keeps the
                skill and the guide you edited, and tells you. To get the new
                version, save what you want to keep, delete the file and run it
                again. Analyses don't run{" "}
                <span className="text-[var(--text-h)]">init</span>.
              </p>
            )}
          </Reveal>

          <Reveal>
            <h2
              id="prepare-o-ambiente"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Prepare o ambiente", "Prepare the environment")}
            </h2>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  Quase todo mundo já tem Python instalado, mas vale confirmar a
                  versão antes de seguir, pois o{" "}
                  <span className="text-[var(--text-h)]">Sentry</span> requer
                  3.11+:
                </>
              ) : (
                <>
                  Almost everyone already has Python installed, but it's worth
                  confirming the version before moving on, since{" "}
                  <span className="text-[var(--text-h)]">Sentry</span> requires
                  3.11+:
                </>
              )}
            </p>
            <CodeBlock lines={["python --version", "Python 3.11.0"]} />
            <p className="mb-3 mt-4 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              <Hl>{t(
                "Se a versão for menor que 3.11 ou o comando não existir, instale uma versão atual antes de continuar. Use uma venv (ambiente virtual) em cada projeto: ela isola as dependências do Sentry das do resto da máquina e evita conflito entre projetos. Crie e ative a sua:",
                "If the version is below 3.11 or the command doesn't exist, install a current version before continuing. Use a venv (virtual environment) in each project: it keeps Sentry's dependencies apart from the rest of your machine and avoids conflicts between projects. Create and activate yours:",
              )}</Hl>
            </p>
            <CodeBlock lines={["python -m venv .venv"]} />
            <div className="mt-3">
              <CodeBlock lines={["source .venv/bin/activate", "macOS / Linux"]} />
            </div>
            <div className="mt-3">
              <CodeBlock lines={[".venv\\Scripts\\activate", "Windows"]} />
            </div>
          </Reveal>

          <Reveal>
            <h2
              id="instale-a-cli"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Instale a CLI", "Install the CLI")}
            </h2>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {t(
                "Com a venv ativa, instale via pip e confirme a versão do pacote:",
                "With the venv active, install via pip and confirm the package version:",
              )}
            </p>
            <CodeBlock lines={["pip install sentry-test"]} />
            <div className="mt-3">
              <CodeBlock lines={["sentry --version", "sentry-test x.y.z"]} />
            </div>
          </Reveal>

          <Reveal>
            <h2
              id="inicialize-o-repositorio"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Inicialize o repositório", "Initialize the repository")}
            </h2>
            {lang === "pt" ? (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Dentro do seu projeto, rode{" "}
                <span className="whitespace-nowrap text-[var(--text-h)]">
                  <span className="text-[var(--accent)]">$</span> sentry init
                </span>
                . Ele cria a pasta{" "}
                <span className="text-[var(--text-h)]">.sentry/</span> (specs,
                execuções, relatórios e banco), o{" "}
                <span className="text-[var(--text-h)]">sentry.toml</span>, as
                entradas do{" "}
                <span className="text-[var(--text-h)]">.gitignore</span> e
                escreve o fluxo para o seu agente de IA em dois lugares: a skill{" "}
                <span className="text-[var(--text-h)]">sentry-cases</span>{" "}
                (na pasta de <span className="text-[var(--text-h)]">[init] skills_dirs</span>,{" "}
                <span className="text-[var(--text-h)]">.claude/skills</span> por padrão) e o{" "}
                <span className="text-[var(--text-h)]">AGENT-SENTRY.md</span> na
                raiz, para outros agentes.
              </p>
            ) : (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Inside your project, run{" "}
                <span className="whitespace-nowrap text-[var(--text-h)]">
                  <span className="text-[var(--accent)]">$</span> sentry init
                </span>
                . It creates the{" "}
                <span className="text-[var(--text-h)]">.sentry/</span> folder
                (specs, runs, reports and database), the{" "}
                <span className="text-[var(--text-h)]">sentry.toml</span>, the{" "}
                <span className="text-[var(--text-h)]">.gitignore</span>{" "}
                entries, and writes the flow for your AI agent in two places:
                the <span className="text-[var(--text-h)]">sentry-cases</span>{" "}
                skill (in the folder of <span className="text-[var(--text-h)]">[init] skills_dirs</span>,{" "}
                <span className="text-[var(--text-h)]">.claude/skills</span> by default) and{" "}
                <span className="text-[var(--text-h)]">AGENT-SENTRY.md</span> at
                the root, for other agents.
              </p>
            )}
            <CodeBlock lines={["cd your-project", "sentry init"]} />
          </Reveal>

          <Reveal>
            <h2
              id="dependencias"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Dependências ausentes", "Missing dependencies")}
            </h2>
            {lang === "pt" ? (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Se faltar pytest{" "}
                ou coverage, o{" "}
                <span className="text-[var(--text-h)]">init</span> avisa em vez
                de falhar. Para instalar junto, use a flag{" "}
                <span className="whitespace-nowrap text-[var(--text-h)]">
                  <span className="text-[var(--accent)]">$</span> --install
                </span>
                :
              </p>
            ) : (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                If pytest or{" "}
                coverage are
                missing, <span className="text-[var(--text-h)]">init</span>{" "}
                warns instead of failing. To install them too, use the{" "}
                <span className="whitespace-nowrap text-[var(--text-h)]">
                  <span className="text-[var(--accent)]">$</span> --install
                </span>{" "}
                flag:
              </p>
            )}
            <CodeBlock lines={["sentry init --install"]} />
          </Reveal>

          <Reveal>
            <h2
              id="sentry-toml"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Configure o sentry.toml", "Configure sentry.toml")}
            </h2>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  Fica na raiz, é versionável e sem segredos. Tudo além do que o{" "}
                  <span className="text-[var(--text-h)]">init</span> já escreve
                  é opcional; ajuste só o que o seu projeto precisa:
                </>
              ) : (
                <>
                  Lives at the root, is versionable and holds no secrets.
                  Everything beyond what{" "}
                  <span className="text-[var(--text-h)]">init</span> already
                  writes is optional; adjust only what your project needs:
                </>
              )}
            </p>
            <TerminalWindow title="sentry.toml">
              <p className="text-[var(--text-h)]">[project]</p>
              <p className="pl-2">
                name ={" "}
                <span className="text-[var(--accent)]">
                  {t('"meu-projeto"', '"my-project"')}
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">[specs]</p>
              <p className="pl-2">
                path ={" "}
                <span className="text-[var(--accent)]">".sentry/specs"</span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">[test]</p>
              <p className="pl-2">
                command ={" "}
                <span className="text-[var(--accent)]">"npx jest"</span>{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "qualquer executor com saída JUnit XML",
                    "any runner that exports JUnit XML",
                  )}
                </span>
              </p>
              <p className="pl-2">
                junit_xml ={" "}
                <span className="text-[var(--accent)]">
                  "reports/junit.xml"
                </span>{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "sem isto, injeta --junitxml (pytest)",
                    "without this, injects --junitxml (pytest)",
                  )}
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">[tests]</p>
              <p className="pl-2">
                paths = <span className="text-[var(--accent)]">["tests"]</span>{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "padrão: tests, test, spec, __tests__",
                    "default: tests, test, spec, __tests__",
                  )}
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">[coverage]</p>
              <p className="pl-2">
                path ={" "}
                <span className="text-[var(--accent)]">
                  "coverage/lcov.info"
                </span>
              </p>
              <p className="pl-2">
                format = <span className="text-[var(--accent)]">"lcov"</span>{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "opcional: detectado pelo conteúdo",
                    "optional: detected by content",
                  )}
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">
                [e2e]{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "opcional: segunda suíte para casos de camada frontend",
                    "optional: second suite for frontend-layer cases",
                  )}
                </span>
              </p>
              <p className="pl-2">
                command ={" "}
                <span className="text-[var(--accent)]">
                  "npx playwright test --reporter=junit"
                </span>
              </p>
              <p className="pl-2">
                junit_xml ={" "}
                <span className="text-[var(--accent)]">
                  "frontend/reports/junit.xml"
                </span>
              </p>
              <p className="pl-2">
                paths ={" "}
                <span className="text-[var(--accent)]">["frontend/e2e"]</span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">
                [video]{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "opcional: o agente que roda o brag (padrão: Claude)",
                    "optional: the agent that runs the brag (default: Claude)",
                  )}
                </span>
              </p>
              <p className="pl-2">
                agente ={" "}
                <span className="text-[var(--accent)]">
                  {'["meu-agente", "--rodar", "{prompt}"]'}
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">
                [init]{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "opcional: onde a skill sentry-cases é gravada (padrão: .claude/skills)",
                    "optional: where the sentry-cases skill is written (default: .claude/skills)",
                  )}
                </span>
              </p>
              <p className="pl-2">
                skills_dirs ={" "}
                <span className="text-[var(--accent)]">
                  {'[".claude/skills", ".agentes/skills"]'}
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">[analysis]</p>
              <p className="pl-2">
                run_tests_by_default ={" "}
                <span className="text-[var(--accent)]">false</span>
              </p>
              <p className="pl-2">
                timeout_seconds ={" "}
                <span className="text-[var(--accent)]">300</span>
              </p>
              <p className="pl-2">
                exclude ={" "}
                <span className="text-[var(--accent)]">["frontend/"]</span>{" "}
                <span className="text-[var(--text)]/40">
                  # {t("diretórios fora do escopo", "directories out of scope")}
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">[policy.thresholds]</p>
              <p className="pl-2">
                changed_coverage ={" "}
                <span className="text-[var(--accent)]">85</span>
              </p>
              <p className="pl-2">
                global_coverage ={" "}
                <span className="text-[var(--accent)]">90</span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">[policy.severities]</p>
              <p className="pl-2">
                coverage-missing ={" "}
                <span className="text-[var(--accent)]">"alta"</span>{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "sobrescreve a severidade de qualquer regra",
                    "overrides the severity of any rule",
                  )}
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">[catalog.fields]</p>
              <p className="pl-2">
                matricula ={" "}
                <span className="text-[var(--accent)]">
                  ["vazio", "formato-invalido", "valida"]
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">[dimensions]</p>
              <p className="pl-2">
                disabled = <span className="text-[var(--accent)]">[]</span>{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "eixos que não se aplicam ao projeto",
                    "axes that don't apply to the project",
                  )}
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">
                [modules]{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "sentry archive por specs certificadas",
                    "sentry archive by certified specs",
                  )}
                </span>
              </p>
              <p className="pl-2">
                pagamento ={" "}
                <span className="text-[var(--accent)]">
                  ["cadastro", "login"]
                </span>
              </p>
              <p className="mt-2 text-[var(--text-h)]">
                [modules.pagina-inicial]{" "}
                <span className="text-[var(--text)]/40">
                  #{" "}
                  {t(
                    "sentry archive por rota fotografada",
                    "sentry archive by photographed route",
                  )}
                </span>
              </p>
              <p className="pl-2">
                rotas = <span className="text-[var(--accent)]">["/", "/docs"]</span>
              </p>
            </TerminalWindow>
            <p className="mt-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  Sem limiar declarado em [policy.thresholds], o{" "}
                  <span className="text-[var(--text-h)]">Sentry</span> não
                  inventa um mínimo: quem define "quanto basta" é o projeto.
                </>
              ) : (
                <>
                  Without a threshold declared in [policy.thresholds],{" "}
                  <span className="text-[var(--text-h)]">Sentry</span> never
                  invents a minimum: the project decides what's "enough".
                </>
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2
              id="stacks-suportadas"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Stacks suportadas", "Supported stacks")}
            </h2>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  A derivação, do pedido à matriz de casos, é agnóstica de
                  linguagem: o{" "}
                  <span className="text-[var(--text-h)]">CASES.md</span> é
                  markdown e o catálogo raciocina sobre tipo de dado, não sobre
                  código. A verificação depende do formato de intercâmbio que
                  sua suíte exporta, não da ferramenta:
                </>
              ) : (
                <>
                  Derivation, from request to case matrix, is
                  language-agnostic:{" "}
                  <span className="text-[var(--text-h)]">CASES.md</span> is
                  markdown and the catalog reasons about data type, not code.
                  Verification depends on the exchange format your suite
                  exports, not on the tool:
                </>
              )}
            </p>
            <div className="overflow-hidden rounded-xl border border-[var(--border)] transition-transform duration-300 hover:-translate-y-1">
              {stacksSupport.map((item, index) => (
                <div
                  key={item.capability}
                  className={`bg-[var(--bg-alt)] px-5 py-3 ${index < stacksSupport.length - 1 ? "border-b border-[var(--border)]" : ""}`}
                >
                  <p className="text-base font-semibold text-[var(--text-h)]">
                    {item.capability}
                  </p>
                  <p className="mt-1 text-left sm:text-justify text-base leading-relaxed text-[var(--text)]/70">
                    {item.support}
                  </p>
                </div>
              ))}
            </div>
            <p className="mt-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  Camada <span className="text-[var(--text-h)]">frontend</span>{" "}
                  é verificada por uma segunda suíte, declarada em{" "}
                  <span className="text-[var(--text-h)]">[e2e]</span>; o
                  reporter JUnit do Playwright encaixa nativamente. Seus casos
                  nunca ganham cobertura de linha: o status vem de evidência de
                  execução (o cenário rodou e passou, trace/screenshot anexado),
                  nunca de um número de cobertura.
                </>
              ) : (
                <>
                  The <span className="text-[var(--text-h)]">frontend</span>{" "}
                  layer is verified by a second suite, declared under{" "}
                  <span className="text-[var(--text-h)]">[e2e]</span>;
                  Playwright's JUnit reporter is a native fit. Its cases never
                  get line coverage: status comes from execution evidence (the
                  scenario ran and passed, trace/screenshot attached), never
                  from a coverage number.
                </>
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2
              id="gitignore"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("O que fica versionado", "What gets versioned")}
            </h2>
            <p className="text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  O relatório de cada task sobe no push, em{" "}
                  <span className="text-[var(--text-h)]">.sentry/reports/latest-NOME.md</span>.
                  Assim o time vê no próprio repositório o que foi testado em
                  cada mudança e o resultado. O nome vem do{" "}
                  <span className="whitespace-nowrap text-[var(--text-h)]">--task</span> do{" "}
                  <span className="text-[var(--text-h)]">sentry review</span>: rodar a mesma
                  task de novo troca o arquivo dela, e o git log guarda as
                  versões antigas. Ficam fora do Git as execuções, o banco e o
                  relatório local. O histórico fica local, e o{" "}
                  <span className="text-[var(--text-h)]">sentry history</span>{" "}
                  compara as execuções. Também vai para o Git:{" "}
                  <span className="text-[var(--text-h)]">.sentry/storage/</span>{" "}
                  é versionado, porque é ali que{" "}
                  <span className="text-[var(--text-h)]">sentry archive</span>{" "}
                  versiona print, vídeo e veredito por módulo. As specs em{" "}
                  <span className="text-[var(--text-h)]">.sentry/specs/</span>{" "}
                  são versionadas e nunca removidas: são intenção declarada, não
                  evidência gerada. Sem elas no repositório, um checkout limpo
                  não tem matriz de casos e a análise sai inconclusiva por falta
                  de spec, em vez de medir.
                  Os roteiros de vídeo em{" "}
                  <span className="text-[var(--text-h)]">.sentry/training/</span>{" "}
                  e as seções do manual em{" "}
                  <span className="text-[var(--text-h)]">.sentry/manual/secoes/</span>{" "}
                  também ficam fora do Git por padrão, porque são escritos à mão e servem a quem os escreveu;
                  quem quiser versioná-los escreve{" "}
                  <span className="text-[var(--text-h)]">!.sentry/training/</span> ou{" "}
                  <span className="text-[var(--text-h)]">!.sentry/manual/secoes/</span>{" "}
                  no <W>.gitignore</W>. Os vídeos em{" "}
                  <span className="text-[var(--text-h)]">.sentry/video/</span> ficam fora do Git por
                  padrão; para versionar, veja a aba Vídeos.
                </>
              ) : (
                <>
                  The report of each task goes up with the push, in{" "}
                  <span className="text-[var(--text-h)]">.sentry/reports/latest-NAME.md</span>.
                  That way the team sees, in the repository itself, what was tested in
                  each change and the result. The name comes from the{" "}
                  <span className="whitespace-nowrap text-[var(--text-h)]">--task</span> of{" "}
                  <span className="text-[var(--text-h)]">sentry review</span>: running the same
                  task again replaces its file, and git log keeps the old
                  versions. Runs, the database and the local report stay out of
                  Git. The history stays local, and{" "}
                  <span className="text-[var(--text-h)]">sentry history</span>{" "}
                  compares the runs. Also versioned:{" "}
                  <span className="text-[var(--text-h)]">.sentry/storage/</span>{" "}
                  is versioned, since that's where{" "}
                  <span className="text-[var(--text-h)]">sentry archive</span>{" "}
                  versions screenshot, video and verdict per module. Specs in{" "}
                  <span className="text-[var(--text-h)]">.sentry/specs/</span>{" "}
                  are versioned and never removed: they're declared intent, not
                  generated evidence. Without them in the repository, a clean
                  checkout has no case matrix and the analysis comes back
                  inconclusive for lack of a spec instead of measuring.
                  Video scripts in{" "}
                  <span className="text-[var(--text-h)]">.sentry/training/</span>{" "}
                  and manual sections in{" "}
                  <span className="text-[var(--text-h)]">.sentry/manual/secoes/</span>{" "}
                  also stay out of Git by default, because they are written by hand and serve whoever wrote them;
                  to version them, write{" "}
                  <span className="text-[var(--text-h)]">!.sentry/training/</span> or{" "}
                  <span className="text-[var(--text-h)]">!.sentry/manual/secoes/</span>{" "}
                  in <W>.gitignore</W>. The videos in{" "}
                  <span className="text-[var(--text-h)]">.sentry/video/</span> stay out of Git by
                  default; to version them, see the Videos tab.
                </>
              )}
            </p>
          </Reveal>

          <PageFooter
            prevLabel={t("Comece aqui", "Getting started")}
            onPrevClick={onPrevClick}
            nextLabel={t("O fluxo de trabalho", "The workflow")}
            onNextClick={onNextClick}
            className="mt-14"
          />
        </div>

        <DocsSidebar
          sections={setupSectionsByLang[lang]}
          label={t("Nesta página", "On this page")}
        />
      </div>
    </div>
  );
}

const workflowSectionsByLang = {
  pt: [
    { id: "declare-a-intencao", label: "1. Declare a intenção" },
    { id: "preencha-com-o-agente", label: "2. Preencha com o agente" },
    { id: "valide-a-estrutura", label: "3. Valide a estrutura" },
    { id: "ligue-caso-a-teste", label: "4. Ligue caso a teste" },
    { id: "rode-e-persista", label: "5. Rode e persista" },
    { id: "releia-e-compare", label: "6. Releia e compare" },
  ],
  en: [
    { id: "declare-a-intencao", label: "1. Declare intent" },
    { id: "preencha-com-o-agente", label: "2. Fill in with the agent" },
    { id: "valide-a-estrutura", label: "3. Validate the structure" },
    { id: "ligue-caso-a-teste", label: "4. Link case to test" },
    { id: "rode-e-persista", label: "5. Run and persist" },
    { id: "releia-e-compare", label: "6. Read back and compare" },
  ],
};

const coverageDimensionsByLang = {
  pt: [
    {
      dimension: "Requisitos e regras de negócio",
      evidence: "cenários da spec com teste associado",
    },
    {
      dimension: "APIs, persistência, transações e integrações",
      evidence: "casos de tipo contrato/integração e camada integração",
    },
    {
      dimension: "Exceções, resiliência e recuperação",
      evidence: "caminhos de erro alterados executados por algum teste",
    },
    {
      dimension: "Segurança e autorização",
      evidence: "campos de tipo rota com todas as classes de acesso cobertas",
    },
    {
      dimension: "Interface e fluxo de usuário",
      evidence: "casos de camada frontend com evidência de execução e2e",
    },
  ],
  en: [
    {
      dimension: "Requirements and business rules",
      evidence: "spec scenarios with an associated test",
    },
    {
      dimension: "APIs, persistence, transactions and integrations",
      evidence: "contract/integration-type cases and integration layer",
    },
    {
      dimension: "Exceptions, resilience and recovery",
      evidence: "changed error paths executed by some test",
    },
    {
      dimension: "Security and authorization",
      evidence: "route-type fields with all access classes covered",
    },
    {
      dimension: "Interface and user flow",
      evidence: "frontend-layer cases with e2e execution evidence",
    },
  ],
};

function WorkflowContent({
  onPrevClick,
  onNextClick,
}: {
  onPrevClick: () => void;
  onNextClick: () => void;
}) {
  const { lang, t } = useLanguage();
  const coverageDimensions = coverageDimensionsByLang[lang];

  return (
    <div className="mx-auto max-w-5xl px-6 pb-14 pt-6">
      <div className="flex flex-col gap-6 lg:flex-row lg:gap-12">
        <div className="min-w-0 flex-1">
          <Reveal>
            <h1 className="text-3xl font-semibold uppercase tracking-normal text-[var(--text-h)]">
              {t("O fluxo de trabalho", "The workflow")}
            </h1>
            <p className="mt-6 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {t(
                "Seis passos entre o pedido em texto livre e o veredito auditável. Todo passo também funciona sem agente, pelos comandos abaixo; o agente só automatiza a parte de redação.",
                "Six steps between the free-text request and the auditable verdict. Every step also works without an agent, via the commands below; the agent just automates the writing part.",
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2
              id="declare-a-intencao"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("1. Declare a intenção", "1. Declare intent")}
            </h2>
            {lang === "pt" ? (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Cria{" "}
                <span className="text-[var(--text-h)]">
                  .sentry/specs/NOME/
                </span>{" "}
                com o <span className="text-[var(--text-h)]">PROMPT.md</span>{" "}
                (pedido preservado) e o{" "}
                <span className="text-[var(--text-h)]">CASES.md</span> em
                branco.
              </p>
            ) : (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Creates{" "}
                <span className="text-[var(--text-h)]">
                  .sentry/specs/NAME/
                </span>{" "}
                with <span className="text-[var(--text-h)]">PROMPT.md</span>{" "}
                (the request preserved) and a blank{" "}
                <span className="text-[var(--text-h)]">CASES.md</span>.
              </p>
            )}
            <CodeBlock
              lines={[
                t(
                  'sentry new "cadastro de cliente"',
                  'sentry new "customer registration"',
                ),
              ]}
            />
          </Reveal>

          <Reveal>
            <h2
              id="preencha-com-o-agente"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("2. Preencha com o agente", "2. Fill in with the agent")}
            </h2>
            {lang === "pt" ? (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                A skill{" "}
                <span className="text-[var(--text-h)]">sentry-cases</span>{" "}
                pergunta o que estiver ambíguo antes de escrever, e preenche o{" "}
                <span className="text-[var(--text-h)]">CASES.md</span> seguindo
                o template. O agente declara requisito, camada, tipo,
                prioridade, entrada e resultado esperado, nunca o status: quem
                mede a realidade é o{" "}
                <span className="text-[var(--text-h)]">Sentry</span>.
              </p>
            ) : (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                The <span className="text-[var(--text-h)]">sentry-cases</span>{" "}
                skill asks about anything ambiguous before writing, and fills in{" "}
                <span className="text-[var(--text-h)]">CASES.md</span> following
                the template. The agent declares requisito (requirement), camada
                (layer), tipo (type), prioridade (priority), entrada (input) and
                resultado esperado (expected result), never status:{" "}
                <span className="text-[var(--text-h)]">Sentry</span> is the one
                measuring reality.
              </p>
            )}
            <TerminalWindow title="CASES.md">
              <p className="text-[var(--text)]/40"># CASES.md</p>
              <p className="mt-2 text-[var(--text-h)]">
                ## {t("Cadastro de cliente", "Customer registration")}
              </p>
              <p className="mt-2 text-[var(--text)]/70">
                - **requisito**:{" "}
                {t("validar CPF antes de salvar", "validate CPF before saving")}
              </p>
              <p className="text-[var(--text)]/70">
                - **camada**: backend
              </p>
              <p className="text-[var(--text)]/70">
                - **tipo**: unitário
              </p>
              <p className="text-[var(--text)]/70">
                - **classe**: cpf
              </p>
              <p className="text-[var(--text)]/70">
                - **prioridade**: alta
              </p>
              <p className="text-[var(--text)]/70">
                - **entrada**:{" "}
                {t(
                  "CPF com dígito verificador inválido",
                  "CPF with invalid check digit",
                )}
              </p>
              <p className="text-[var(--text)]/70">
                - **resultado esperado**:{" "}
                {t(
                  "rejeita com erro de validação",
                  "rejects with a validation error",
                )}
              </p>
            </TerminalWindow>
          </Reveal>

          <Reveal>
            <h2
              id="valide-a-estrutura"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("3. Valide a estrutura", "3. Validate the structure")}
            </h2>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {t(
                "Confere vocabulário, estrutura e a cobrança das classes de equivalência do catálogo antes de rodar qualquer teste:",
                "Checks vocabulary, structure and required catalog equivalence classes before running any test:",
              )}
            </p>
            <CodeBlock
              lines={[
                t(
                  "sentry check cadastro",
                  "sentry check signup",
                ),
              ]}
            />

            {lang === "pt" ? (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                O catálogo é uma tabela fixa de situações que precisam de teste,
                por tipo de campo; não gera casos, cobra os que o agente deixou
                de declarar. Tipos conhecidos:{" "}
                <span className="text-[var(--text-h)]">cpf</span>,{" "}
                <span className="text-[var(--text-h)]">cnpj</span>,{" "}
                <span className="text-[var(--text-h)]">email</span>,{" "}
                <span className="text-[var(--text-h)]">senha</span>,{" "}
                <span className="text-[var(--text-h)]">data</span>,{" "}
                <span className="text-[var(--text-h)]">telefone</span>,{" "}
                <span className="text-[var(--text-h)]">cep</span>,{" "}
                <span className="text-[var(--text-h)]">inteiro</span>,{" "}
                <span className="text-[var(--text-h)]">decimal</span>,{" "}
                <span className="text-[var(--text-h)]">texto</span>,{" "}
                <span className="text-[var(--text-h)]">rota</span>,{" "}
                <span className="text-[var(--text-h)]">formulario</span>,{" "}
                <span className="text-[var(--text-h)]">navegacao</span>,{" "}
                <span className="text-[var(--text-h)]">responsivo</span> e{" "}
                <span className="text-[var(--text-h)]">acessibilidade</span>,
                sendo que os quatro últimos são para casos de camada{" "}
                <span className="text-[var(--text-h)]">frontend</span>,
                verificados por evidência de execução do Playwright. Uma classe
                que não faz sentido pode ser dispensada com justificativa em vez
                de virar caso artificial:
              </p>
            ) : (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                The catalog is a fixed table of situations that need a test, per
                field type; it doesn't generate cases, it charges for the ones
                the agent left undeclared. Known types:{" "}
                <span className="text-[var(--text-h)]">cpf</span>,{" "}
                <span className="text-[var(--text-h)]">cnpj</span>,{" "}
                <span className="text-[var(--text-h)]">email</span>,{" "}
                <span className="text-[var(--text-h)]">senha</span> (password),{" "}
                <span className="text-[var(--text-h)]">data</span> (date),{" "}
                <span className="text-[var(--text-h)]">telefone</span> (phone),{" "}
                <span className="text-[var(--text-h)]">cep</span> (zip),{" "}
                <span className="text-[var(--text-h)]">inteiro</span> (integer),{" "}
                <span className="text-[var(--text-h)]">decimal</span>,{" "}
                <span className="text-[var(--text-h)]">texto</span> (text),{" "}
                <span className="text-[var(--text-h)]">rota</span> (route),{" "}
                <span className="text-[var(--text-h)]">formulario</span> (form),{" "}
                <span className="text-[var(--text-h)]">navegacao</span>{" "}
                (navigation),{" "}
                <span className="text-[var(--text-h)]">responsivo</span>{" "}
                (responsive) and{" "}
                <span className="text-[var(--text-h)]">acessibilidade</span>{" "}
                (accessibility), and the last four are for
                <span className="text-[var(--text-h)]"> frontend</span>-layer
                cases, verified by Playwright execution evidence. A class that
                doesn't make sense can be waived with justification instead of
                turning into an artificial case:
              </p>
            )}
            <TerminalWindow title="CASES.md">
              <p className="text-[var(--text-h)]">
                ## Classes não aplicáveis
              </p>
              <p className="mt-1 text-[var(--text)]/70">
                -{" "}
                <span className="text-[var(--text-h)]">
                  exclude/max-length-exceeded
                </span>
                :{" "}
                {t(
                  "é parâmetro de configuração, não campo de formulário",
                  "it's a configuration parameter, not a form field",
                )}
              </p>
            </TerminalWindow>

            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {t(
                "A cobertura é medida em cinco dimensões, cada uma reportando coberta, parcial, não coberta ou não aplicável, com evidência:",
                "Coverage is measured across five dimensions, each reporting covered, partial, not covered or not applicable, with evidence:",
              )}
            </p>
            <div className="overflow-hidden rounded-xl border border-[var(--border)] transition-transform duration-300 hover:-translate-y-1">
              {coverageDimensions.map((item, index) => (
                <div
                  key={item.dimension}
                  className={`bg-[var(--bg-alt)] px-5 py-3 ${index < coverageDimensions.length - 1 ? "border-b border-[var(--border)]" : ""}`}
                >
                  <p className="text-base font-semibold text-[var(--text-h)]">
                    {item.dimension}
                  </p>
                  <p className="mt-1 text-left sm:text-justify text-base leading-relaxed text-[var(--text)]/70">
                    {item.evidence}
                  </p>
                </div>
              ))}
            </div>
            <p className="mt-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {t(
                '"Não aplicável" é distinto de "não coberta": um projeto sem rotas não é punido na dimensão de segurança.',
                '"Not applicable" is different from "not covered": a project without routes isn\'t penalized on the security dimension.',
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2
              id="ligue-caso-a-teste"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("4. Ligue caso a teste", "4. Link case to test")}
            </h2>
            {lang === "pt" ? (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Seu agente liga cada caso do{" "}
                <span className="text-[var(--text-h)]">CASES.md</span> ao teste
                real com um marcador de comentário, com o nome exato do caso;
                funciona em qualquer linguagem com comentário:
              </p>
            ) : (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Your agent links each case in{" "}
                <span className="text-[var(--text-h)]">CASES.md</span> to the
                real test with a comment marker, using the case's exact name;
                works in any language that supports comments:
              </p>
            )}
            <TerminalWindow title="test_customer.py">
              <p className="text-[var(--text)]/40">
                # cenario:{" "}
                {t(
                  "cliente com CPF inválido é rejeitado",
                  "customer with invalid CPF is rejected",
                )}
              </p>
              <p className="text-[var(--text-h)]">
                def test_customer_invalid_cpf():
              </p>
              <p className="pl-4 text-[var(--text)]/60">...</p>
            </TerminalWindow>
          </Reveal>

          <Reveal>
            <h2
              id="rode-e-persista"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("5. Rode e persista", "5. Run and persist")}
            </h2>
            {lang === "pt" ? (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Roda a suíte, lê diff e cobertura, aplica as treze regras
                determinísticas e persiste o resultado. Sem{" "}
                <span className="whitespace-nowrap text-[var(--text-h)]">
                  <span className="text-[var(--accent)]">$</span> --run-tests
                </span>{" "}
                nenhuma suíte roda e a cobertura é a da última execução
                completa. Sem execução completa anterior, o veredito tende a
                inconclusivo:
              </p>
            ) : (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Runs the suite, reads diff and coverage, applies the thirteen
                deterministic rules and persists the result. Without{" "}
                <span className="whitespace-nowrap text-[var(--text-h)]">
                  <span className="text-[var(--accent)]">$</span> --run-tests
                </span>{" "}
                no suite runs and the coverage is the last full run's. With no
                earlier full run, the verdict tends toward inconclusive:
              </p>
            )}
            <CodeBlock
              lines={[
                t(
                  "sentry run --spec cadastro --run-tests",
                  "sentry run --spec signup --run-tests",
                ),
              ]}
            />
          </Reveal>

          <Reveal>
            <h2
              id="releia-e-compare"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("6. Releia e compare", "6. Read back and compare")}
            </h2>
            {lang === "pt" ? (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                <Cmd>report</Cmd> exibe o último relatório; <Cmd>history</Cmd>{" "}
                lista execuções e compara as duas últimas: cobertura, testes,
                achados novos, resolvidos e persistentes.
              </p>
            ) : (
              <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                <Cmd>report</Cmd> shows the latest report; <Cmd>history</Cmd>{" "}
                lists runs and compares the last two: coverage, tests, new,
                resolved and persistent findings.
              </p>
            )}
            <div className="space-y-3">
              <CodeBlock lines={["sentry report"]} />
              <CodeBlock lines={["sentry history"]} />
            </div>
          </Reveal>

          <PageFooter
            prevLabel={t("Setup e configuração", "Setup & configuration")}
            onPrevClick={onPrevClick}
            nextLabel={t("Vídeos", "Videos")}
            onNextClick={onNextClick}
            className="mt-14"
          />
        </div>

        <DocsSidebar
          sections={workflowSectionsByLang[lang]}
          label={t("Nesta página", "On this page")}
        />
      </div>
    </div>
  );
}

const videosSectionsByLang = {
  pt: [
    { id: "visao-geral", label: "O que são os vídeos" },
    { id: "agente", label: "Qual agente roda o brag" },
    { id: "promo", label: "sentry promo" },
    { id: "training", label: "sentry training" },
    { id: "identidade", label: "Identidade, texto e slides" },
    { id: "onde-ficam", label: "Onde ficam os arquivos" },
    { id: "alterar", label: "Como alterar um vídeo" },
  ],
  en: [
    { id: "visao-geral", label: "What the videos are" },
    { id: "agente", label: "Which agent runs the brag" },
    { id: "promo", label: "sentry promo" },
    { id: "training", label: "sentry training" },
    { id: "identidade", label: "Identity, text and slides" },
    { id: "onde-ficam", label: "Where the files live" },
    { id: "alterar", label: "How to change a video" },
  ],
};

function VideosContent({
  onPrevClick,
  onNextClick,
}: {
  onPrevClick: () => void;
  onNextClick: () => void;
}) {
  const { lang, t } = useLanguage();
  const paragraph =
    "mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80";
  const heading = "mt-14 text-xl font-semibold text-[var(--text-h)]";
  // Exemplo do roteiro, no padrão dos outros terminais: nomes do Sentry em branco, valores em cinza.
  const linha = "whitespace-pre-wrap break-words text-[var(--text)]/70";
  const chave = (nome: string) => <W>{`"${nome}"`}</W>;

  return (
    <div className="mx-auto max-w-5xl px-6 pb-14 pt-6">
      <div className="flex flex-col gap-6 lg:flex-row lg:gap-12">
        <div className="min-w-0 flex-1">
          <Reveal>
            <h1 className="text-3xl font-semibold uppercase tracking-normal text-[var(--text-h)]">
              {t("Vídeos", "Videos")}
            </h1>
            <p className="mt-6 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  O <W>Sentry</W> também faz vídeo. O <W>sentry promo</W> gera o
                  vídeo do projeto e o <W>sentry training</W> grava o
                  treinamento de um módulo. São extras: ficam fora do ciclo do
                  veredito.
                </>
              ) : (
                <>
                  <W>Sentry</W> also makes videos. <W>sentry promo</W> builds
                  the project video and <W>sentry training</W> records a
                  module's training. They are extras: they sit outside the
                  verdict cycle.
                </>
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2 id="visao-geral" className={heading}>
              {t("O que são os vídeos", "What the videos are")}
            </h2>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  O <W>promo</W> roda o agente, e o <W>training</W> também, quando você
                  usa <W>--agent</W>. Por isso gastam tokens, só quando você pede. O veredito continua sem nenhuma chamada de
                  IA: a afirmação de zero IA vale só para ele. O{" "}
                  <W>training</W> não certifica nada, só grava e não dá
                  veredito; só o veredito certifica.
                </>
              ) : (
                <>
                  <W>promo</W> runs the agent, and so does <W>training</W> when you use{" "}
                  <W>--agent</W>. That is why they spend tokens, only when you ask. The verdict still makes no AI call at all: the
                  zero-AI claim holds for it alone. <W>training</W> certifies
                  nothing, it only records and issues no verdict; only the
                  verdict certifies.
                </>
              )}
            </p>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  Os dois precisam do ffmpeg. O promo precisa de um agente de IA
                  de linha de comando, e o training, só com <W>--agent</W>. O
                  agente padrão é o Claude; para usar outro, declare-o em <W>[video] agente</W> no{" "}
                  <W>sentry.toml</W>, como mostra a próxima seção. No <W>training</W>,
                  o Playwright também é instalado sozinho, se ainda não estiver.
                  Se algo não puder ser instalado, o comando para com uma
                  mensagem clara e um código de saída diferente de zero, sem
                  alternativa silenciosa.
                </>
              ) : (
                <>
                  Both need ffmpeg. The promo needs a command-line AI agent, and
                  the training only with <W>--agent</W>. The default agent is
                  Claude; to use another, declare it in{" "}
                  <W>[video] agente</W> in <W>sentry.toml</W>, as the next
                  section shows. For <W>training</W>, Playwright is installed
                  on its own too, if it isn't there yet. If something can't be
                  installed, the command stops with a clear message and a
                  non-zero exit code, with no silent fallback.
                </>
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2 id="agente" className={heading}>
              {t("Qual agente roda o brag", "Which agent runs the brag")}
            </h2>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  O brag é uma skill de agente, não de uma empresa: o <W>Sentry</W>{" "}
                  aciona o agente que você declarar. O <W>agente</W> é uma lista
                  com o comando, e o texto <W>{"{prompt}"}</W> marca onde entra
                  o pedido do vídeo. Um comando sem <W>{"{prompt}"}</W> é
                  recusado antes de rodar.
                </>
              ) : (
                <>
                  Brag is an agent skill, not a company's: <W>Sentry</W> runs the
                  agent you declare. The <W>agente</W> is a list holding the
                  command, and the text <W>{"{prompt}"}</W> marks where the
                  video request goes. A command without <W>{"{prompt}"}</W> is
                  refused before it runs.
                </>
              )}
            </p>
            <TerminalWindow title="sentry.toml">
              <p className="whitespace-pre-wrap break-words text-[var(--text-h)]">[video]</p>
              <p className="whitespace-pre-wrap break-words text-[var(--text)]/70">
                {'agente = ["meu-agente", "--rodar", "{prompt}"]'}
              </p>
            </TerminalWindow>
            <p className="mt-4 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  Com agente declarado, o <W>Sentry</W> não procura nem instala a skill
                  brag, porque cada agente guarda as skills num lugar: ela
                  precisa estar disponível para ele, e o pedido a chama pelo
                  nome. Sem declaração, vale o Claude, com a skill brag
                  procurada e instalada pelo <W>Sentry</W>, se faltar.
                </>
              ) : (
                <>
                  With a declared agent, <W>Sentry</W> neither looks for nor installs
                  the brag skill, since each agent keeps skills somewhere
                  different: it must be available to that agent, and the
                  request calls it by name. Without a declaration, Claude{" "}
                  applies, with the brag skill looked up and installed by{" "}
                  <W>Sentry</W> if it's missing.
                </>
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2 id="promo" className={heading}>
              sentry promo
            </h2>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  Gera o vídeo promocional do projeto com a skill brag, direto
                  do repositório, em{" "}
                  <W>.sentry/video/promo-IDIOMA.mp4</W>. O padrão é
                  português; com <W>--lang en</W> o brag roda de novo, em
                  inglês.
                </>
              ) : (
                <>
                  Builds the project's promo video with the brag skill, straight
                  from the repository, at{" "}
                  <W>.sentry/video/promo-LANGUAGE.mp4</W>. The default is
                  Portuguese; with <W>--lang en</W> brag runs again, in
                  English.
                </>
              )}
            </p>
            <div className="space-y-3">
              <CodeBlock lines={["sentry promo"]} />
              <CodeBlock lines={["sentry promo --lang en"]} />
            </div>
          </Reveal>

          <Reveal>
            <h2 id="training" className={heading}>
              sentry training
            </h2>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  Grava o vídeo de treinamento de um módulo a partir de um
                  roteiro declarativo em{" "}
                  <W>.sentry/training/MODULO.json</W>. O roteiro é dado,
                  nunca código: o <W>Sentry</W> o executa com o Playwright, cronometra
                  cada passo e desenha o vídeo com uma legenda por passo,
                  com o ffmpeg, sem agente e sem gastar tokens. O{" "}
                  <W>sentry check</W> valida todos os roteiros antes de você
                  gastar uma gravação.
                </>
              ) : (
                <>
                  Records a module's training video from a declarative script
                  at <W>.sentry/training/MODULE.json</W>. The script is
                  data, never code: <W>Sentry</W> runs it with Playwright, times every
                  step, and draws the video with one caption per step using
                  ffmpeg, with no agent and no tokens.{" "}
                  <W>sentry check</W> validates every script before you spend a
                  recording.
                </>
              )}
            </p>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  Quer o fluxo só por escrito, sem vídeo? O mesmo roteiro vira
                  uma seção do manual do usuário com <W>sentry manual</W>:
                  sem imagem, sem agente e sem gastar token. O manual é um PDF
                  só, com uma seção por módulo, e a seção é um Markdown em{" "}
                  <W>.sentry/manual/secoes/pt/MODULO.md</W> que o dev vai
                  atualizando: o <W>Sentry</W> só reescreve os passos, e a introdução,
                  os avisos e os cartões ficam como foram escritos. O nome, a
                  cor e a logo do app vêm do <W>.sentry/brand.md</W>. Com{" "}
                  <W>--photo</W>, cada passo leva a foto da tela, o que faltar
                  no arquivo é lido da página e o app precisa estar no ar. Sai em{" "}
                  <W>.sentry/manual/manual-IDIOMA.pdf</W>.
                </>
              ) : (
                <>
                  Want the flow in writing only, with no video? The same script
                  becomes a section of the user manual with{" "}
                  <W>sentry manual</W>: no images, no agent and no tokens
                  spent. The manual is a single PDF with one section per
                  module, and the section is a Markdown file in{" "}
                  <W>.sentry/manual/secoes/pt/MODULE.md</W> that the dev
                  keeps updating: <W>Sentry</W> only rewrites the steps, and the
                  introduction, notices and cards stay as written. The app's
                  name, color and logo come from <W>.sentry/brand.md</W>. With{" "}
                  <W>--photo</W>, each step gets a photo of the screen, whatever
                  the file lacks is read from the page and the app must be
                  running. Saved to{" "}
                  <W>.sentry/manual/manual-LANGUAGE.pdf</W>.
                </>
              )}
            </p>
            <div className="mb-4">
              <CodeBlock
                lines={[
                  t(
                    "sentry training pagamento",
                    "sentry training payment",
                  ),
                ]}
              />
            </div>
            <TerminalWindow
              title={t(
                "training/pagamento.json",
                "training/payment.json",
              )}
            >
              <p className={linha}>{"{"}</p>
              <p className={linha}>
                {"  "}
                {chave("base")}
                {': "http://localhost:5173",'}
              </p>
              <p className={linha}>
                {"  "}
                {chave("titulo")}
                {t(': "Cadastro de cliente",', ': "Customer registration",')}
              </p>
              <p className={linha}>
                {"  "}
                {chave("passos")}
                {": ["}
              </p>
              <p className={linha}>{"    {"}</p>
              <p className={linha}>
                {"      "}
                {chave("titulo")}
                {t(': "Abra o cadastro",', ': "Open the form",')}
              </p>
              <p className={linha}>
                {"      "}
                {chave("fala")}
                {t(
                  ': "Vamos cadastrar um novo cliente.",',
                  ': "Let us register a new customer.",',
                )}
              </p>
              <p className={linha}>
                {"      "}
                {chave("acao")}
                {": { "}
                {chave("ir")}
                {': "/clientes/novo" }'}
              </p>
              <p className={linha}>{"    },"}</p>
              <p className={linha}>{"    {"}</p>
              <p className={linha}>
                {"      "}
                {chave("titulo")}
                {t(': "Preencha o nome",', ': "Fill in the name",')}
              </p>
              <p className={linha}>
                {"      "}
                {chave("fala")}
                {t(
                  ': "O nome é o único campo obrigatório.",',
                  ': "The name is the only required field.",',
                )}
              </p>
              <p className={linha}>
                {"      "}
                {chave("acao")}
                {": { "}
                {chave("digitar")}
                {': "#nome", '}
                {chave("valor")}
                {': "Maria Souza" }'}
              </p>
              <p className={linha}>{"    }"}</p>
              <p className={linha}>{"  ]"}</p>
              <p className={linha}>{"}"}</p>
            </TerminalWindow>
            <p className="mt-4 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  Cada passo tem <W>titulo</W>, <W>fala</W> e uma <W>acao</W>.
                  A ação é uma só entre <W>ir</W> (abre um caminho),{" "}
                  <W>digitar</W> (escreve um <W>valor</W> num campo),{" "}
                  <W>clicar</W> e <W>apontar</W> (os dois recebem um seletor).
                </>
              ) : (
                <>
                  Each step has <W>titulo</W>, <W>fala</W> and an <W>acao</W>.
                  The action is exactly one of <W>ir</W> (opens a path),{" "}
                  <W>digitar</W> (types a <W>valor</W> into a field),{" "}
                  <W>clicar</W> and <W>apontar</W> (both take a selector).
                </>
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2 id="identidade" className={heading}>
              {t("Identidade, texto e slides", "Identity, text and slides")}
            </h2>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  Os vídeos, o manual e os slides seguem a identidade do app, que
                  mora em <W>.sentry/brand.md</W>: cores, fontes, logo, idioma e
                  o limite de palavras por frase. O <W>sentry init --app-url</W>{" "}
                  lê o app no ar e preenche só os tokens vazios, e o{" "}
                  <W>sentry check</W> valida o que está preenchido. O{" "}
                  <W>sentry slides</W> monta o esqueleto dos slides a partir do
                  mesmo roteiro; com <W>--render</W>, o agente monta o HTML com
                  as cores e as fontes do brand e o <W>Sentry</W> exporta o PDF. Os
                  prompts são templates em Markdown, que você sobrescreve com{" "}
                  <W>sentry prompts eject</W>.
                </>
              ) : (
                <>
                  The videos, the manual and the slides follow the app's
                  identity, which lives in <W>.sentry/brand.md</W>: colors,
                  fonts, logo, language and the word limit per sentence.{" "}
                  <W>sentry init --app-url</W> reads the running app and fills
                  only the empty tokens, and <W>sentry check</W> validates what
                  is filled. <W>sentry slides</W> builds the slide skeleton from
                  the same script; with <W>--render</W>, the agent builds the
                  HTML with the brand's colors and fonts and <W>Sentry</W> exports the
                  PDF. The prompts are Markdown templates, which you override
                  with <W>sentry prompts eject</W>.
                </>
              )}
            </p>
            <p className="mt-4 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  O texto também é padronizado: o <W>sentry check</W> avisa, sem
                  nunca reprovar, sobre enchimento ("robusto", "vale ressaltar",
                  "não é X, é Y"), sobre frases acima do limite e sobre mais de
                  uma ação por frase nas falas dos roteiros.
                </>
              ) : (
                <>
                  The text is standardized too: <W>sentry check</W> warns, and
                  never fails, about filler ("robusto", "vale ressaltar", "não é
                  X, é Y"), sentences above the limit and more than one action
                  per sentence in the scripts' lines.
                </>
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2 id="onde-ficam" className={heading}>
              {t("Onde ficam os arquivos", "Where the files live")}
            </h2>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  Os vídeos ficam em <W>.sentry/video/</W>, junto com o resto da
                  saída do brag (a pasta <W>composition/</W> e o texto de
                  divulgação). A pasta de trabalho do brag,{" "}
                  brag-output/, fica vazia, porque o <W>Sentry</W> leva o
                  conteúdo dela para lá. O <W>init</W> põe as duas no{" "}
                  <W>.gitignore</W>, então não vão para o Git por padrão.
                </>
              ) : (
                <>
                  The videos land in <W>.sentry/video/</W>, together with the
                  rest of brag's output (the <W>composition/</W> folder and the
                  share copy). Brag's working folder, brag-output/, ends
                  up empty, because <W>Sentry</W> moves its contents there.{" "}
                  <W>init</W> adds both to <W>.gitignore</W>, so they stay out
                  of Git by default.
                </>
              )}
            </p>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  Quem quiser versionar os vídeos escreve{" "}
                  <W>!.sentry/video/</W> no <W>.gitignore</W>, e o <W>init</W>{" "}
                  respeita essa escolha. O roteiro do <W>training</W> em{" "}
                  <W>.sentry/training/</W> também fica fora do Git por padrão, e
                  o mesmo vale para ele. O <W>sentry clear</W> não toca na pasta
                  de vídeos.
                </>
              ) : (
                <>
                  Whoever wants to version the videos writes{" "}
                  <W>!.sentry/video/</W> in <W>.gitignore</W>, and <W>init</W>{" "}
                  respects that choice. The <W>training</W> script in{" "}
                  <W>.sentry/training/</W> also stays out of Git by default, and
                  the same goes for it. <W>sentry clear</W> doesn't touch the
                  videos folder.
                </>
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2 id="alterar" className={heading}>
              {t("Como alterar um vídeo", "How to change a video")}
            </h2>
            <p className={paragraph}>
              {lang === "pt" ? (
                <>
                  Você não precisa rodar o comando de novo. Peça ao agente para
                  mudar o script até chegar no resultado que você quer: no{" "}
                  <W>promo</W>, o projeto do brag em <W>.sentry/video/</W>; no{" "}
                  <W>training</W>, o roteiro em{" "}
                  <W>.sentry/training/MODULO.json</W>.
                </>
              ) : (
                <>
                  You don't need to run the command again. Ask the agent to
                  change the script until you get the result you want: for{" "}
                  <W>promo</W>, the brag project in <W>.sentry/video/</W>; for{" "}
                  <W>training</W>, the script at{" "}
                  <W>.sentry/training/MODULE.json</W>.
                </>
              )}
            </p>
          </Reveal>

          <PageFooter
            prevLabel={t("O fluxo de trabalho", "The workflow")}
            onPrevClick={onPrevClick}
            nextLabel={t("Comandos e Habilidades", "Commands & Skills")}
            onNextClick={onNextClick}
            className="mt-14"
          />
        </div>

        <DocsSidebar
          sections={videosSectionsByLang[lang]}
          label={t("Nesta página", "On this page")}
        />
      </div>
    </div>
  );
}

const TrashIcon = () => <GlowTrashIcon width={18} height={18} />;

type Command = { icon: ReactNode; command: string; description: ReactNode };

/** Texto em destaque. Uma opção (`--skills-dir`) nunca quebra no meio. */
const W = ({ children }: { children: ReactNode }) => (
  <span className="text-[var(--text-h)]">
    {typeof children === "string"
      ? children.split(/((?<![\w-])--?[a-z][a-z-]*)/).map((parte, i) =>
          i % 2 === 1 ? (
            <span key={i} className="whitespace-nowrap">
              {parte}
            </span>
          ) : (
            parte
          ),
        )
      : children}
  </span>
);

const DESTAQUE =
  /(\bSentry\b|\.gitignore|\b[\w.-]+\.(?:md|toml|json|pdf|mp4|yml|txt)\b|(?<![\w-])--[a-z][a-z-]+|\bsentry (?:init|new|check|run|review|watch|status|context|report|history|clear|archive|promo|training|manual|prompts|slides|hook)\b)/g;

/** Texto que vem de uma string: põe em destaque o nome do Sentry, os arquivos, as flags e os comandos, como o `W`. */
const Hl = ({ children }: { children: ReactNode }) =>
  typeof children !== "string" ? (
    <>{children}</>
  ) : (
    <>
      {children.split(DESTAQUE).map((parte, i) => (i % 2 === 1 ? <W key={i}>{parte}</W> : parte))}
    </>
  );

/** As partes de uma assinatura: separa nos espaços, mas mantém inteiro o que está entre colchetes. */
function partesDaAssinatura(assinatura: string) {
  const partes: string[] = [];
  let atual = "";
  let abertos = 0;
  for (const letra of assinatura) {
    if (letra === "[") abertos += 1;
    if (letra === "]") abertos -= 1;
    if (letra === " " && abertos === 0) {
      partes.push(atual);
      atual = "";
    } else atual += letra;
  }
  return [...partes, atual].filter(Boolean);
}

const commandsRefByLang: Record<"pt" | "en", Command[]> = {
  pt: [
    {
      icon: <TerminalIcon />,
      command: "sentry init [--install] [--skills-dir PASTA] [--app-url URL]",
      description: (
        <>
          Prepara o repositório: <W>.sentry/</W>, <W>sentry.toml</W>,{" "}
          <W>.gitignore</W>, guia de agente e skills. Com <W>--install</W>,
          instala dependências ausentes. Com <W>--skills-dir</W> (repetível),
          escolhe a pasta da skill e a registra em <W>[init] skills_dirs</W>.
          Também cria <W>.sentry/brand.md</W>, a identidade do projeto, e o põe
          no <W>.gitignore</W>; com{" "}
          <W>--app-url</W>, lê o app no ar e preenche só os tokens vazios.
        </>
      ),
    },
    {
      icon: <ScanIcon />,
      command: 'sentry new NOME [--prompt "..."] [--json]',
      description: (
        <>
          Cria a pasta da spec com slug derivado do nome. Se o pedido mudar,
          repita com o mesmo nome e o pedido novo: o <W>PROMPT.md</W> ganha uma
          seção <W>Mudança de pedido</W>. <W>--json</W> emite template e
          vocabulário para o agente consumir.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      command: "sentry check [NOME|all]",
      description: (
        <>
          Valida <W>CASES.md</W>: estrutura, vocabulário e cobrança de classes
          de equivalência. all valida todas as specs juntas.
        </>
      ),
    },
    {
      icon: <RunIcon />,
      command: "sentry run [--spec NOME|all] [--run-tests]",
      description: (
        <>
          Executa a análise e guarda o resultado. Sem <W>--run-tests</W>{" "}
          nenhuma suíte roda e a cobertura é a da última execução completa,
          carimbada como tal. Com <W>--run-tests</W> a execução é completa.{" "}
          <W>--spec</W> escolhe quais casos conferir e não muda quais testes
          rodam: a suíte roda inteira. Sem <W>--spec</W>, usa a única spec do
          projeto; com mais de uma, pede para escolher; sem nenhuma, segue sem
          spec.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      command: "sentry review --task NOME [--spec NOME|NOME,NOME|all] [--base REF] [--no-tests]",
      description: (
        <>
          <W>check</W> + <W>run</W> + relatório num comando só, com testes por
          padrão. <W>--task</W> é obrigatória: dá o nome ao relatório, gravado em{" "}
          <W>.sentry/reports/latest-NOME.md</W>, que sobe no push. Sem ela,
          o review não roda e sugere o nome da branch. <W>--spec</W> aceita uma
          lista (<W>--spec NOME,NOME</W>). Para um relatório só com os casos da task,
          rode <W>--spec NOME --task NOME</W> e dê <W>git add</W>.
        </>
      ),
    },
    {
      icon: <ScanIcon />,
      command: "sentry watch",
      description: (
        <>
          Reavalia a cada salvamento, sem executar teste nem gastar token.
          Escala para a suíte completa quando o arquivo salvo é um teste.
        </>
      ),
    },
    {
      icon: <RunIcon />,
      command: "sentry context --json",
      description:
        "Emite as lacunas da última análise em JSON, para o agente de IA trabalhar só sobre o que falta.",
    },
    {
      icon: <HistoryIcon />,
      command: "sentry status [--json]",
      description: (
        <>
          Mede a aplicação inteira, não só o diff: todo arquivo tratado como
          alterado, sempre com a suíte completa e nunca do cache. Aponta
          arquivos com zero cobertura.
        </>
      ),
    },
    {
      icon: <ReportIcon />,
      command: "sentry report",
      description: (
        <>
          Exibe o relatório da última execução (o do review fica em{" "}
          <W>.sentry/reports/latest-NOME.md</W>). Ele abre com o
          veredito e o motivo; a matriz de casos fica no fim. Para cada teste
          que falha, diz se já falhava antes da mudança ou se ela o quebrou.
          Mudança sem nada a medir sai aprovada, com o motivo "nada a medir".
        </>
      ),
    },
    {
      icon: <HistoryIcon />,
      command: "sentry history",
      description:
        "Lista execuções e compara as duas últimas: cobertura, testes, achados novos, resolvidos e persistentes.",
    },
    {
      icon: <TrashIcon />,
      command: "sentry clear [--keep-last N] [--yes]",
      description: (
        <>
          Poda execuções e relatórios antigos. Sem <W>--yes</W> apenas mostra o
          que sairia. Nunca toca em <W>.sentry/specs/</W>.
        </>
      ),
    },
    {
      icon: <ArchiveIcon />,
      command:
        "sentry archive MODULO --version X.Y.Z [--specs NOME,NOME] [--image] [--video]",
      description: (
        <>
          Arquiva a mídia de um módulo em{" "}
          <W>.sentry/storage/MODULO-VERSAO/</W> com um{" "}
          <W>README.md</W> autossuficiente. Por specs, executa a suíte e2e do
          módulo e, aprovada, arquiva; recusa veredito reprovado. Por rota,
          fotografa cada rota com o Playwright, em desktop e celular. A
          composição é declarada uma vez, com <W>--specs</W>, na versão 1.0.0.
          Sem <W>--image</W>/<W>--video</W>, tudo que for produzido é arquivado;
          pedindo uma das duas, só aquele tipo entra, e <W>--video</W> também
          liga a gravação de vídeo do Playwright.
        </>
      ),
    },
    {
      icon: <RunIcon />,
      command: "sentry promo [--lang pt|en]",
      description: (
        <>
          Gera o vídeo promocional do projeto com a skill brag, em{" "}
          <W>.sentry/video/promo-IDIOMA.mp4</W>. Roda o agente, então
          gasta tokens, só quando você pede. Detalhes na aba Vídeos.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      command: "sentry training MODULO [--lang pt|en] [--agent]",
      description: (
        <>
          Grava o vídeo de treinamento de um módulo a partir do roteiro{" "}
          <W>.sentry/training/MODULO.json</W>, em{" "}
          <W>.sentry/video/training-MODULO-IDIOMA.mp4</W>. O{" "}
          <W>Sentry</W> desenha uma legenda por passo, sem agente e sem gastar tokens;
          com <W>--agent</W>, o brag monta o vídeo e gasta tokens, só quando você
          pede. Não certifica nada:
          só o veredito certifica. Detalhes na aba Vídeos.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      command: "sentry manual [MODULO] [--lang pt|en]",
      description: (
        <>
          Mantém o manual do usuário do projeto: um PDF só, em{" "}
          <W>.sentry/manual/manual-IDIOMA.pdf</W>, com uma seção por
          módulo. Com o módulo, cria a seção a partir do roteiro do{" "}
          <W>training</W> ou atualiza só os passos dela; sem ele, atualiza todas
          as seções e refaz o PDF. Por padrão é só texto: sem vídeo, sem agente e sem gastar token; com{" "}
          <W>--photo</W>, cada passo leva a foto da tela. Uma seção cita outra
          com <W>[texto](#modulo)</W>, que vira um link no PDF; se o módulo não
          existe, o comando para com erro. Detalhes na aba Vídeos.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      command: "sentry prompts eject TIPO",
      description: (
        <>
          Copia o template de prompt do <W>promo</W>, do <W>training</W> ou dos{" "}
          <W>slides</W> para{" "}
          <W>.sentry/prompts/</W>, onde você o edita. O <W>Sentry</W> usa o arquivo do
          projeto se ele existir e o do pacote se não. Nunca sobrescreve um
          arquivo que já existe, e o <W>sentry check</W> valida as variáveis
          dos templates do projeto.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      command: "sentry hook install|remove [--force] [--ci [github|azure]]",
      description: (
        <>
          Instala o hook de commit: um <W>pre-commit</W> que roda{" "}
          <W>sentry review --spec all --task NOME-DA-BRANCH</W> antes de cada commit e o bloqueia
          quando o veredito é reprovado ou inconclusivo. A ressalva deixa
          passar. Respeita <W>core.hooksPath</W>. Nunca apaga o hook de outra
          pessoa: sem <W>--force</W> o comando para e explica; com{" "}
          <W>--force</W> guarda o antigo em <W>pre-commit.antes-do-sentry</W>.
          O hook fica em <W>.git/hooks/pre-commit</W>, que o Git não versiona,
          e por isso não vai no clone. Sem nenhum <W>CASES.md</W>, roda sem <W>--spec</W>, para não bloquear
          por falta de spec. <W>--ci</W> cria também o modelo{" "}
          <W>.github/workflows/sentry.yml</W> (GitHub Actions) ou, com{" "}
          <W>--ci azure</W>, o <W>azure-pipelines.yml</W> (Azure Pipelines), que
          compara o pull request com a branch de destino e instala as dependências do projeto, sem
          sobrescrever. Esse arquivo é comum no projeto: faça commit dele, e
          ele roda depois do push, no serviço onde o repositório fica hospedado
          (GitHub Actions ou Azure Pipelines). Hook e CI rodam o mesmo{" "}
          <W>sentry review</W>, e a CI passa o nome da branch em <W>--task</W>. Com o
          review liberado, o hook adiciona o relatório da task ao commit, a menos que
          você já o tenha colocado no stage. <W>remove</W> apaga só o hook que é do <W>Sentry</W>.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      command: "sentry slides MODULO [--type ensino|promo] [--render] [--lang pt|en]",
      description: (
        <>
          Monta os slides de um módulo. Sem <W>--render</W> só monta o esqueleto
          em <W>.sentry/slides/MODULO.md</W>, a partir do mesmo roteiro
          do <W>training</W> e do <W>manual</W>: a capa, um slide por passo e o
          fechamento, sem agente e sem gastar token. Com <W>--render</W> o
          agente monta o HTML com a identidade do <W>brand.md</W> e o <W>Sentry</W>{" "}
          exporta o PDF, uma página por slide; isso gasta tokens, só quando você
          pede. Com <W>--type promo</W>, monta um deck de cinco partes (capa,
          problema, solução, prova e chamada) a partir de{" "}
          <W>.sentry/promo.md</W>. O <W>sentry check</W> valida o arquivo e
          exige as cores e as fontes do <W>brand.md</W>.
        </>
      ),
    },
  ],
  en: [
    {
      icon: <TerminalIcon />,
      command: "sentry init [--install] [--skills-dir DIR] [--app-url URL]",
      description: (
        <>
          Prepares the repository: <W>.sentry/</W>, <W>sentry.toml</W>,{" "}
          <W>.gitignore</W>, agent guide and skills. With <W>--install</W>,
          installs missing dependencies. With <W>--skills-dir</W> (repeatable),
          picks the skill folder and records it in <W>[init] skills_dirs</W>.
          It also creates <W>.sentry/brand.md</W>, the project's identity, and
          adds it to <W>.gitignore</W>; with{" "}
          <W>--app-url</W>, it reads the running app and fills only the empty
          tokens.
        </>
      ),
    },
    {
      icon: <ScanIcon />,
      command: 'sentry new NAME [--prompt "..."] [--json]',
      description: (
        <>
          Creates the spec folder with a slug derived from the name. If the
          request changes, repeat it with the same name and the new request:{" "}
          <W>PROMPT.md</W> gets a <W>Mudança de pedido</W> section.{" "}
          <W>--json</W> emits a template and vocabulary for the agent to
          consume.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      command: "sentry check [NAME|all]",
      description: (
        <>
          Validates <W>CASES.md</W>: structure, vocabulary and required
          equivalence classes. all validates every spec together.
        </>
      ),
    },
    {
      icon: <RunIcon />,
      command: "sentry run [--spec NAME|all] [--run-tests]",
      description: (
        <>
          Runs the analysis and saves the result. Without{" "}
          <W>--run-tests</W> no suite runs and the coverage is the one from the
          last complete run, stamped as such. With <W>--run-tests</W> the run is
          complete. <W>--spec</W> chooses which cases to check and does not
          change which tests run: the whole suite runs. Without{" "}
          <W>--spec</W>, it uses the project's only spec; with more than one,
          it asks you to choose; with none, it goes on without a spec.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      command: "sentry review --task NAME [--spec NAME|NAME,NAME|all] [--base REF] [--no-tests]",
      description: (
        <>
          <W>check</W> + <W>run</W> + report in one command, with tests on by
          default. <W>--task</W> is required: it names the report, written to{" "}
          <W>.sentry/reports/latest-NAME.md</W>, which goes up with the push.
          Without it the review does not run and suggests the branch name. <W>--spec</W>{" "}
          takes a list (<W>--spec NAME,NAME</W>). For a report with only the task's cases,
          run <W>--spec NAME --task NAME</W> and <W>git add</W> it.
        </>
      ),
    },
    {
      icon: <ScanIcon />,
      command: "sentry watch",
      description: (
        <>
          Re-evaluates on every save, without running tests or spending tokens.
          Escalates to the full suite when the saved file is a test.
        </>
      ),
    },
    {
      icon: <RunIcon />,
      command: "sentry context --json",
      description:
        "Emits the last run's gaps as JSON, for the AI agent to work only over what's missing.",
    },
    {
      icon: <HistoryIcon />,
      command: "sentry status [--json]",
      description: (
        <>
          Measures the whole application, not just the diff: every file treated
          as changed, always with the full suite and never from the cache.
          Points out files with zero coverage.
        </>
      ),
    },
    {
      icon: <ReportIcon />,
      command: "sentry report",
      description: (
        <>
          Shows the latest run's report (the review's is{" "}
          <W>.sentry/reports/latest-NAME.md</W>). It opens with the verdict and the reason; the case matrix comes
          last. For each failing test, it says whether it already failed before
          the change or the change broke it. A change with nothing to measure
          comes out approved, with the reason "nada a medir" (nothing to
          measure).
        </>
      ),
    },
    {
      icon: <HistoryIcon />,
      command: "sentry history",
      description:
        "Lists runs and compares the last two: coverage, tests, new, resolved and persistent findings.",
    },
    {
      icon: <TrashIcon />,
      command: "sentry clear [--keep-last N] [--yes]",
      description: (
        <>
          Prunes old runs and reports. Without <W>--yes</W> it only shows what
          would be removed. Never touches <W>.sentry/specs/</W>.
        </>
      ),
    },
    {
      icon: <ArchiveIcon />,
      command:
        "sentry archive MODULE --version X.Y.Z [--specs NAME,NAME] [--image] [--video]",
      description: (
        <>
          Archives a module's media under{" "}
          <W>.sentry/storage/MODULE-VERSION/</W> with a self-contained{" "}
          <W>README.md</W>. By specs, it runs the module's e2e suite and, once
          approved, archives; it refuses a rejected verdict. By route, it
          photographs each route with Playwright, on desktop and mobile. The
          composition is declared once, with <W>--specs</W>, on version 1.0.0.
          Without <W>--image</W>/<W>--video</W>, everything produced is
          archived; with either, only that media type is kept, and{" "}
          <W>--video</W> also turns on Playwright's video recording.
        </>
      ),
    },
    {
      icon: <RunIcon />,
      command: "sentry promo [--lang pt|en]",
      description: (
        <>
          Generates the project's promo video with the brag skill, at{" "}
          <W>.sentry/video/promo-LANGUAGE.mp4</W>. It runs the agent, so it
          spends tokens, only when you ask. Details in the Videos tab.
        </>
      ),
    },
    {
      icon: <FlowIcon />,
      command: "sentry training MODULE [--lang pt|en] [--agent]",
      description: (
        <>
          Records a module's training video from the script{" "}
          <W>.sentry/training/MODULE.json</W>, at{" "}
          <W>.sentry/video/training-MODULE-LANGUAGE.mp4</W>. <W>Sentry</W>{" "}
          draws one caption per step, with no agent and no tokens; with
          <W>--agent</W>, brag assembles the video and spends tokens, only when you
          ask. It certifies
          nothing: only the verdict certifies. Details in the Videos tab.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      command: "sentry manual [MODULE] [--lang pt|en]",
      description: (
        <>
          Keeps the project's user manual: a single PDF, at{" "}
          <W>.sentry/manual/manual-LANGUAGE.pdf</W>, with one section per
          module. With a module, it creates the section from the{" "}
          <W>training</W> script or updates only its steps; without one, it
          updates every section and rebuilds the PDF. Text only by default: no video, no agent and no
          tokens spent; with <W>--photo</W>, each step gets a photo of the
          screen. A section cites another with <W>[text](#module)</W>, which
          becomes a link in the PDF; if the module does not exist, the command
          stops with an error. Details in the Videos tab.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      command: "sentry prompts eject TYPE",
      description: (
        <>
          Copies the prompt template of <W>promo</W>, <W>training</W> or{" "}
          <W>slides</W> to{" "}
          <W>.sentry/prompts/</W>, where you edit it. <W>Sentry</W> uses the project's
          file when it exists and the packaged one when it does not. It never
          overwrites a file that already exists, and <W>sentry check</W>{" "}
          validates the variables of the project's templates.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      command: "sentry hook install|remove [--force] [--ci [github|azure]]",
      description: (
        <>
          Installs the commit hook: a <W>pre-commit</W> that runs{" "}
          <W>sentry review --spec all --task BRANCH-NAME</W> before every commit and blocks it
          when the verdict is rejected or inconclusive. A caveat lets it pass.
          It honors <W>core.hooksPath</W>. It never deletes someone else's
          hook: without <W>--force</W> the command stops and explains; with{" "}
          <W>--force</W> it keeps the old one as{" "}
          <W>pre-commit.antes-do-sentry</W>. The hook lives in{" "}
          <W>.git/hooks/pre-commit</W>, which Git doesn't version, so it
          doesn't ship in the clone. With no <W>CASES.md</W>, it runs without{" "}
          <W>--spec</W>, so it doesn't block for lack of a spec. <W>--ci</W>{" "}
          also creates the <W>.github/workflows/sentry.yml</W> template (GitHub
          Actions) or, with <W>--ci azure</W>, the{" "}
          <W>azure-pipelines.yml</W> (Azure Pipelines), which compares the pull
          request with the target branch and installs the project's
          dependencies, without overwriting. That file is an ordinary project
          file: commit it, and it runs after the push, on the service that
          hosts the repository (GitHub Actions or Azure Pipelines). Hook and CI run the same <W>sentry review</W>, and the CI
          passes the branch name in <W>--task</W>. With the review cleared, the hook adds the
          task's report to the commit, unless you already staged it. <W>remove</W> deletes
          only the hook that belongs to <W>Sentry</W>.
        </>
      ),
    },
    {
      icon: <PenIcon />,
      command: "sentry slides MODULE [--type ensino|promo] [--render] [--lang pt|en]",
      description: (
        <>
          Builds a module's slides. Without <W>--render</W> it only builds the
          skeleton at <W>.sentry/slides/MODULE.md</W>, from the same
          script as <W>training</W> and <W>manual</W>: the cover, one slide per
          step and the closing, with no agent and no tokens spent. With{" "}
          <W>--render</W> the agent builds the HTML with the identity in{" "}
          <W>brand.md</W> and <W>Sentry</W> exports the PDF, one page per slide; that
          spends tokens, only when you ask. With <W>--type promo</W>, it builds
          a five-part deck (cover, problem, solution, proof and call to
          action) from <W>.sentry/promo.md</W>. <W>sentry check</W> validates
          the file and requires the colors and fonts in <W>brand.md</W>.
        </>
      ),
    },
  ],
};

const exitCodesByLang = {
  pt: [
    { code: "0", label: "aprovado", tone: "text-[var(--accent)]" },
    {
      code: "1",
      label: "aprovado com ressalvas",
      tone: "text-[var(--text-h)]",
    },
    { code: "2", label: "reprovado", tone: "text-[#f87171]" },
    {
      code: "3",
      label: "inconclusivo ou erro de infraestrutura",
      tone: "text-[var(--text)]/60",
    },
  ],
  en: [
    { code: "0", label: "passed", tone: "text-[var(--accent)]" },
    { code: "1", label: "passed with warnings", tone: "text-[var(--text-h)]" },
    { code: "2", label: "failed", tone: "text-[#f87171]" },
    {
      code: "3",
      label: "inconclusive or infrastructure error",
      tone: "text-[var(--text)]/60",
    },
  ],
};

const commandsSectionsByLang = {
  pt: [
    { id: "referencia-de-comandos", label: "Referência de comandos" },
    { id: "codigos-de-saida", label: "Códigos de saída" },
    { id: "regras-deterministicas", label: "Regras determinísticas" },
    { id: "skill-sentry-cases", label: "Skill sentry-cases" },
  ],
  en: [
    { id: "referencia-de-comandos", label: "Command reference" },
    { id: "codigos-de-saida", label: "Exit codes" },
    { id: "regras-deterministicas", label: "Deterministic rules" },
    { id: "skill-sentry-cases", label: "sentry-cases skill" },
  ],
};

const deterministicRulesByLang = {
  pt: [
    {
      rule: "test-failing",
      severity: "crítica",
      tone: "text-[#f87171]",
      when: "a suíte tem teste falhando",
    },
    {
      rule: "case-spec-invalid",
      severity: "crítica",
      tone: "text-[#f87171]",
      when: (
        <>
          o <W>CASES.md</W> tem erro estrutural
        </>
      ),
    },
    {
      rule: "changed-code-uncovered",
      severity: "alta",
      tone: "text-[#fb923c]",
      when: "cobertura do código alterado é zero",
    },
    {
      rule: "scenario-without-test",
      severity: "crítica",
      tone: "text-[#f87171]",
      when: "caso declarado sem teste associado",
    },
    {
      rule: "scenario-test-not-run",
      severity: "crítica",
      tone: "text-[#f87171]",
      when: "o teste de um caso declarado não rodou ou foi pulado",
    },
    {
      rule: "test-passed-before",
      severity: "crítica",
      tone: "text-[#f87171]",
      when: "o teste de um caso novo ou alterado já passava com o código de antes da mudança (a base). O Sentry roda o teste contra a base; só falha de regra vale como prova, e falha de ambiente fica \"não verificado\"",
    },
    {
      rule: "error-path-without-test",
      severity: "alta",
      tone: "text-[#fb923c]",
      when: "raise/throw em linha alterada que nenhum teste executou",
    },
    {
      rule: "missing-equivalence-class",
      severity: "alta",
      tone: "text-[#fb923c]",
      when: "classe exigida pelo catálogo que nenhum caso cobre",
    },
    {
      rule: "coverage-below-threshold",
      severity: "alta",
      tone: "text-[#fb923c]",
      when: "cobertura do código alterado abaixo do limiar declarado",
    },
    {
      rule: "requirement-without-scenario",
      severity: "média",
      tone: "text-[#facc15]",
      when: "requisito sem cenário correspondente",
    },
    {
      rule: "orphan-scenario-marker",
      severity: "média",
      tone: "text-[#facc15]",
      when: "marcador de cenário sem caso correspondente",
    },
    {
      rule: "coverage-missing",
      severity: "média",
      tone: "text-[#facc15]",
      when: "não foi possível calcular a cobertura do código alterado",
    },
    {
      rule: "global-coverage-below-threshold",
      severity: "média",
      tone: "text-[#facc15]",
      when: "cobertura global abaixo do limiar declarado",
    },
  ],
  en: [
    {
      rule: "test-failing",
      severity: "critical",
      tone: "text-[#f87171]",
      when: "the suite has a failing test",
    },
    {
      rule: "case-spec-invalid",
      severity: "critical",
      tone: "text-[#f87171]",
      when: (
        <>
          <W>CASES.md</W> has a structural error
        </>
      ),
    },
    {
      rule: "changed-code-uncovered",
      severity: "high",
      tone: "text-[#fb923c]",
      when: "coverage of the changed code is zero",
    },
    {
      rule: "scenario-without-test",
      severity: "critical",
      tone: "text-[#f87171]",
      when: "declared case has no associated test",
    },
    {
      rule: "scenario-test-not-run",
      severity: "critical",
      tone: "text-[#f87171]",
      when: "the test of a declared case didn't run or was skipped",
    },
    {
      rule: "test-passed-before",
      severity: "critical",
      tone: "text-[#f87171]",
      when: "the test of a new or changed case already passed with the code from before the change (the base). Sentry runs the test against the base; only a rule failure counts as proof, and an environment failure stays \"não verificado\"",
    },
    {
      rule: "error-path-without-test",
      severity: "high",
      tone: "text-[#fb923c]",
      when: "raise/throw on a changed line that no test executed",
    },
    {
      rule: "missing-equivalence-class",
      severity: "high",
      tone: "text-[#fb923c]",
      when: "catalog-required class that no case covers",
    },
    {
      rule: "coverage-below-threshold",
      severity: "high",
      tone: "text-[#fb923c]",
      when: "changed code coverage below the declared threshold",
    },
    {
      rule: "requirement-without-scenario",
      severity: "medium",
      tone: "text-[#facc15]",
      when: "requirement without a matching scenario",
    },
    {
      rule: "orphan-scenario-marker",
      severity: "medium",
      tone: "text-[#facc15]",
      when: "scenario marker without a matching case",
    },
    {
      rule: "coverage-missing",
      severity: "medium",
      tone: "text-[#facc15]",
      when: "changed code coverage couldn't be calculated",
    },
    {
      rule: "global-coverage-below-threshold",
      severity: "medium",
      tone: "text-[#facc15]",
      when: "global coverage below the declared threshold",
    },
  ],
};

const ALL_COMMANDS = [
  "init",
  "new",
  "check",
  "run",
  "review",
  "watch",
  "status",
  "context",
  "report",
  "history",
  "archive",
  "promo",
  "training",
  "manual",
  "prompts",
  "slides",
  "hook",
  "clear",
];

function CommandsContent({
  onPrevClick,
  onNextClick,
}: {
  onPrevClick: () => void;
  onNextClick: () => void;
}) {
  const { lang, t } = useLanguage();
  const commandsRef = commandsRefByLang[lang];
  const exitCodes = exitCodesByLang[lang];
  const deterministicRules = deterministicRulesByLang[lang];

  return (
    <div className="mx-auto max-w-5xl px-6 pb-14 pt-6">
      <div className="flex flex-col gap-6 lg:flex-row lg:gap-12">
        <div className="min-w-0 flex-1">
          <Reveal>
            <h1 className="text-3xl font-semibold uppercase tracking-normal text-[var(--text-h)]">
              {t("Comandos e Habilidades", "Commands & Skills")}
            </h1>
            <TextMarquee
              height={120}
              speed={0.9}
              className="mt-6 justify-center"
              prefix={
                <span className="whitespace-nowrap font-mono text-xl text-[var(--text)]/40 sm:text-2xl">
                  <span className="text-[var(--accent)]">$</span> sentry
                </span>
              }
            >
              {ALL_COMMANDS.map((command) => (
                <p
                  key={command}
                  className="flex h-11 items-center font-mono text-xl text-[var(--text-h)] sm:text-2xl"
                >
                  {command}
                </p>
              ))}
            </TextMarquee>
            <p className="mt-6 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  Dezoito comandos, um ciclo só: declarar intenção, validar
                  estrutura, rodar com cobertura, revisar antes de commitar,
                  reler o veredito, comparar histórico e arquivar evidência
                  versionada. Cada um tem página própria abaixo, com sintaxe
                  completa e o que muda em cada flag.
                </>
              ) : (
                <>
                  Eighteen commands, one single cycle: declare intent, validate
                  structure, run with coverage, review before committing, read
                  back the verdict, compare history and archive versioned
                  evidence. Each one gets its own entry below, with full syntax
                  and what each flag changes.
                </>
              )}
            </p>
          </Reveal>

          <Reveal>
            <h2
              id="referencia-de-comandos"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Referência de comandos", "Command reference")}
            </h2>
            <div className="space-y-3">
              {commandsRef.map((item) => (
                <div
                  key={item.command}
                  className="glow-card rounded-xl border border-[var(--border)] bg-[var(--bg-alt)] p-5 transition-colors duration-200 hover:border-[var(--accent)]/40"
                >
                  <div className="flex items-start gap-3">
                    <div className="mt-0.5 text-[var(--accent)]">
                      {item.icon}
                    </div>
                    <div className="min-w-0">
                      {/* A linha só quebra entre uma parte e outra: nenhuma opção fica partida. */}
                      <code className="block text-sm leading-6 text-[var(--text-h)] sm:text-base">
                        {partesDaAssinatura(item.command).map((parte, i) => (
                          <Fragment key={`${parte}-${i}`}>
                            {i > 0 && " "}
                            <span data-cmd-part className="inline-block whitespace-nowrap">
                              {i === 0 && <span className="text-[var(--accent)]">$ </span>}
                              {parte}
                            </span>
                          </Fragment>
                        ))}
                      </code>
                      <p className="mt-1.5 text-left sm:text-justify text-base leading-relaxed text-[var(--text)]/70">
                        {item.description}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </Reveal>

          <Reveal>
            <h2
              id="sem-spec"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Sem spec", "Without a spec")}
            </h2>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              <Hl>{t(
                'Sem nenhum CASES.md, o Sentry não tem casos para conferir. Ele avisa "Nenhuma spec declarada: medindo só o que não depende dela" e mede os testes que falham (um teste falhando reprova o veredito), a cobertura do que você mudou, os caminhos de erro (raise, throw) que nenhum teste executou e a cobertura global.',
                'With no CASES.md, Sentry has no cases to check. It says "Nenhuma spec declarada: medindo só o que não depende dela" and measures the failing tests (a failing test rejects the verdict), the coverage of what you changed, the error paths (raise, throw) that no test ran, and the global coverage.',
              )}</Hl>
            </p>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              <Hl>{t(
                "A cobertura do que você mudou só vira achado quando é 0% ou quando o projeto declara um mínimo em [policy.thresholds]. Sem mínimo, a porcentagem aparece no relatório e a mudança passa. Ficam de fora os casos sem teste, o teste que não rodou, a prova de falha prévia e as classes de equivalência. Para conferir isso, crie uma spec com sentry new. Exemplo: você mudou 10 linhas e a suíte executou 7, então a cobertura da mudança é 70%: o número aparece no relatório e a mudança passa. Se uma das 10 linhas é um raise que nenhum teste executou, aparece um achado de severidade alta. Se um teste falhou, o veredito é reprovado.",
                "The coverage of what you changed only becomes a finding when it is 0% or when the project declares a minimum in [policy.thresholds]. With no minimum, the percentage shows in the report and the change passes. Cases without a test, a test that did not run, the prior-failure proof and the equivalence classes are left out. To check them, create a spec with sentry new. Example: you changed 10 lines and the suite ran 7 of them, so the coverage of the change is 70%: the number shows in the report and the change passes. If one of the 10 lines is a raise that no test ran, a high-severity finding appears. If a test failed, the verdict is rejected.",
              )}</Hl>
            </p>
            <h3 className="mt-8 text-lg font-semibold text-[var(--text-h)]">
              {t("Mudança sem nada a medir", "A change with nothing to measure")}
            </h3>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              <Hl>{t(
                'Quando a mudança não tem linha de código para medir (só comentário, só texto ou só configuração), o Sentry não cobra cobertura. Com os testes rodando e passando, o veredito é aprovado, com o motivo "nada a medir"; teste falhando reprova, como sempre, e um caso da spec sem teste continua sendo achado. Sem rodar os testes (run sem --run-tests, ou review --no-tests), o veredito é inconclusivo, porque sem cobertura lida não há como aprovar. Sem mudança nenhuma (diff vazio), também é inconclusivo, com o motivo "não há nenhuma mudança a analisar". Quem decide o que é linha de código a medir é a cobertura: lida, ela faz um .py só com comentário sair como "nada a medir". Sem ela, o Sentry usa a extensão do arquivo: .py, .js, .jsx, .ts, .tsx, .java, .kt, .kts, .cs, .go, .rs e .php contam como código; .md, .json e as demais, não.',
                'When the change has no line of code to measure (only a comment, only text or only configuration), Sentry does not ask for coverage. With the tests running and passing, the verdict is approved, with the reason "nada a medir" (nothing to measure); a failing test rejects, as always, and a spec case without a test is still a finding. Without running the tests (run without --run-tests, or review --no-tests), the verdict is inconclusive, because with no coverage read there is no way to approve. With no change at all (empty diff), it is also inconclusive, with the reason "não há nenhuma mudança a analisar" (there is no change to analyze). Coverage decides what counts as a line of code to measure: once read, it makes a .py file with only comments come out as "nada a medir". Without it, Sentry uses the file extension: .py, .js, .jsx, .ts, .tsx, .java, .kt, .kts, .cs, .go, .rs and .php count as code; .md, .json and the others do not.',
              )}</Hl>
            </p>
          </Reveal>

          <Reveal>
            <h2
              id="codigos-de-saida"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Códigos de saída", "Exit codes")}
            </h2>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {t(
                'Quatro estados distinguíveis, para separar "código mal testado" de "ambiente quebrado". Erro de infraestrutura nunca produz veredito aprovado.',
                'Four distinguishable states, to separate "poorly tested code" from "a broken environment". An infrastructure error never produces a passing verdict.',
              )}
            </p>
            <div className="overflow-hidden rounded-xl border border-[var(--border)] transition-transform duration-300 hover:-translate-y-1">
              {exitCodes.map((item, index) => (
                <div
                  key={item.code}
                  className={`flex items-center gap-4 bg-[var(--bg-alt)] px-5 py-3 ${
                    index < exitCodes.length - 1
                      ? "border-b border-[var(--border)]"
                      : ""
                  }`}
                >
                  <code
                    className={`w-6 shrink-0 text-base font-semibold ${item.tone}`}
                  >
                    {item.code}
                  </code>
                  <span className="text-base text-[var(--text)]/80">
                    {item.label}
                  </span>
                </div>
              ))}
            </div>
          </Reveal>

          <Reveal>
            <h2
              id="regras-deterministicas"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Regras determinísticas", "Deterministic rules")}
            </h2>
            <p className="mb-3 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {t(
                "Treze regras, com severidade configurável por projeto em [policy.severities].",
                "Thirteen rules, with severity configurable per project in [policy.severities].",
              )}
            </p>
            <div className="overflow-hidden rounded-xl border border-[var(--border)] transition-transform duration-300 hover:-translate-y-1">
              {deterministicRules.map((item, index) => (
                <div
                  key={item.rule}
                  className={`flex flex-col gap-1 bg-[var(--bg-alt)] px-5 py-3 sm:flex-row sm:items-center sm:gap-4 ${
                    index < deterministicRules.length - 1
                      ? "border-b border-[var(--border)]"
                      : ""
                  }`}
                >
                  <code className="text-base text-[var(--text-h)] sm:w-64 sm:shrink-0">
                    {item.rule}
                  </code>
                  <span
                    className={`text-xs font-semibold uppercase sm:w-16 sm:shrink-0 ${item.tone}`}
                  >
                    {item.severity}
                  </span>
                  <span className="text-base text-[var(--text)]/70">
                    <Hl>{item.when}</Hl>
                  </span>
                </div>
              ))}
            </div>
          </Reveal>

          <Reveal>
            <h2
              id="skill-sentry-cases"
              className="mt-14 text-xl font-semibold text-[var(--text-h)]"
            >
              {t("Skill sentry-cases", "sentry-cases skill")}
            </h2>
            {lang === "pt" ? (
              <p className="text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Gravada pelo <Cmd>sentry init</Cmd> na pasta de{" "}
                <span className="text-[var(--text-h)]">[init] skills_dirs</span>{" "}
                (padrão{" "}
                <span className="text-[var(--text-h)]">
                  .claude/skills/sentry-cases/SKILL.md
                </span>
                ); o agente que lê skills dessa pasta a carrega automaticamente.
                Para outro agente, declare a pasta dele. Recebe o pedido em
                texto livre, cria a spec, pergunta antes de escrever toda
                ambiguidade que mude um caso, preenche o{" "}
                <span className="text-[var(--text-h)]">CASES.md</span>, liga
                cada caso ao teste com{" "}
                <span className="text-[var(--text-h)]"># cenario:</span> e roda{" "}
                <Cmd>check</Cmd> até fechar limpo. Nunca escreve status. Para
                outros agentes, o mesmo fluxo vive em{" "}
                <span className="text-[var(--text-h)]">AGENT-SENTRY.md</span> na
                raiz do projeto.
              </p>
            ) : (
              <p className="text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
                Written by <Cmd>sentry init</Cmd> to the folder of{" "}
                <span className="text-[var(--text-h)]">[init] skills_dirs</span>{" "}
                (default{" "}
                <span className="text-[var(--text-h)]">
                  .claude/skills/sentry-cases/SKILL.md
                </span>
                ); an agent that reads skills from that folder loads it
                automatically. For another agent, declare its folder. It receives the free-text
                request, creates the spec, asks before writing anything
                ambiguous that would change a case, fills in{" "}
                <span className="text-[var(--text-h)]">CASES.md</span>, links
                each case to a test with{" "}
                <span className="text-[var(--text-h)]"># cenario:</span>, and
                runs <Cmd>check</Cmd> until it's clean. It never writes status.
                For other agents, the same flow lives in{" "}
                <span className="text-[var(--text-h)]">AGENT-SENTRY.md</span> at
                the project root.
              </p>
            )}
          </Reveal>

          <PageFooter
            prevLabel={t("Vídeos", "Videos")}
            onPrevClick={onPrevClick}
            nextLabel="Papers"
            onNextClick={onNextClick}
            className="mt-14"
          />
        </div>

        <DocsSidebar
          sections={commandsSectionsByLang[lang]}
          label={t("Nesta página", "On this page")}
        />
      </div>
    </div>
  );
}

const PaperIcon = () => <GlowDocIcon width={18} height={18} />;

const QuoteIcon = () => <GlowQuoteIcon width={14} height={14} />;

const TransformIcon = () => <GlowRepeatIcon width={14} height={14} />;

const GroundIcon = () => <GlowLayersIcon width={14} height={14} />;

type FlowStep = { icon: ReactNode; label: string };

type Paper = {
  id: string;
  eyebrow: string;
  title: string;
  authors: string;
  venue: string;
  summary: ReactNode;
  principle: string;
  flow: FlowStep[];
  grounds: ReactNode[];
  href?: string;
};

function FlowDiagram({ steps }: { steps: FlowStep[] }) {
  const seta = "shrink-0 text-[var(--accent)]";
  return (
    // No celular os passos descem numa coluna, com a seta embaixo; a partir de `sm`, correm lado a lado.
    <div data-flow className="flex flex-col items-center gap-2 sm:flex-row sm:flex-wrap sm:items-start sm:justify-center sm:gap-x-2 sm:gap-y-4">
      {steps.map((step, index) => (
        <div
          key={`${step.label}-${index}`}
          data-flow-step
          className="flex w-40 flex-col items-center text-center sm:w-24"
        >
          <div className="flex w-full items-center justify-center gap-2">
            <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-[var(--border)] bg-[var(--bg-alt)] text-[var(--accent)] [&>svg]:h-5 [&>svg]:w-5">
              {step.icon}
            </span>
            {index < steps.length - 1 && (
              <span data-flow-arrow className={`hidden sm:block ${seta}`}>
                <GlowArrowRightIcon width={20} height={20} />
              </span>
            )}
          </div>
          <p className="mt-2 w-full break-words text-xs leading-snug text-[var(--text-h)]">
            {step.label}
          </p>
          {index < steps.length - 1 && (
            <span data-flow-arrow className={`mt-2 rotate-90 sm:hidden ${seta}`}>
              <GlowArrowRightIcon width={20} height={20} />
            </span>
          )}
        </div>
      ))}
    </div>
  );
}

function SectionLabel({
  icon,
  children,
}: {
  icon: ReactNode;
  children: ReactNode;
}) {
  return (
    <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-[var(--text)]/50">
      <span className="text-[var(--accent)]">{icon}</span>
      {children}
    </p>
  );
}

function PrincipleQuote({ children }: { children: ReactNode }) {
  return (
    <blockquote className="relative mt-3 border-l-2 border-[var(--accent)] pl-4 text-left text-base italic leading-relaxed text-[var(--text)]/80">
      <span
        aria-hidden="true"
        className="mr-1 font-serif text-2xl not-italic leading-none text-[var(--accent)]"
      >
        “
      </span>
      {children}
    </blockquote>
  );
}

function GroundsList({ items }: { items: ReactNode[] }) {
  return (
    <ul className="mt-2 rounded-lg border border-[var(--border)] px-4 py-3 space-y-1.5">
      {items.map((item, index) => (
        <li
          key={index}
          className="flex items-start gap-2 text-base leading-relaxed text-[var(--text)]/70"
        >
          <span
            aria-hidden="true"
            className="mt-2 h-1 w-1 shrink-0 rounded-full bg-[var(--accent)]"
          />
          <span className="text-left sm:text-justify">{item}</span>
        </li>
      ))}
    </ul>
  );
}

const papersByLang: Record<"pt" | "en", Paper[]> = {
  pt: [
    {
      id: "test-impact-analysis",
      eyebrow: "Test Impact Analysis",
      title:
        "An approach for Test Impact Analysis on the Integration Level in Java programs",
      authors: "Muzammil Shahbaz — Thales Underwater Systems",
      venue: "arXiv:2211.07782",
      summary:
        "Seleciona testes de integração com base na análise de impacto das mudanças de código em runtime, reduzindo a suíte executada em CI/CD em até 50% em média e mais de 80% em alguns cenários.",
      principle: "Teste o que mudou, não o sistema inteiro.",
      flow: [
        { icon: <PaperIcon />, label: "Paper" },
        { icon: <ScanIcon />, label: "Test Impact Analysis" },
        { icon: <SlidersIcon />, label: "Cobertura da mudança" },
        { icon: <IssueIcon />, label: "changed-code-uncovered" },
        { icon: <ReportIcon />, label: "Veredito auditável" },
      ],
      grounds: [
        <>
          Análise do diff — delimita exatamente o que entrou em escopo na
          execução
        </>,
        <>
          <W>changed-code-uncovered</W> — dispara quando o diff altera código
          sem teste que o exercite
        </>,
        <>
          <W>coverage-below-threshold</W> — compara a cobertura da mudança com o
          mínimo do <W>policy.thresholds</W>
        </>,
        <>
          <W>changed_coverage</W> — limiar configurável em [policy.thresholds]
          no <W>sentry.toml</W>
        </>,
        <>
          Cobertura da mudança — mede o código alterado, não o repositório
          inteiro
        </>,
      ],
      href: "https://arxiv.org/pdf/2211.07782",
    },
    {
      id: "risk-based-testing",
      eyebrow: "Risk-Based Testing",
      title: "A Taxonomy of Risk-Based Testing",
      authors: "Michael Felderer, Ina Schieferdecker",
      venue: "STTT · arXiv:1912.11519",
      summary:
        "Taxonomia para categorizar abordagens de teste orientadas a risco, cobrindo motivadores, avaliação e processos de teste guiados por risco.",
      principle: "A severidade deve refletir o risco, não apenas a falha.",
      flow: [
        { icon: <PaperIcon />, label: "Paper" },
        { icon: <ScanIcon />, label: "Risk-Based Testing" },
        { icon: <IssueIcon />, label: "Avaliação do risco" },
        { icon: <SlidersIcon />, label: "policy.severities" },
        { icon: <ReportIcon />, label: "Priorização dos achados" },
      ],
      grounds: [
        <>
          <W>policy.severities</W> — sobrescreve a severidade de qualquer regra,
          achado a achado
        </>,
        <>
          Regras críticas e de alta severidade — bloqueiam o veredito antes das
          demais
        </>,
        <>
          Priorização dos achados — ordena o relatório pelo risco, não pela
          ordem de execução
        </>,
        <>
          Classes de equivalência — cobrem os cenários que concentram maior
          risco
        </>,
        <>
          Veredito baseado em evidências — cada severidade carrega a
          justificativa que a gerou
        </>,
      ],
      href: "https://arxiv.org/pdf/1912.11519",
    },
    {
      id: "shift-left",
      eyebrow: "Shift Left",
      title: "What is Shift-Left Testing?",
      authors: "Rahul Awati — TechTarget",
      venue: "TechTarget · 2023",
      summary:
        "Define shift-left testing como a prática de mover atividades de qualidade para estágios mais iniciais do ciclo de desenvolvimento, reduzindo custos e tempo de correção.",
      principle: "A intenção do teste deve existir antes da implementação.",
      flow: [
        { icon: <PenIcon />, label: "Pedido" },
        { icon: <TerminalIcon />, label: "CASES.md" },
        { icon: <FlowIcon />, label: "Implementação" },
        { icon: <RunIcon />, label: "Teste associado" },
        { icon: <ReportIcon />, label: "Veredito" },
      ],
      grounds: [
        <>
          <W>CASES.md</W> — declara a intenção antes de qualquer linha de código
          ser escrita
        </>,
        <>
          <W>PROMPT.md</W> — preserva o pedido original como fonte da verdade
        </>,
        <>
          <Cmd>sentry check</Cmd> — valida vocabulário e estrutura antes de
          rodar qualquer teste
        </>,
        <>
          Fluxo orientado à mudança — liga caso a teste antes do merge, não
          depois
        </>,
        <>
          Relatório versionado — o veredito aparece no diff da PR, antes da
          revisão humana
        </>,
      ],
      href: "https://www.techtarget.com/searchitoperations/definition/shift-left-testing",
    },
    {
      id: "test-pyramid",
      eyebrow: "Test Pyramid",
      title: "Test Pyramid Engineering Guidance",
      authors: "UK Home Office — Engineering Standards",
      venue: "Home Office Engineering Guidance and Standards",
      summary:
        "Guia prático para a aplicação da pirâmide de testes: maior volume de testes unitários, menos testes de integração e uma camada ainda menor de testes end-to-end.",
      principle:
        "Cada nível da pirâmide produz um tipo diferente de evidência.",
      flow: [
        { icon: <RunIcon />, label: "Testes unitários" },
        { icon: <FlowIcon />, label: "Testes de integração" },
        { icon: <SlidersIcon />, label: "Cobertura" },
        { icon: <ReportIcon />, label: "Evidências" },
        { icon: <HistoryIcon />, label: "Veredito" },
      ],
      grounds: [
        <>
          Cinco dimensões de cobertura — requisitos, integrações, erros,
          segurança e interface
        </>,
        <>
          Testes de integração — camada intermediária cobrando contratos e
          persistência
        </>,
        <>
          <W>changed-code-uncovered</W> — cobra teste unitário no código
          alterado, a base da pirâmide
        </>,
        <>
          Camada frontend via Playwright — evidência de execução e2e, nunca
          cobertura de linha
        </>,
        <>
          Evidências por camada — cada nível da pirâmide sustenta um tipo
          diferente de prova
        </>,
      ],
      href: "https://engineering.homeoffice.gov.uk/standards/test-pyramid/",
    },
    {
      id: "requirements-traceability",
      eyebrow: "Requirements Traceability",
      title: "An Analysis of the Requirements Traceability Problem",
      authors: "Orlena Gotel, Anthony Finkelstein",
      venue: "IEEE ICRE 1994",
      summary:
        "Define e categoriza o problema de rastreabilidade de requisitos, distinguindo rastreabilidade pré-especificação (por que o requisito existe) de pós-especificação (onde ele foi verificado) — a maioria dos problemas vem da primeira, não da segunda.",
      principle:
        "Todo requisito precisa apontar para onde foi verificado, não só para onde foi implementado.",
      flow: [
        { icon: <PenIcon />, label: "Requisito" },
        { icon: <TerminalIcon />, label: "CASES.md" },
        { icon: <ScanIcon />, label: "Marcador # cenario:" },
        { icon: <RunIcon />, label: "Teste real" },
        { icon: <ReportIcon />, label: "Rastreabilidade auditável" },
      ],
      grounds: [
        <>
          <W>requirement-without-scenario</W> — dispara quando um requisito do
          prompt não vira nenhum caso
        </>,
        <>
          <W>scenario-without-test</W> — dispara quando um caso do CASES.md não
          tem teste associado
        </>,
        <>
          <W>scenario-test-not-run</W> — dispara quando o teste do caso não
          rodou ou foi pulado
        </>,
        <>
          <W>test-passed-before</W> — dispara quando o teste de um caso novo ou
          alterado já passava com o código de antes da mudança (a base). O{" "}
          <W>Sentry</W> volta o código para a base, mantém o teste novo e roda: falha
          de regra (esperava 10, recebeu 6) vale como prova; falha de ambiente
          (biblioteca ausente, app fora do ar, projeto que não compila) fica
          "não verificado". Funciona com pytest, Django (manage.py test),
          Vitest, Jest, Playwright e JUnit 4 e 5 (Maven e Gradle). Em
          refatoração, declare <W>Comportamento: preservado</W> no caso
        </>,
        <>
          <W>orphan-scenario-marker</W> — dispara quando o marcador aponta pra
          um caso que não existe
        </>,
        <>
          Marcador <W># cenario:</W> — liga o teste ao nome exato do caso, não a
          uma convenção de arquivo
        </>,
        <>
          Rastreabilidade multi-stack — o mesmo marcador funciona em qualquer
          linguagem com comentário
        </>,
      ],
      href: "http://csis.pace.edu/~ogotel/research/GOTEL93%20An%20Analysis%20of%20the%20Requirements%20Traceability%20Problem.pdf",
    },
    {
      id: "flaky-tests",
      eyebrow: "Flaky Tests",
      title: "An Empirical Analysis of Flaky Tests",
      authors: "Qingzhou Luo, Farah Hariri, Lamyaa Eloussi, Darko Marinov",
      venue: "ACM FSE 2014",
      summary:
        "Estudo empírico de 201 commits que corrigiram testes instáveis (flaky) em 51 projetos open source, catalogando as causas mais comuns de um teste passar ou falhar sem nenhuma mudança de código.",
      principle:
        "Um veredito só é confiável se o mesmo commit sempre produzir o mesmo resultado.",
      flow: [
        { icon: <BranchIcon />, label: "Commit" },
        { icon: <RunIcon />, label: "Execução da suíte" },
        { icon: <IssueIcon />, label: "Zero chamada de IA" },
        { icon: <ReportIcon />, label: "Veredito determinístico" },
        { icon: <HistoryIcon />, label: "Histórico comparável" },
      ],
      grounds: [
        <>
          Zero chamada de IA no veredito — nenhum modelo é invocado para chegar a
          ele, então não há fonte de variação do lado do <W>Sentry</W>
        </>,
        <>
          <W>test-failing</W> — reprova por teste que falhou de verdade, nunca
          por variação entre rodadas
        </>,
        <>
          Suíte declarada em <W>[tests]</W>/<W>[e2e]</W> — o comando executado é
          sempre o mesmo, commit a commit
        </>,
        <>
          Cache por hash — reaproveita a última execução completa quando as
          entradas não mudaram, sem medir de novo
        </>,
        <>
          Histórico auditável — duas execuções do mesmo commit são comparáveis
          porque o resultado não varia
        </>,
      ],
      href: "https://mir.cs.illinois.edu/lamyaa/publications/fse14.pdf",
    },
    {
      id: "regression-test-selection",
      eyebrow: "Regression Test Selection",
      title: "Analyzing Regression Test Selection Techniques",
      authors: "Gregg Rothermel, Mary Jean Harrold",
      venue: "IEEE Transactions on Software Engineering, 1996",
      summary:
        "Compara técnicas de seleção de testes de regressão por segurança, precisão e custo: decidir quais testes re-executar depois de uma mudança, em vez de rodar a suíte inteira sempre.",
      principle: "Nem toda mudança justifica rodar a suíte inteira de novo.",
      flow: [
        { icon: <PenIcon />, label: "Arquivo salvo" },
        { icon: <ScanIcon />, label: "sentry watch" },
        { icon: <SlidersIcon />, label: "Modo instantâneo" },
        { icon: <RunIcon />, label: "Escalada pra suíte" },
        { icon: <ReportIcon />, label: "Veredito atualizado" },
      ],
      grounds: [
        <>
          <Cmd>sentry watch</Cmd> — reavalia ao salvar, e só escala pra suíte
          completa quando o arquivo salvo é um teste
        </>,
        <>
          Modo instantâneo — sem mudança na suíte declarada, não há por que
          medir de novo
        </>,
        <>
          Cache por hash — reusa a última execução completa quando as entradas
          não mudaram
        </>,
        <>
          Análise de impacto — decide o que está em escopo sem precisar re-rodar
          tudo
        </>,
        <>Modo completo — sempre chamado antes do veredito valer para o CI</>,
      ],
      href: "https://doi.org/10.1109/32.536955",
    },
  ],
  en: [
    {
      id: "test-impact-analysis",
      eyebrow: "Test Impact Analysis",
      title:
        "An approach for Test Impact Analysis on the Integration Level in Java programs",
      authors: "Muzammil Shahbaz — Thales Underwater Systems",
      venue: "arXiv:2211.07782",
      summary:
        "Selects integration tests based on runtime analysis of code-change impact, cutting the suite executed in CI/CD by up to 50% on average, over 80% in some scenarios.",
      principle: "Test what changed, not the entire system.",
      flow: [
        { icon: <PaperIcon />, label: "Paper" },
        { icon: <ScanIcon />, label: "Test Impact Analysis" },
        { icon: <SlidersIcon />, label: "Changed-code coverage" },
        { icon: <IssueIcon />, label: "changed-code-uncovered" },
        { icon: <ReportIcon />, label: "Auditable verdict" },
      ],
      grounds: [
        <>Diff analysis — pins down exactly what's in scope for the run</>,
        <>
          <W>changed-code-uncovered</W> — fires when the diff touches code with
          no test exercising it
        </>,
        <>
          <W>coverage-below-threshold</W> — compares changed-code coverage
          against <W>policy.thresholds</W>' minimum
        </>,
        <>
          <W>changed_coverage</W> — configurable threshold in
          [policy.thresholds] in <W>sentry.toml</W>
        </>,
        <>
          Changed-code coverage — measures the changed code, not the whole
          repository
        </>,
      ],
      href: "https://arxiv.org/pdf/2211.07782",
    },
    {
      id: "risk-based-testing",
      eyebrow: "Risk-Based Testing",
      title: "A Taxonomy of Risk-Based Testing",
      authors: "Michael Felderer, Ina Schieferdecker",
      venue: "STTT · arXiv:1912.11519",
      summary:
        "A taxonomy for categorizing risk-based testing approaches, covering risk drivers, risk assessment and the risk-based test process.",
      principle: "Severity should reflect risk, not just the failure.",
      flow: [
        { icon: <PaperIcon />, label: "Paper" },
        { icon: <ScanIcon />, label: "Risk-Based Testing" },
        { icon: <IssueIcon />, label: "Risk assessment" },
        { icon: <SlidersIcon />, label: "policy.severities" },
        { icon: <ReportIcon />, label: "Finding prioritization" },
      ],
      grounds: [
        <>
          <W>policy.severities</W> — overrides the severity of any rule, finding
          by finding
        </>,
        <>
          Critical and high-severity rules — block the verdict ahead of the rest
        </>,
        <>
          Finding prioritization — orders the report by risk, not by execution
          order
        </>,
        <>
          Equivalence classes — cover the scenarios that concentrate the most
          risk
        </>,
        <>
          Evidence-based verdict — every severity carries the justification
          behind it
        </>,
      ],
      href: "https://arxiv.org/pdf/1912.11519",
    },
    {
      id: "shift-left",
      eyebrow: "Shift Left",
      title: "What is Shift-Left Testing?",
      authors: "Rahul Awati — TechTarget",
      venue: "TechTarget · 2023",
      summary:
        "Defines shift-left testing as moving quality activities to earlier stages of the development cycle, cutting cost and fix time.",
      principle: "Test intent must exist before implementation.",
      flow: [
        { icon: <PenIcon />, label: "Request" },
        { icon: <TerminalIcon />, label: "CASES.md" },
        { icon: <FlowIcon />, label: "Implementation" },
        { icon: <RunIcon />, label: "Associated test" },
        { icon: <ReportIcon />, label: "Verdict" },
      ],
      grounds: [
        <>
          <W>CASES.md</W> — declares intent before a single line of code is
          written
        </>,
        <>
          <W>PROMPT.md</W> — preserves the original request as the source of
          truth
        </>,
        <>
          <Cmd>sentry check</Cmd> — validates vocabulary and structure before
          running any test
        </>,
        <>
          Change-oriented flow — links case to test before the merge, not after
        </>,
        <>
          Versioned report — the verdict shows up in the PR diff, ahead of human
          review
        </>,
      ],
      href: "https://www.techtarget.com/searchitoperations/definition/shift-left-testing",
    },
    {
      id: "test-pyramid",
      eyebrow: "Test Pyramid",
      title: "Test Pyramid Engineering Guidance",
      authors: "UK Home Office — Engineering Standards",
      venue: "Home Office Engineering Guidance and Standards",
      summary:
        "Practical guidance on applying the test pyramid: more unit tests, fewer integration tests, and an even thinner layer of end-to-end tests.",
      principle:
        "Each level of the pyramid produces a different kind of evidence.",
      flow: [
        { icon: <RunIcon />, label: "Unit tests" },
        { icon: <FlowIcon />, label: "Integration tests" },
        { icon: <SlidersIcon />, label: "Coverage" },
        { icon: <ReportIcon />, label: "Evidence" },
        { icon: <HistoryIcon />, label: "Verdict" },
      ],
      grounds: [
        <>
          Five coverage dimensions — requirements, integrations, errors,
          security and interface
        </>,
        <>
          Integration tests — the middle layer, covering contracts and
          persistence
        </>,
        <>
          <W>changed-code-uncovered</W> — requires a unit test on changed code,
          the base of the pyramid
        </>,
        <>
          Frontend layer via Playwright — e2e execution evidence, never line
          coverage
        </>,
        <>
          Evidence per layer — each level of the pyramid supports a different
          kind of proof
        </>,
      ],
      href: "https://engineering.homeoffice.gov.uk/standards/test-pyramid/",
    },
    {
      id: "requirements-traceability",
      eyebrow: "Requirements Traceability",
      title: "An Analysis of the Requirements Traceability Problem",
      authors: "Orlena Gotel, Anthony Finkelstein",
      venue: "IEEE ICRE 1994",
      summary:
        "Defines and categorizes the requirements traceability problem, distinguishing pre-requirements-specification traceability (why the requirement exists) from post-specification traceability (where it was verified) — most traceability problems come from the former, not the latter.",
      principle:
        "Every requirement must point to where it was verified, not just where it was implemented.",
      flow: [
        { icon: <PenIcon />, label: "Requirement" },
        { icon: <TerminalIcon />, label: "CASES.md" },
        { icon: <ScanIcon />, label: "# cenario: marker" },
        { icon: <RunIcon />, label: "Real test" },
        { icon: <ReportIcon />, label: "Auditable traceability" },
      ],
      grounds: [
        <>
          <W>requirement-without-scenario</W> — fires when a requirement from
          the prompt never becomes a case
        </>,
        <>
          <W>scenario-without-test</W> — fires when a case in CASES.md has no
          associated test
        </>,
        <>
          <W>scenario-test-not-run</W> — fires when the case's test didn't run
          or was skipped
        </>,
        <>
          <W>test-passed-before</W> — fires when the test of a new or changed
          case already passed with the code from before the change (the base).{" "}
          <W>Sentry</W> returns the code to the base, keeps the new test and runs it:
          a rule failure (expected 10, got 6) counts as proof; an environment
          failure (missing library, app down, a project that doesn't compile)
          stays "não verificado". Works with pytest, Django (manage.py test),
          Vitest, Jest, Playwright and JUnit 4 and 5 (Maven and Gradle). In a
          refactor, declare <W>Comportamento: preservado</W> in the case
        </>,
        <>
          <W>orphan-scenario-marker</W> — fires when the marker points to a case
          that doesn't exist
        </>,
        <>
          The <W># cenario:</W> marker — links the test to the case's exact
          name, not a file naming convention
        </>,
        <>
          Multi-stack traceability — the same marker works in any language that
          supports comments
        </>,
      ],
      href: "http://csis.pace.edu/~ogotel/research/GOTEL93%20An%20Analysis%20of%20the%20Requirements%20Traceability%20Problem.pdf",
    },
    {
      id: "flaky-tests",
      eyebrow: "Flaky Tests",
      title: "An Empirical Analysis of Flaky Tests",
      authors: "Qingzhou Luo, Farah Hariri, Lamyaa Eloussi, Darko Marinov",
      venue: "ACM FSE 2014",
      summary:
        "Empirical study of 201 commits that fixed flaky tests across 51 open-source projects, cataloging the most common causes of a test passing or failing with no code change at all.",
      principle:
        "A verdict is only trustworthy if the same commit always produces the same result.",
      flow: [
        { icon: <BranchIcon />, label: "Commit" },
        { icon: <RunIcon />, label: "Suite run" },
        { icon: <IssueIcon />, label: "Zero AI calls" },
        { icon: <ReportIcon />, label: "Deterministic verdict" },
        { icon: <HistoryIcon />, label: "Comparable history" },
      ],
      grounds: [
        <>
          Zero AI calls in the verdict — no model is invoked to reach it, so there's
          no source of variation on <W>Sentry</W>'s side
        </>,
        <>
          <W>test-failing</W> — fails on a test that actually failed, never on
          variance between runs
        </>,
        <>
          Suite declared in <W>[tests]</W>/<W>[e2e]</W> — the command executed
          is always the same, commit to commit
        </>,
        <>
          Hash-based cache — reuses the last full run when the inputs haven't
          changed, instead of measuring again
        </>,
        <>
          Auditable history — two runs of the same commit are comparable because
          the result doesn't vary
        </>,
      ],
      href: "https://mir.cs.illinois.edu/lamyaa/publications/fse14.pdf",
    },
    {
      id: "regression-test-selection",
      eyebrow: "Regression Test Selection",
      title: "Analyzing Regression Test Selection Techniques",
      authors: "Gregg Rothermel, Mary Jean Harrold",
      venue: "IEEE Transactions on Software Engineering, 1996",
      summary:
        "Compares regression test selection techniques by safety, precision and cost: deciding which tests to re-run after a change instead of always running the whole suite.",
      principle: "Not every change justifies running the whole suite again.",
      flow: [
        { icon: <PenIcon />, label: "File saved" },
        { icon: <ScanIcon />, label: "sentry watch" },
        { icon: <SlidersIcon />, label: "Instant mode" },
        { icon: <RunIcon />, label: "Escalates to the suite" },
        { icon: <ReportIcon />, label: "Updated verdict" },
      ],
      grounds: [
        <>
          <Cmd>sentry watch</Cmd> — re-evaluates on save, and only escalates to
          the full suite when the saved file is a test
        </>,
        <>
          Instant mode — with no change to the declared suite, there's nothing
          new to measure
        </>,
        <>
          Hash-based cache — reuses the last full run when the inputs haven't
          changed
        </>,
        <>
          Impact analysis — decides what's in scope without having to re-run
          everything
        </>,
        <>
          Complete mode — always the one called before the verdict counts for CI
        </>,
      ],
      href: "https://doi.org/10.1109/32.536955",
    },
  ],
};

function PapersContent({ onPrevClick }: { onPrevClick: () => void }) {
  const { lang, t } = useLanguage();
  const papers = papersByLang[lang];
  const sections = useMemo(
    () => papers.map((paper) => ({ id: paper.id, label: paper.eyebrow })),
    [papers],
  );

  return (
    <div className="mx-auto max-w-5xl px-6 pb-14 pt-6">
      <div className="flex flex-col gap-6 lg:flex-row lg:gap-12">
        <div className="min-w-0 flex-1">
          <Reveal>
            <h1 className="text-3xl font-semibold uppercase tracking-normal text-[var(--text-h)]">
              Papers
            </h1>
            <p className="mt-6 text-left sm:text-justify text-lg leading-relaxed text-[var(--text)]/80">
              {lang === "pt" ? (
                <>
                  As regras do{" "}
                  <span className="text-[var(--text-h)]">Sentry</span> não foram
                  definidas arbitrariamente. Cada mecanismo da ferramenta
                  (análise de impacto, cobertura da mudança, severidade, classes
                  de equivalência e veredito auditável) está apoiado em práticas
                  estabelecidas da engenharia de qualidade de software. Leituras
                  para quem quer entender o raciocínio por trás das regras, não
                  apenas como utilizá-las.
                </>
              ) : (
                <>
                  <span className="text-[var(--text-h)]">Sentry</span>'s rules
                  weren't defined arbitrarily. Every mechanism in the tool
                  (impact analysis, changed-code coverage, severity, equivalence
                  classes and the auditable verdict) is grounded in established
                  software quality engineering practice. Reading for anyone who
                  wants to understand the reasoning behind the rules, not just
                  how to use them.
                </>
              )}
            </p>
          </Reveal>

          {papers.map((paper) => {
            const cardContent = (
              <>
                <div className="flex items-start justify-between gap-3 text-[var(--accent)]">
                  <PaperIcon />
                  {paper.href && <ExternalIcon />}
                </div>
                <h3 className="mt-3 text-lg font-semibold text-[var(--accent)]">
                  {paper.title}
                </h3>
                <p className="mt-2 text-base text-white">
                  {paper.authors} ·{" "}
                  <span className="text-[var(--accent)]">{paper.venue}</span>
                </p>
                <div className="mb-4 mt-4 h-px w-6 bg-[var(--border)]" />
                <p className="text-left sm:text-justify text-base leading-relaxed text-[var(--text)]/70">
                  {paper.summary}
                </p>

                <div className="mt-4">
                  <SectionLabel icon={<QuoteIcon />}>
                    {t("Princípio", "Principle")}
                  </SectionLabel>
                </div>
                <PrincipleQuote>{paper.principle}</PrincipleQuote>

                <div className="mt-5">
                  <SectionLabel icon={<TransformIcon />}>
                    {t(
                      "Como isso se transforma no Sentry",
                      "How this becomes Sentry",
                    )}
                  </SectionLabel>
                </div>
                <div className="mt-5">
                  <FlowDiagram steps={paper.flow} />
                </div>

                <div className="mt-5">
                  <SectionLabel icon={<GroundIcon />}>
                    {t("Fundamenta", "Grounds")}
                  </SectionLabel>
                </div>
                <GroundsList items={paper.grounds} />
              </>
            );

            return (
              <Reveal key={paper.id} className="mt-8">
                {paper.href ? (
                  <a
                    id={paper.id}
                    href={paper.href}
                    target="_blank"
                    rel="noreferrer"
                    className="glow-card group block scroll-mt-24 cursor-pointer rounded-xl border border-[var(--border)] bg-[var(--bg-alt)] px-6 py-5 transition-colors duration-200 hover:border-[var(--accent)]/40"
                  >
                    {cardContent}
                  </a>
                ) : (
                  <div
                    id={paper.id}
                    className="glow-card scroll-mt-24 rounded-xl border border-[var(--border)] bg-[var(--bg-alt)] px-6 py-5 transition-colors duration-200 hover:border-[var(--accent)]/40"
                  >
                    {cardContent}
                  </div>
                )}
              </Reveal>
            );
          })}

          <PageFooter
            prevLabel={t("Comandos e Habilidades", "Commands & Skills")}
            onPrevClick={onPrevClick}
            className="mt-14"
          />
        </div>

        <DocsSidebar
          sections={sections}
          label={t("Nesta página", "On this page")}
        />
      </div>
    </div>
  );
}

function DocsBackLink() {
  const { t } = useLanguage();

  return (
    <Link
      to="/"
      data-docs-voltar
      className="group absolute left-6 top-0 z-10 inline-flex h-11 min-w-11 cursor-pointer items-center gap-2 rounded-md text-sm text-[var(--text)] transition-colors duration-200 hover:text-[var(--accent)] active:scale-95 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)] lg:left-[max(1.5rem,calc((100%-64rem)/2+1.5rem))]"
    >
      <GlowArrowLeftIcon className="h-[22px] w-[22px] transition-transform duration-300 group-hover:-translate-x-1" />
      <span className="max-[420px]:sr-only">{t("Voltar", "Back")}</span>
    </Link>
  );
}

export function DocsPage() {
  const { lang, t } = useLanguage();
  const [searchParams, setSearchParams] = useSearchParams();
  const tabIds = useMemo(() => tabs.map((tab) => tab.id), []);
  const requestedTab = searchParams.get("tab");
  const activeTab =
    requestedTab && tabIds.includes(requestedTab) ? requestedTab : tabs[0].id;
  const [tabsMenuOpen, setTabsMenuOpen] = useState(false);

  function goToTab(id: string) {
    setTabsMenuOpen(false);
    setSearchParams((params) => {
      const next = new URLSearchParams(params);
      next.set("tab", id);
      return next;
    });
    window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
  }

  return (
    <div className="min-h-screen bg-[var(--bg)]">
      <div className="relative border-b border-[var(--border)]">
        <DocsBackLink />
        <DocsTabs
          tabs={tabs.map((tab) => ({ id: tab.id, label: tab[lang] }))}
          activeTab={activeTab}
          onSelect={goToTab}
          label={t("Seções da documentação", "Documentation sections")}
        />

        <div className="lg:hidden">
          <button
            type="button"
            aria-label={t("Abrir menu das seções", "Open sections menu")}
            aria-expanded={tabsMenuOpen}
            aria-controls="docs-tabs-menu"
            onClick={() => setTabsMenuOpen((value) => !value)}
            className="flex w-full cursor-pointer items-center justify-center gap-2 px-6 py-3 text-sm text-[var(--text-h)]"
          >
            <span>{tabs.find((tab) => tab.id === activeTab)?.[lang]}</span>
            <GlowChevronDownIcon
              width={16}
              height={16}
              className={`shrink-0 text-[var(--accent)] transition-transform duration-200 ${tabsMenuOpen ? "rotate-180" : ""}`}
            />
          </button>
          <AnimatePresence initial={false}>
            {tabsMenuOpen && (
            <motion.div
              key="docs-tabs-menu"
              variants={menuPanel}
              initial="hidden"
              animate="show"
              exit="hidden"
              className="overflow-hidden"
            >
            <ul id="docs-tabs-menu" className="border-t border-[var(--border)] px-6 py-2 text-sm">
              {tabs.map((tab) => (
                <motion.li key={tab.id} variants={menuItem}>
                  <button
                    type="button"
                    onClick={() => goToTab(tab.id)}
                    className={`w-full cursor-pointer py-2.5 text-left transition-colors duration-200 ${
                      activeTab === tab.id
                        ? "text-[var(--accent)]"
                        : "text-[var(--text)]/60 hover:text-[var(--accent)]"
                    }`}
                  >
                    <span className="flex items-center gap-2.5">
                      {docsTabIcons[tab.id]}
                      {tab[lang]}
                    </span>
                  </button>
                </motion.li>
              ))}
            </ul>
            </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>

      {activeTab === "start" && (
        <>
          <section data-docs-hero className="relative mx-auto max-w-5xl overflow-hidden px-6 pt-20 pb-4">
            <div className="relative flex flex-col items-center text-center">
              <h1
                className="max-w-2xl text-4xl font-semibold uppercase leading-tight tracking-normal sm:text-5xl"
                key={`${lang}-docs-h1`}
              >
                <span className="sr-only">
                  {t(
                    "Bem-vindo à documentação do Sentry",
                    "Welcome to the Sentry docs",
                  )}
                </span>
                <span
                  aria-hidden="true"
                  className="pointer-events-none select-none"
                >
                  <BlurReveal as="span" className="block">
                    {t("Bem-vindo à documentação", "Welcome to the")}
                  </BlurReveal>
                  <BlurReveal as="span" className="block" delay={0.15}>
                    {t("do Sentry", "Sentry docs")}
                  </BlurReveal>
                </span>
              </h1>
              <p className="mt-4 w-full text-base leading-relaxed text-[var(--text-muted)]">
                {t(
                  "Instale a CLI, escreva a spec com seu agente de IA e rode o ciclo intenção → veredito direto do terminal. Quando quiser, peça também o vídeo do projeto ou o treinamento de um módulo.",
                  "Install the CLI, write the spec with your AI agent, and run the intent → verdict cycle straight from the terminal. When you want, also ask for the project video or a module's training video.",
                )}
              </p>

              <div className="mt-10 w-full max-w-lg text-left">
                <TerminalWindow lines={heroLines[lang]} />
              </div>
            </div>
          </section>
          <GetStartedContent onNextClick={() => goToTab("setup")} />
        </>
      )}

      {activeTab === "setup" && (
        <SetupContent
          onPrevClick={() => goToTab("start")}
          onNextClick={() => goToTab("workflow")}
        />
      )}

      {activeTab === "workflow" && (
        <WorkflowContent
          onPrevClick={() => goToTab("setup")}
          onNextClick={() => goToTab("videos")}
        />
      )}

      {activeTab === "videos" && (
        <VideosContent
          onPrevClick={() => goToTab("workflow")}
          onNextClick={() => goToTab("commands")}
        />
      )}

      {activeTab === "commands" && (
        <CommandsContent
          onPrevClick={() => goToTab("videos")}
          onNextClick={() => goToTab("papers")}
        />
      )}

      {activeTab === "papers" && (
        <PapersContent onPrevClick={() => goToTab("commands")} />
      )}
    </div>
  );
}
