import { Fill } from "../components/Fill";
import { Hairline, Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { business } from "../content";
import { useLang } from "../lib/lang";

/** Four short promises. Each shows "[owner to confirm]" until business.confirmed says otherwise. */
export function WhyDiamond() {
  const { t } = useLang();
  return (
    <section id="why" aria-labelledby="why-title" className="section">
      <div className="wrap grid lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-16">
        <SectionHead id="why-title" title={t.why.title} />
        <ul className="m-0 list-none p-0">
          {t.why.items.map((item, i) => (
            <li key={item.id}>
              <Hairline delay={i * 100} />
              <Reveal delay={i * 100} className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-2 py-6 md:py-8">
                <span className="display text-[28px] md:text-[40px]">{item.text}</span>
                {!business.confirmed[item.id] && (
                  <span className="text-[16px]">
                    <Fill text={t.why.unconfirmed} />
                  </span>
                )}
              </Reveal>
            </li>
          ))}
          <li aria-hidden="true">
            <Hairline delay={400} />
          </li>
        </ul>
      </div>
    </section>
  );
}
