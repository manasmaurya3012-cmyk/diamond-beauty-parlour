import { m, useReducedMotion } from "motion/react";
import { Plus } from "lucide-react";
import { useId, useState } from "react";
import { Fill } from "../components/Fill";
import { Hairline, Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { useLang } from "../lib/lang";

function FaqItem({ q, a, index }: { q: string; a: string; index: number }) {
  const [open, setOpen] = useState(false);
  const reduce = useReducedMotion();
  const id = useId();

  return (
    <li>
      <Hairline delay={index * 80} />
      <Reveal delay={index * 80}>
        <h3 className="m-0 text-[19px] font-normal md:text-[21px]">
          <button
            type="button"
            id={`${id}-q`}
            aria-expanded={open}
            aria-controls={`${id}-a`}
            onClick={() => setOpen((o) => !o)}
            className="flex min-h-[72px] w-full cursor-pointer items-center justify-between gap-6 bg-transparent py-4 text-left text-ink"
          >
            <span>{q}</span>
            <Plus
              size={22}
              strokeWidth={1.5}
              aria-hidden="true"
              className="flex-none text-maroon transition-transform duration-300"
              style={{ transform: open ? "rotate(45deg)" : undefined }}
            />
          </button>
        </h3>
        <m.div
          id={`${id}-a`}
          role="region"
          aria-labelledby={`${id}-q`}
          aria-hidden={!open}
          inert={!open}
          initial={false}
          animate={{ height: open ? "auto" : 0, opacity: open ? 1 : 0 }}
          transition={{ duration: reduce ? 0 : 0.4, ease: [0.22, 1, 0.36, 1] }}
          style={{ overflow: "hidden" }}
        >
          <p className="muted m-0 max-w-[60ch] pb-6 text-[17px]">
            <Fill text={a} />
          </p>
        </m.div>
      </Reveal>
    </li>
  );
}

export function FAQ() {
  const { t } = useLang();
  return (
    <section id="faq" aria-labelledby="faq-title" className="section pt-0! md:pt-0!">
      <div className="wrap grid lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-16">
        <SectionHead id="faq-title" title={t.faq.title} />
        <ul className="m-0 list-none p-0">
          {t.faq.items.map((item, i) => (
            <FaqItem key={item.q} q={item.q} a={item.a} index={i} />
          ))}
          <li aria-hidden="true">
            <Hairline />
          </li>
        </ul>
      </div>
    </section>
  );
}
