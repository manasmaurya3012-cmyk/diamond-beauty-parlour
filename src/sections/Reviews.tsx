import { Fill } from "../components/Fill";
import { Hairline, Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { business } from "../content";
import { useLang } from "../lib/lang";

/** Real reviews only, no stars. Placeholder rows until the owner pastes some in. */
export function Reviews() {
  const { t } = useLang();
  const reviews = business.reviews.slice(0, 3);

  return (
    <section id="reviews" aria-labelledby="reviews-title" className="section pt-0! md:pt-0!">
      <div className="wrap">
        <SectionHead id="reviews-title" title={t.reviews.title} />
        <ul className="m-0 list-none p-0">
          {reviews.length > 0
            ? reviews.map((r, i) => (
                <li key={i}>
                  <Hairline delay={i * 100} />
                  <Reveal as="figure" delay={i * 100} className="m-0 py-8 md:py-12">
                    <blockquote className="display m-0 max-w-[40ch] text-[26px] leading-[1.35]! italic">
                      “{r.quote}”
                    </blockquote>
                    <figcaption className="muted mt-4 text-[16px]">
                      {r.name}, {r.town}
                    </figcaption>
                  </Reveal>
                </li>
              ))
            : [0, 1, 2].map((i) => (
                <li key={i}>
                  <Hairline delay={i * 100} />
                  <Reveal delay={i * 100} className="py-8 md:py-12">
                    <p className="display m-0 text-[26px] italic">
                      <Fill text="[REVIEWS]" />
                    </p>
                    <p className="muted mt-3 text-[16px]">{t.reviews.placeholder}</p>
                  </Reveal>
                </li>
              ))}
          <li aria-hidden="true">
            <Hairline />
          </li>
        </ul>
      </div>
    </section>
  );
}
