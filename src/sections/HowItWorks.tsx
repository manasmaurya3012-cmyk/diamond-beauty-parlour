import { PrimaryButton } from "../components/Buttons";
import { Hairline, Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { useLang } from "../lib/lang";
import { waHref } from "../lib/links";

export function HowItWorks() {
  const { t } = useLang();
  return (
    <section id="how" aria-labelledby="how-title" className="section bg-blush">
      <div className="wrap">
        <SectionHead id="how-title" title={t.how.title} />
        <ol className="m-0 list-none p-0">
          {t.how.steps.map((s, i) => (
            <li key={s.title}>
              <Hairline delay={i * 120} />
              <Reveal
                delay={i * 120}
                className="grid grid-cols-[auto_1fr] items-baseline gap-x-5 py-7 md:grid-cols-[180px_1fr_1fr] md:gap-x-10 md:py-10"
              >
                <span aria-hidden="true" className="display row-span-2 text-[60px] leading-[0.9]! text-maroon md:row-span-1 md:text-[96px]">
                  {String(i + 1).padStart(2, "0")}
                </span>
                <h3 className="display m-0 text-[28px] md:text-[40px]">{s.title}</h3>
                <p className="muted mt-1 text-[17px] md:mt-0 md:text-[19px]">{s.text}</p>
              </Reveal>
            </li>
          ))}
        </ol>
        <Hairline />
        <Reveal className="mt-10 md:mt-14">
          <PrimaryButton href={waHref(t.whatsappHello)}>{t.actions.book}</PrimaryButton>
        </Reveal>
      </div>
    </section>
  );
}
