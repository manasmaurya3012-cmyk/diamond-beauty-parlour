import clsx from "clsx";
import { Emph } from "./Fill";
import { Hairline, Reveal } from "./Reveal";

type Props = {
  id: string;
  title: string;
  intro?: string;
  className?: string;
};

/** Section title (one maroon italic word), a drawn champagne hairline, and an optional intro line. */
export function SectionHead({ id, title, intro, className }: Props) {
  return (
    <div className={clsx("mb-10 md:mb-16", className)}>
      <Reveal>
        <h2 id={id} className="display t-display m-0 text-balance">
          <Emph text={title} />
        </h2>
      </Reveal>
      <Hairline className="mt-6 w-24 md:mt-8 md:w-32" delay={150} />
      {intro && (
        <Reveal delay={120}>
          <p className="muted mt-5 max-w-[36ch] text-[17px] md:mt-6 md:text-[19px]">{intro}</p>
        </Reveal>
      )}
    </div>
  );
}
