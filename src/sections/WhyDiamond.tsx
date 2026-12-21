import { Hairline, Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { useLang } from "../lib/lang";

/** The parlour's promises: a large line each, with a short supporting sentence. */
export function WhyDiamond() {
  const { t } = useLang();
  return (
    <section id="why" aria-labelledby="why-title" className="section">
      <div className="wrap grid lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-16">
        <SectionHead id="why-title" title={t.why.title} />
        <ul className="m-0 list-none p-0">
          {t.why.items.map((item, i) => (
            <li key={item.id}>
              <Hairline delay={i * 80} />
              <Reveal delay={i * 80} className="py-6 md:py-8">
                <span className="display block text-[28px] md:text-[40px]">{item.text}</span>
                <span className="muted mt-2 block max-w-[40ch] text-[17px] md:text-[19px]">{item.line}</span>
              </Reveal>
            </li>
          ))}
          <li aria-hidden="true"><Hairline delay={t.why.items.length * 80} /></li>
        </ul>
      </div>
    </section>
  );
}
