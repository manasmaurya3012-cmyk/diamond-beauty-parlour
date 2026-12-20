import { SecondaryLink } from "../components/Buttons";
import { Fill } from "../components/Fill";
import { Photo } from "../components/Photo";
import { Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { business, photos } from "../content";
import { useLang } from "../lib/lang";
import { fill, waHref } from "../lib/links";

export function Services() {
  const { t } = useLang();
  return (
    <section id="services" aria-labelledby="services-title" className="section">
      <div className="wrap">
        <SectionHead id="services-title" title={t.services.title} intro={t.services.intro} />
        <ul className="grid grid-cols-2 gap-3 md:gap-5 lg:grid-cols-4">
          {t.services.items.map((s, i) => (
            <li key={s.id} className="min-w-0">
              <Reveal as="article" delay={(i % 4) * 90} className="panel flex h-full flex-col bg-blush p-2.5 md:p-4">
                <Photo photo={photos.services[s.id]} />
                <div className="flex flex-1 flex-col px-1.5 pt-4 pb-2 md:px-3 md:pt-6 md:pb-3">
                  <h3 className="display m-0 text-[23px] md:text-[30px]">{s.name}</h3>
                  <p className="muted mt-2 flex-1 text-[16px] leading-[1.6] md:text-[17px]">{s.line}</p>
                  <p className="meta mt-4 text-maroon">
                    <Fill text={fill(t.services.from, { price: business.servicePrices[s.id] ?? "[PRICES]" })} />
                  </p>
                </div>
              </Reveal>
            </li>
          ))}
        </ul>
        <Reveal className="mt-8 flex flex-wrap items-center gap-x-4 gap-y-1 md:mt-10">
          <p className="text-[17px] md:text-[19px]">{t.services.more}</p>
          <SecondaryLink href={waHref(t.services.askMessage)} external>
            {t.services.ask}
          </SecondaryLink>
        </Reveal>
      </div>
    </section>
  );
}
