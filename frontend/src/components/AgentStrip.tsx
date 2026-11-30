import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { SiClaude, SiCursor, SiDeepseek, SiGithubcopilot, SiGooglegemini, SiOpencode, SiQwen, SiWindsurf } from "react-icons/si";
import { VscOpenai } from "react-icons/vsc";
import antigravity from "@lobehub/icons-static-svg/icons/antigravity.svg";
import kimi from "@lobehub/icons-static-svg/icons/kimi.svg";
import { useLanguage } from "../i18n/LanguageContext";

/** Logo que o react-icons não tem: o SVG vira máscara, e a cor continua sendo a do texto (o hover funciona igual). */
function maskIcon(url: string) {
  const mask = `url("${url}") center / contain no-repeat`;
  return function MaskIcon({ className }: { className?: string }) {
    return <span aria-hidden="true" className={`block bg-current ${className}`} style={{ mask, WebkitMask: mask }} />;
  };
}

// A CLI não depende do agente: o AGENT-SENTRY.md é markdown puro. Aqui ficam os mais conhecidos.
const AGENTS = [
  { id: "claude", name: "Claude", Icon: SiClaude },
  { id: "codex", name: "Codex", Icon: VscOpenai },
  { id: "gemini", name: "Gemini", Icon: SiGooglegemini },
  { id: "antigravity", name: "Antigravity", Icon: maskIcon(antigravity) },
  { id: "copilot", name: "GitHub Copilot", Icon: SiGithubcopilot },
  { id: "cursor", name: "Cursor", Icon: SiCursor },
  { id: "windsurf", name: "Windsurf", Icon: SiWindsurf },
  { id: "kimi", name: "Kimi", Icon: maskIcon(kimi) },
  { id: "qwen", name: "Qwen", Icon: SiQwen },
  { id: "deepseek", name: "DeepSeek", Icon: SiDeepseek },
  { id: "opencode", name: "opencode", Icon: SiOpencode },
];

/** Faixa "Funciona com": passar o mouse (ou focar pelo teclado) num logo troca a frase pelo nome do agente. */
export function AgentStrip() {
  const { t } = useLanguage();
  const [activeId, setActiveId] = useState<string | null>(null);
  const fallback = t("seu agente de IA", "your AI agent");
  const label = AGENTS.find((a) => a.id === activeId)?.name ?? fallback;

  return (
    <section data-agent-strip aria-label={t("Agentes de IA", "AI agents")} className="px-6">
      <div className="mx-auto flex w-full max-w-6xl flex-col items-center gap-6 py-8 sm:py-12">
        <div className="text-center">
          <p className="text-sm font-medium tracking-tight text-[var(--text-muted)] sm:text-base">{t("Funciona com", "Works with")}</p>
          {/* A frase invisível reserva a largura: a troca de nome não empurra os logos. */}
          <div className="relative">
            <p aria-hidden="true" className="invisible min-w-[16rem] whitespace-nowrap text-2xl font-bold leading-tight tracking-tight lg:text-3xl">
              {fallback}
            </p>
            <div className="absolute inset-0 overflow-hidden">
              <AnimatePresence mode="wait" initial={false}>
                <motion.p
                  key={label}
                  data-agent-name
                  initial={{ y: 16, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  exit={{ y: -16, opacity: 0 }}
                  transition={{ duration: 0.16, ease: [0.25, 0.46, 0.45, 0.94] }}
                  className="whitespace-nowrap text-2xl font-bold leading-tight tracking-tight text-[var(--text-h)] lg:text-3xl"
                >
                  {label}
                </motion.p>
              </AnimatePresence>
            </div>
          </div>
        </div>

        <ul className="flex flex-wrap items-center justify-center gap-2">
          {AGENTS.map(({ id, name, Icon }) => (
            <li key={id}>
              <button
                type="button"
                aria-label={name}
                onMouseEnter={() => setActiveId(id)}
                onMouseLeave={() => setActiveId(null)}
                onFocus={() => setActiveId(id)}
                onBlur={() => setActiveId(null)}
                // O mesmo hover do GitHub no header: só a cor do ícone muda.
                className="flex h-11 w-11 cursor-pointer items-center justify-center rounded-full text-[var(--text)] transition-colors hover:text-[var(--accent)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]"
              >
                <Icon aria-hidden="true" className="h-7 w-7" />
              </button>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
