import clsx from "clsx";
import type { CSSProperties, ElementType, ReactNode } from "react";
import { useInView } from "../lib/inView";

type RevealProps = {
  as?: ElementType;
  className?: string;
  /** Stagger in ms */
  delay?: number;
  children: ReactNode;
  id?: string;
};

/** Fades its children up 16px when scrolled into view. No-op with reduced motion. */
export function Reveal({ as: Tag = "div", className, delay, children, id }: RevealProps) {
  const [ref, inView] = useInView<HTMLElement>();
  return (
    <Tag
      ref={ref}
      id={id}
      className={clsx("reveal", inView && "is-in", className)}
      style={delay ? ({ "--d": `${delay}ms` } as CSSProperties) : undefined}
    >
      {children}
    </Tag>
  );
}

/** A champagne hairline that draws itself left to right when it enters the view. */
export function Hairline({ className, delay }: { className?: string; delay?: number }) {
  const [ref, inView] = useInView<HTMLSpanElement>();
  return (
    <span
      ref={ref}
      aria-hidden="true"
      className={clsx("hairline", inView && "is-in", className)}
      style={delay ? ({ "--d": `${delay}ms` } as CSSProperties) : undefined}
    />
  );
}
