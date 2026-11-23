import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Package } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { useLanguage } from "../i18n/LanguageContext";
import { useShake } from "../lib/useShake";
import { menuItem, menuPanel } from "../lib/menuMotion";
import ghost from "../assets/sentry-logo.png";

const GlobeIcon = () => (
  <svg
    width="23"
    height="23"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.8"
    strokeLinecap="round"
    strokeLinejoin="round"
    aria-hidden="true"
    className="-translate-y-[2px]"
  >
    <circle cx="12" cy="12" r="9" />
    <path d="M3 12h18M12 3a14 14 0 010 18M12 3a14 14 0 000 18" />
  </svg>
);

const DocsIcon = () => (
  <svg
    width="23"
    height="23"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.8"
    strokeLinecap="round"
    strokeLinejoin="round"
    aria-hidden="true"
    className="-translate-y-[2px]"
  >
    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z" />
    <path d="M14 2v6h6" />
    <path d="M9 13h6M9 17h6" />
  </svg>
);

function DockLanguageButton() {
  const { lang, toggle } = useLanguage();
  const current = lang === "pt" ? "PT" : "EN";
  const { controls, shake } = useShake();

  return (
    <motion.button
      type="button"
      onClick={() => {
        toggle();
        shake();
      }}
      animate={controls}
      aria-label="Toggle language"
      className="group flex h-11 items-center px-3.5 text-base leading-none text-[var(--text)] transition-colors duration-200 hover:text-[var(--accent)] active:scale-95 cursor-pointer"
    >
      <span className="relative flex items-center gap-2">
        <GlobeIcon />
        <span className="leading-none">{current}</span>
      </span>
    </motion.button>
  );
}

function DockGithubLink() {
  const { controls, shake } = useShake();

  return (
    <motion.a
      href="https://github.com/lucasnicolau30/sentry"
      target="_blank"
      rel="noreferrer"
      onClick={shake}
      animate={controls}
      aria-label="GitHub"
      className="flex h-11 w-11 items-center justify-center rounded-full text-[var(--text)] transition-colors hover:text-[var(--accent)] cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]"
    >
      <svg
        stroke="currentColor"
        fill="none"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
        viewBox="0 0 24 24"
        className="h-[28px] w-[28px] -translate-y-[2px]"
      >
        <path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22" />
      </svg>
    </motion.a>
  );
}

function DockPypiLink() {
  const { controls, shake } = useShake();

  return (
    <motion.a
      href="https://pypi.org/project/sentry-test/#description"
      target="_blank"
      rel="noreferrer"
      onClick={shake}
      animate={controls}
      aria-label="PyPI"
      className="flex h-11 w-11 items-center justify-center rounded-full text-[var(--text)] transition-colors hover:text-[var(--accent)] cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]"
    >
      <Package aria-hidden="true" className="h-[28px] w-[28px] -translate-y-[2px]" strokeWidth={1.8} />
    </motion.a>
  );
}

function DockDocsLink() {
  const { controls, shake } = useShake();

  return (
    <motion.div animate={controls}>
      <Link
        to="/docs"
        onClick={shake}
        className="group flex h-11 items-center px-3.5 text-base leading-none text-[var(--text)] transition-colors duration-200 hover:text-[var(--accent)] active:scale-95 cursor-pointer"
      >
        <span className="relative flex items-center gap-2">
          <DocsIcon />
          <span className="leading-none">DOCS</span>
          </span>
      </Link>
    </motion.div>
  );
}

function DesktopNavDock() {
  const location = useLocation();
  const isDocs = location.pathname.startsWith("/docs");

  const items = isDocs
    ? [
        { key: "lang", node: <DockLanguageButton /> },
        { key: "github", node: <DockGithubLink /> },
        { key: "pypi", node: <DockPypiLink /> },
      ]
    : [
        { key: "lang", node: <DockLanguageButton /> },
        { key: "github", node: <DockGithubLink /> },
        { key: "pypi", node: <DockPypiLink /> },
        { key: "docs", node: <DockDocsLink /> },
      ];

  return (
    <div className="flex items-center gap-1">
      {items.map((item) => (
        <motion.div key={item.key} variants={menuItem} className="flex items-center gap-1">
          {item.node}
        </motion.div>
      ))}
    </div>
  );
}

/** Logo: o fantasminha. Ao passar o mouse (no grupo da logo), ele inclina e cresce um pouco. O nome desliza para a direita (ver wordmark). */
function SentryMark() {
  return (
    <img
      src={ghost}
      alt=""
      aria-hidden="true"
      className="h-9 w-9 shrink-0 rounded-[22%] object-cover transition-transform duration-300 ease-out group-hover:-rotate-6 group-hover:scale-110 motion-reduce:transition-none motion-reduce:group-hover:transform-none sm:h-[46px] sm:w-[46px]"
    />
  );
}

export function Nav() {
  const [open, setOpen] = useState(false);
  const location = useLocation();
  const isHome = location.pathname === "/";

  useEffect(() => {
    setOpen(false);
  }, [location.pathname]);

  return (
    <header className="bg-[var(--bg)]">
      <div className={`mx-auto flex ${isHome ? "max-w-6xl" : "max-w-5xl"} items-center justify-between gap-3 px-6 py-4`}>
        {isHome ? (
          <div className="group flex min-w-0 shrink items-center gap-2 sm:gap-2.5">
            <SentryMark />
            <span className="font-sans text-[25px] font-extrabold leading-none tracking-[-0.045em] text-[var(--text-h)] transition-transform duration-500 ease-out group-hover:translate-x-2 motion-reduce:transition-none motion-reduce:group-hover:translate-x-0 sm:text-[34px]">SENTRY</span>
          </div>
        ) : (
          <Link to="/" className="group flex min-w-0 shrink items-center gap-2 sm:gap-2.5">
            <SentryMark />
            <span className="font-sans text-[25px] font-extrabold leading-none tracking-[-0.045em] text-[var(--text-h)] transition-transform duration-500 ease-out group-hover:translate-x-2 motion-reduce:transition-none motion-reduce:group-hover:translate-x-0 sm:text-[34px]">SENTRY</span>
          </Link>
        )}

        <nav className="hidden text-sm text-[var(--text)] sm:flex">
          <DesktopNavDock />
        </nav>

        <button
          className="flex h-11 w-11 shrink-0 flex-col items-center justify-center gap-1.5 sm:hidden"
          aria-label="Abrir menu"
          aria-expanded={open}
          onClick={() => setOpen((value) => !value)}
        >
          <span className={`block h-[2px] w-6 bg-[var(--text-h)] transition-transform ${open ? "translate-y-[7px] rotate-45" : ""}`} />
          <span className={`block h-[2px] w-6 bg-[var(--text-h)] transition-opacity ${open ? "opacity-0" : ""}`} />
          <span className={`block h-[2px] w-6 bg-[var(--text-h)] transition-transform ${open ? "-translate-y-[7px] -rotate-45" : ""}`} />
        </button>
      </div>

      <AnimatePresence initial={false}>
        {open && (
          <motion.div
            key="mobile-menu"
            variants={menuPanel}
            initial="hidden"
            animate="show"
            exit="hidden"
            className="overflow-hidden sm:hidden"
          >
            <nav className="flex items-center justify-center border-t border-[var(--border)] px-6 py-4 text-sm text-[var(--text)]">
              <DesktopNavDock />
            </nav>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}
