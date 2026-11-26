import type { HTMLAttributes, ReactNode } from "react";

type TerminalFrameProps = Omit<HTMLAttributes<HTMLDivElement>, "title"> & {
  title?: string;
  /** O que fica no canto direito da barra, como o botão de copiar. */
  action?: ReactNode;
};

/**
 * A moldura de todos os terminais do site: barra com três bolinhas coloridas, o nome ao lado delas, e o conteúdo num painel
 * mais escuro, encaixado por dentro. Sobe um pouco no hover.
 */
export function TerminalFrame({ title = "../.sentry/", action, className = "", children, ...rest }: TerminalFrameProps) {
  return (
    <div
      data-terminal
      className={`w-full rounded-xl border border-white/10 bg-[#1f1f21] p-[5px] shadow-[0_0_24px_-8px_rgba(0,0,0,0.6)] transition-transform duration-300 hover:-translate-y-1 ${className}`}
      {...rest}
    >
      {/* O nome vem logo depois das bolinhas; o botão, quando há, vai para o canto direito. */}
      <div className="flex items-center px-2 pb-2 pt-1">
        <div aria-hidden="true" className="flex gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-[#ff5f56]" />
          <span className="h-2.5 w-2.5 rounded-full bg-[#ffbd2e]" />
          <span className="h-2.5 w-2.5 rounded-full bg-[#27c93f]" />
        </div>
        <span data-terminal-title className="ml-3 min-w-0 truncate font-mono text-xs text-white">
          {title}
        </span>
        <div className="ml-auto flex pl-3">{action}</div>
      </div>
      <div className="overflow-hidden rounded-lg bg-[#121214]">{children}</div>
    </div>
  );
}
