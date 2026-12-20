import clsx from "clsx";
import { ArrowRight, Phone } from "lucide-react";
import type { ReactNode } from "react";
import { useLang } from "../lib/lang";
import { telHref } from "../lib/links";

type PrimaryProps = {
  children: string;
  className?: string;
  /** Paper pill on a maroon ground */
  invert?: boolean;
} & ({ href: string; type?: never } | { href?: never; type: "submit" | "button" });

/**
 * Maroon pill + separate maroon circle with an arrow. On hover the label rolls
 * up to a duplicate line and the arrow turns 45 degrees (0.35s).
 */
export function PrimaryButton({ children, className, invert, href, type }: PrimaryProps) {
  const { t } = useLang();
  const inner = (
    <>
      <span className="btn-pill">
        <span className="btn-roll">
          <span className="btn-roll-track">
            <span>{children}</span>
            <span aria-hidden="true">{children}</span>
          </span>
        </span>
      </span>
      <span className="btn-circle" aria-hidden="true">
        <ArrowRight size={20} strokeWidth={1.75} />
      </span>
    </>
  );
  const cls = clsx("btn-primary", invert && "btn-invert", className);

  if (href) {
    return (
      <a href={href} target="_blank" rel="noopener noreferrer" className={cls}>
        {inner}
        <span className="sr-only"> {t.actions.newTab}</span>
      </a>
    );
  }
  return (
    <button type={type} className={cls}>
      {inner}
    </button>
  );
}

/** Serif italic link with an underline that redraws left to right on hover. */
export function SecondaryLink({
  href,
  children,
  external,
  className,
}: {
  href?: string;
  children: ReactNode;
  external?: boolean;
  className?: string;
}) {
  const { t } = useLang();
  // No address yet (an unfilled [PLACEHOLDER]): show the words, not a dead link.
  if (!href) {
    return (
      <span className={clsx("link-2", className)}>
        <span>{children}</span>
      </span>
    );
  }
  return (
    <a
      href={href}
      className={clsx("link-2", className)}
      {...(external ? { target: "_blank", rel: "noopener noreferrer" } : {})}
    >
      <span>{children}</span>
      {external && <span className="sr-only"> {t.actions.newTab}</span>}
    </a>
  );
}

/** Outline pill: phone icon + "Call" */
export function CallButton({ className }: { className?: string }) {
  const { t } = useLang();
  return (
    <a href={telHref} className={clsx("btn-outline", className)}>
      <Phone size={19} strokeWidth={1.75} aria-hidden="true" />
      {t.actions.call}
    </a>
  );
}
