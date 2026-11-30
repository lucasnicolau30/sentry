import { GlowCheckIcon, GlowCopyIcon } from "./ui/glow-icons";
import { useEffect, useState } from "react";

const COMMAND = "pip install sentry-test";

function useTypewriter(
  text: string,
  {
    typeSpeed = 55,
    deleteSpeed = 30,
    pauseAfterType = 1600,
    pauseAfterDelete = 400,
  } = {}
) {
  const [length, setLength] = useState(0);
  const [phase, setPhase] = useState<"typing" | "pausing" | "deleting">("typing");

  useEffect(() => {
    if (phase === "typing") {
      if (length < text.length) {
        const id = setTimeout(() => setLength((l) => l + 1), typeSpeed);
        return () => clearTimeout(id);
      }
      const id = setTimeout(() => setPhase("pausing"), pauseAfterType);
      return () => clearTimeout(id);
    }

    if (phase === "pausing") {
      const id = setTimeout(() => setPhase("deleting"), pauseAfterDelete);
      return () => clearTimeout(id);
    }

    // deleting
    if (length > 0) {
      const id = setTimeout(() => setLength((l) => l - 1), deleteSpeed);
      return () => clearTimeout(id);
    }
    const id = setTimeout(() => setPhase("typing"), pauseAfterDelete);
    return () => clearTimeout(id);
  }, [phase, length, text, typeSpeed, deleteSpeed, pauseAfterType, pauseAfterDelete]);

  return { output: text.slice(0, length), idle: phase === "pausing" };
}

const CopyIcon = () => <GlowCopyIcon width={17} height={17} />;

const CheckIcon = () => <GlowCheckIcon width={16} height={16} />;

export function InstallCommand() {
  const [copied, setCopied] = useState(false);
  const { output, idle } = useTypewriter(COMMAND);

  async function handleCopy() {
    await navigator.clipboard.writeText(COMMAND);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  return (
    <div data-install className="flex w-fit max-w-full items-center gap-4 rounded-2xl border border-[var(--border)] bg-[var(--bg-alt)] px-4 py-3 shadow-[0_0_16px_-6px_rgba(255,255,255,0.08)] xl:px-5 xl:py-3.5">
      <code className="grid whitespace-nowrap font-mono text-base text-[var(--accent)] lg:text-sm xl:text-lg">
        {/* O comando inteiro, invisível, guarda a largura: a caixa e o que está em volta não se mexem durante a digitação. */}
        <span aria-hidden="true" className="invisible col-start-1 row-start-1 pr-1">$ {COMMAND}</span>
        <span aria-hidden="true" className="col-start-1 row-start-1 flex items-baseline">
          <span>$ {output}</span>
          <span
            className={`ml-0.5 inline-block h-[1em] w-[2px] shrink-0 self-center bg-[var(--accent)] ${
              idle ? "animate-caret-blink" : "opacity-100"
            }`}
          />
        </span>
        <span className="sr-only">$ {COMMAND}</span>
      </code>
      <button
        type="button"
        onClick={handleCopy}
        aria-label="Copiar comando"
        className="-my-3 -mx-3 flex h-11 w-11 shrink-0 cursor-pointer items-center justify-center text-[var(--accent)] transition-colors hover:text-[var(--text-h)]"
      >
        {copied ? <CheckIcon /> : <CopyIcon />}
      </button>
    </div>
  );
}
