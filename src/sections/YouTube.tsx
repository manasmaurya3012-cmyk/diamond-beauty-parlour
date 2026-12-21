import { PrimaryButton } from "../components/Buttons";
import { Emph } from "../components/Fill";
import { Reveal } from "../components/Reveal";
import { business } from "../content";
import { useLang } from "../lib/lang";

/** Same maroon panel as the Instagram section, opening the YouTube channel. */
export function YouTube() {
  const { t } = useLang();
  return (
    <section id="youtube" aria-labelledby="youtube-title" className="section pt-0! md:pt-0!">
      <div className="wrap">
        <Reveal className="panel on-maroon flex flex-col items-center bg-maroon px-6 py-14 text-center text-on-maroon md:py-20">
          <h2 id="youtube-title" className="display t-display m-0 max-w-[16ch] text-balance [&_.accent]:text-on-maroon">
            <Emph text={t.youtube.title} />
          </h2>
          <PrimaryButton href={business.youtube.url} invert className="mt-8 md:mt-10">
            {t.youtube.cta}
          </PrimaryButton>
          <p className="mt-5 text-[17px]" lang="en">
            {business.youtube.handle}
          </p>
        </Reveal>
      </div>
    </section>
  );
}
