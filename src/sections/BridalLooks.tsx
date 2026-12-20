import { AnimatePresence, m, useReducedMotion } from "motion/react";
import { useState } from "react";
import { SecondaryLink } from "../components/Buttons";
import { Photo } from "../components/Photo";
import { Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { photos } from "../content";
import { useLang } from "../lib/lang";
import { fill, waHref } from "../lib/links";

const pad = (n: number) => String(n).padStart(2, "0");

/** Signature section: a photo-album page. Tap a thumbnail to swap the main photo (0.5s fade). */
export function BridalLooks() {
  const { t } = useLang();
  const [active, setActive] = useState(0);
  const reduce = useReducedMotion();
  const names = t.looks.items;
  const total = photos.looks.length;
  const askText = fill(t.looks.askMessage, { name: names[active] });

  return (
    <section id="looks" aria-labelledby="looks-title" className="section bg-blush">
      <div className="wrap grid gap-2 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-16">
        <div className="lg:sticky lg:top-[120px] lg:self-start">
          <SectionHead id="looks-title" title={t.looks.title} intro={t.looks.intro} className="mb-8! md:mb-10!" />
          <Reveal delay={200} className="hidden lg:block">
            <SecondaryLink href={waHref(askText)} external>
              {t.looks.ask}
            </SecondaryLink>
          </Reveal>
        </div>

        <Reveal className="panel border border-line bg-ivory p-3 md:p-6">
          <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_84px] lg:gap-5">
            <figure className="m-0 min-w-0">
              <div className="relative aspect-[4/5] overflow-hidden rounded-[8px]">
                <AnimatePresence initial={false}>
                  <m.div
                    key={active}
                    className="absolute inset-0"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: reduce ? 0 : 0.5, ease: [0.22, 1, 0.36, 1] }}
                  >
                    <Photo photo={photos.looks[active]} showBrief className="h-full!" />
                  </m.div>
                </AnimatePresence>
              </div>
              <figcaption className="flex items-baseline justify-between gap-4 px-1 pt-4" aria-live="polite">
                <span className="display text-[26px] italic md:text-[32px]">{names[active]}</span>
                <span className="meta muted flex-none">
                  {pad(active + 1)} / {pad(total)}
                </span>
              </figcaption>
            </figure>

            <ul className="album-thumbs lg:mb-[64px] lg:gap-2.5" aria-label={t.looks.title.replace(/\*/g, "")}>
              {names.map((name, i) => (
                <li key={name}>
                  <button
                    type="button"
                    className="thumb"
                    aria-pressed={i === active}
                    aria-label={fill(t.looks.show, { name })}
                    onClick={() => setActive(i)}
                  >
                    <Photo photo={photos.looks[i]} useThumb compact decorative className="rounded-none!" />
                  </button>
                </li>
              ))}
            </ul>
          </div>
        </Reveal>

        <div className="mt-4 lg:hidden">
          <SecondaryLink href={waHref(askText)} external>
            {t.looks.ask}
          </SecondaryLink>
        </div>
      </div>
    </section>
  );
}
