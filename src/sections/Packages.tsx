import clsx from "clsx";
import { SecondaryLink } from "../components/Buttons";
import { Diamond } from "../components/Diamond";
import { Fill } from "../components/Fill";
import { Hairline, Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { business } from "../content";
import { useLang } from "../lib/lang";
import { fill, waHref } from "../lib/links";

export function Packages() {
  const { t } = useLang();
  return (
    <section id="packages" aria-labelledby="packages-title" className="section">
      <div className="wrap">
        <SectionHead id="packages-title" title={t.packages.title} intro={t.packages.intro} />
        <ul className="grid gap-4 md:grid-cols-3 md:gap-5 lg:gap-6">
          {t.packages.items.map((p, i) => {
            const popular = p.id === business.popularPackage;
            return (
              <li key={p.id} className="min-w-0">
                <Reveal
                  as="article"
                  delay={i * 90}
                  className={clsx(
                    "panel relative flex h-full flex-col border p-6 md:p-7 lg:p-9",
                    popular ? "border-maroon bg-blush" : "border-line bg-ivory",
                  )}
                >
                  <div className="flex min-h-9 flex-wrap items-start justify-between gap-x-3 gap-y-1">
                    <h3 className="display m-0 text-[40px] md:text-[44px]">{p.name}</h3>
                    {popular && (
                      <span className="mt-1.5 flex-none rounded-full bg-maroon px-3 py-1 text-[16px] font-medium leading-[1.4] text-on-maroon md:text-[14px]">
                        {t.packages.popular}
                      </span>
                    )}
                  </div>
                  <p className="display mt-3 text-[30px] md:text-[34px]">
                    <Fill text={business.packagePrices[p.id] ?? "[PRICES]"} />
                  </p>
                  <Hairline className="my-6" delay={200 + i * 90} />
                  <p className="muted text-[16px]">{t.packages.includes}</p>
                  <ul className="mt-3 flex flex-1 flex-col gap-3">
                    {p.includes.map((item, j) => (
                      <li key={j} className="flex items-start gap-3 text-[17px]">
                        <Diamond className="mt-[0.6em] h-2 w-2" />
                        <span>
                          <Fill text={item} />
                        </span>
                      </li>
                    ))}
                  </ul>
                  <SecondaryLink
                    href={waHref(fill(t.packages.askMessage, { name: p.name }))}
                    external
                    className="mt-6 self-start"
                  >
                    {t.packages.ask}
                  </SecondaryLink>
                </Reveal>
              </li>
            );
          })}
        </ul>
        <Reveal>
          <p className="mt-8 max-w-[52ch] text-[17px] md:mt-10 md:text-[19px]">{t.packages.note}</p>
        </Reveal>
      </div>
    </section>
  );
}
