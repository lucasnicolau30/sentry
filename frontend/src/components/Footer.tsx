import { useLayoutEffect, useRef, useState, type AnchorHTMLAttributes, type ReactNode } from "react";
import { Link, useLocation, type LinkProps } from "react-router-dom";
import { Package } from "lucide-react";
import { motion } from "motion/react";
import { useLanguage } from "../i18n/LanguageContext";
import { useShake } from "../lib/useShake";
import logo from "../assets/sentry-logo.png";

const footerLinkClassName =
  "group relative inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center text-[var(--text)] transition-colors duration-200 hover:text-[var(--accent)] active:scale-95";

function GithubIcon() {
  return (
    <svg
      aria-hidden="true"
      className="h-6 w-6"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22" />
    </svg>
  );
}
function FooterRouteLink({ children, ...props }: { children: ReactNode } & LinkProps) {
  return (
    <Link className={footerLinkClassName} {...props}>
      {children}
    </Link>
  );
}

function FooterExternalLink({ children, ...props }: { children: ReactNode } & AnchorHTMLAttributes<HTMLAnchorElement>) {
  return (
    <a className={footerLinkClassName} {...props}>
      {children}
    </a>
  );
}

export function Footer() {
  const { t } = useLanguage();
  const location = useLocation();
  const isDocs = location.pathname.startsWith("/docs");
  const githubShake = useShake();
  const pypiShake = useShake();

  // Efeito cortina: o conteúdo da página sobe e revela o footer, que fica parado embaixo da tela. O espaçador reserva a
  // altura do footer no fim da página; o footer em si é `fixed`. Se ele for mais alto que a janela (telas muito baixas),
  // volta a ser um footer comum, senão o topo dele nunca apareceria.
  const ref = useRef<HTMLElement>(null);
  const [height, setHeight] = useState(0);
  const [viewport, setViewport] = useState(() => (typeof window === "undefined" ? 0 : window.innerHeight));
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    const measure = () => {
      setHeight(el.offsetHeight);
      setViewport(window.innerHeight);
    };
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(el);
    window.addEventListener("resize", measure);
    return () => {
      observer.disconnect();
      window.removeEventListener("resize", measure);
    };
  }, []);
  const reveal = height > 0 && height <= viewport;

  function scrollToTop() {
    window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
  }

  return (
    <>
    {reveal && <div aria-hidden="true" style={{ height }} />}
    <footer ref={ref} className={`overflow-hidden border-t border-[var(--border)] bg-[var(--bg)] ${reveal ? "fixed inset-x-0 bottom-0 z-0" : "relative"}`}>
      <div className={`relative z-10 mx-auto flex ${isDocs ? "max-w-5xl" : "max-w-6xl"} flex-col gap-8 px-6 py-14 sm:flex-row sm:items-start sm:justify-between`}>
        <div>
          {isDocs ? (
            <Link to="/" onClick={scrollToTop} className="group flex w-fit cursor-pointer items-center gap-3">
              <img src={logo} alt="" aria-hidden="true" className="h-11 w-11 shrink-0 object-contain transition-transform duration-300 ease-out group-hover:-rotate-6 group-hover:scale-110 motion-reduce:transition-none motion-reduce:group-hover:transform-none" />
              <span className="font-sans text-[28px] font-extrabold leading-none tracking-[-0.045em] text-[var(--text-h)] transition-transform duration-500 ease-out group-hover:translate-x-2 motion-reduce:transition-none motion-reduce:group-hover:translate-x-0">SENTRY</span>
            </Link>
          ) : (
            <div className="group flex w-fit items-center gap-3">
              <img src={logo} alt="" aria-hidden="true" className="h-11 w-11 shrink-0 object-contain transition-transform duration-300 ease-out group-hover:-rotate-6 group-hover:scale-110 motion-reduce:transition-none motion-reduce:group-hover:transform-none" />
              <span className="font-sans text-[28px] font-extrabold leading-none tracking-[-0.045em] text-[var(--text-h)] transition-transform duration-500 ease-out group-hover:translate-x-2 motion-reduce:transition-none motion-reduce:group-hover:translate-x-0">SENTRY</span>
            </div>
          )}
          <p className="mt-4 max-w-sm text-sm leading-relaxed text-[var(--text)]/60">
            <span>© 2026 Sentry</span>
            <br />
            {t("MIT License · Versão 2.4.0 · Local-first, sem telemetria", "MIT License · Version 2.4.0 · Local-first, no telemetry")}
          </p>
        </div>

        <div className="flex w-full flex-col items-end gap-5 text-base text-[var(--text)] sm:w-auto sm:min-w-72">
          <div className="flex items-center gap-2">
            <motion.a
              href="https://github.com/lucasnicolau30/sentry"
              target="_blank"
              rel="noreferrer"
              onClick={githubShake.shake}
              animate={githubShake.controls}
              aria-label="GitHub"
              className="flex h-11 w-11 items-center justify-center rounded-full text-[var(--text)] transition-colors hover:bg-[var(--bg)] hover:text-[var(--accent)] cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]"
            >
              <GithubIcon />
            </motion.a>
            <motion.a
              href="https://pypi.org/project/sentry-test/#description"
              target="_blank"
              rel="noreferrer"
              onClick={pypiShake.shake}
              animate={pypiShake.controls}
              aria-label="PyPI"
              className="flex h-11 w-11 items-center justify-center rounded-full text-[var(--text)] transition-colors hover:bg-[var(--bg)] hover:text-[var(--accent)] cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]"
            >
              <Package aria-hidden="true" className="h-6 w-6" strokeWidth={1.8} />
            </motion.a>
          </div>
          <nav aria-label="Footer" className="flex flex-wrap justify-end gap-x-7">
            {isDocs ? (
              <FooterRouteLink to="/" onClick={scrollToTop}>
                {t("Início", "Home")}
              </FooterRouteLink>
            ) : (
              <FooterRouteLink to="/docs" onClick={scrollToTop}>
                Docs
              </FooterRouteLink>
            )}
            <FooterExternalLink href="https://github.com/lucasnicolau30/sentry/issues" target="_blank" rel="noreferrer">
              {t("Reportar problema", "Report an issue")}
            </FooterExternalLink>
            <FooterExternalLink href="mailto:nicolau.lucas04@gmail.com">
              {t("Contato", "Contact")}
            </FooterExternalLink>
          </nav>
        </div>
      </div>
      {/* A mesma palavra gigante da hero, subida para aparecer inteira, até a base das letras */}
      <div aria-hidden="true" className="pointer-events-none relative h-[0.75em] select-none overflow-hidden text-[clamp(56px,26vw,640px)]">
        <span className="absolute left-1/2 top-[-0.13em] -translate-x-1/2 whitespace-nowrap bg-gradient-to-b from-[color-mix(in_srgb,var(--accent)_30%,#000)] to-[color-mix(in_srgb,var(--accent)_5%,#000)] bg-clip-text font-sans font-extrabold leading-none tracking-[-0.05em] text-transparent">
          SENTRY
        </span>
      </div>
    </footer>
    </>
  );
}
