import { Diamond } from "../components/Diamond";
import { Hairline } from "../components/Reveal";
import { useLang } from "../lib/lang";

/** One hairline row with three plain facts. No invented numbers. */
export function TrustStrip() {
  const { t } = useLang();
  return (
    <section aria-label="Diamond Beauty Parlour" className="pb-4">
      <div className="wrap">
        <Hairline />
        <ul className="flex flex-col gap-3 py-6 md:flex-row md:items-center md:justify-between md:gap-6 md:py-7">
          {t.trust.map((fact) => (
            <li key={fact} className="flex items-center gap-3 text-[17px]">
              <Diamond className="h-2.5 w-2.5" />
              {fact}
            </li>
          ))}
        </ul>
        <Hairline delay={200} />
      </div>
    </section>
  );
}
