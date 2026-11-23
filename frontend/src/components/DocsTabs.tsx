import type { ReactNode } from "react";
import {
  GlowCommandsIcon,
  GlowPapersIcon,
  GlowSetupIcon,
  GlowStartIcon,
  GlowVideoIcon,
  GlowWorkflowIcon,
} from "./ui/glow-icons";

/** O ícone de cada aba (Glow Icons). */
export const docsTabIcons: Record<string, ReactNode> = {
  start: <GlowStartIcon className="h-[22px] w-[22px]" />,
  setup: <GlowSetupIcon className="h-[22px] w-[22px]" />,
  workflow: <GlowWorkflowIcon className="h-[22px] w-[22px]" />,
  videos: <GlowVideoIcon className="h-[22px] w-[22px]" />,
  commands: <GlowCommandsIcon className="h-[22px] w-[22px]" />,
  papers: <GlowPapersIcon className="h-[22px] w-[22px]" />,
};

type Tab = { id: string; label: string };

function DocsTab({ tab, active, onSelect }: { tab: Tab; active: boolean; onSelect: () => void }) {
  return (
    <div className="relative">
      <button
        type="button"
        aria-current={active ? "page" : undefined}
        onClick={onSelect}
        className={`flex h-11 cursor-pointer items-center gap-2 px-3 text-sm leading-none whitespace-nowrap transition-colors duration-200 active:scale-95 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)] rounded-md ${
          active ? "text-[var(--accent)]" : "text-[var(--text)] hover:text-[var(--accent)]"
        }`}
      >
        {docsTabIcons[tab.id]}
        <span>{tab.label}</span>
      </button>
      <span
        aria-hidden="true"
        className={`pointer-events-none absolute inset-x-3 -bottom-px h-[2px] origin-left rounded-full bg-[var(--accent)] transition-transform duration-300 ease-out ${
          active ? "scale-x-100" : "scale-x-0"
        }`}
      />
    </div>
  );
}

/** As abas da documentação no formato do dock do header: ícone + texto, verde no hover. */
export function DocsTabs({ tabs, activeTab, onSelect, label }: { tabs: Tab[]; activeTab: string; onSelect: (id: string) => void; label: string }) {
  return (
    <nav aria-label={label} className="hidden flex-wrap items-center justify-center gap-x-1 px-6 lg:flex lg:pt-11">
      {tabs.map((tab) => (
        <DocsTab key={tab.id} tab={tab} active={activeTab === tab.id} onSelect={() => onSelect(tab.id)} />
      ))}
    </nav>
  );
}
