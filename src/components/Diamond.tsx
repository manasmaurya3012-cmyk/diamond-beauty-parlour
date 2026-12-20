import clsx from "clsx";

/** The one decorative motif: a small champagne diamond. */
export function Diamond({ className, outline = false }: { className?: string; outline?: boolean }) {
  return (
    <svg
      viewBox="0 0 12 12"
      aria-hidden="true"
      focusable="false"
      className={clsx("inline-block flex-none text-champagne", className ?? "h-2.5 w-2.5")}
    >
      <path
        d="M6 0.6 11.4 6 6 11.4 0.6 6Z"
        fill={outline ? "none" : "currentColor"}
        stroke={outline ? "currentColor" : "none"}
        strokeWidth={outline ? 0.9 : 0}
      />
    </svg>
  );
}

/** line, diamond, line */
export function DiamondDivider({ className }: { className?: string }) {
  return (
    <div className={clsx("flex items-center gap-4", className)} aria-hidden="true">
      <span className="h-px flex-1 bg-champagne" />
      <Diamond className="h-3 w-3" />
      <span className="h-px flex-1 bg-champagne" />
    </div>
  );
}
