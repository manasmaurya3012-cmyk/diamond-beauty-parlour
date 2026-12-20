import { PrimaryButton } from "../components/Buttons";
import { Emph } from "../components/Fill";
import { Photo } from "../components/Photo";
import { Reveal } from "../components/Reveal";
import { business, photos } from "../content";
import { useLang } from "../lib/lang";

/** Maroon panel + a static grid of six post covers, each opening its post. No embed scripts. */
export function Instagram() {
  const { t } = useLang();
  return (
    <section id="instagram" aria-labelledby="instagram-title" className="section pt-0! md:pt-0!">
      <div className="wrap">
        <Reveal className="panel on-maroon flex flex-col items-center bg-maroon px-6 py-14 text-center text-on-maroon md:py-20">
          <h2 id="instagram-title" className="display t-display m-0 max-w-[16ch] text-balance [&_.accent]:text-on-maroon">
            <Emph text={t.instagram.title} />
          </h2>
          <PrimaryButton href={business.instagram.url} invert className="mt-8 md:mt-10">
            {t.instagram.cta}
          </PrimaryButton>
          <p className="mt-5 text-[17px]" lang="en">
            {business.instagram.handle}
          </p>
        </Reveal>

        <ul className="mt-3 grid grid-cols-3 gap-2 md:mt-4 md:grid-cols-6 md:gap-4">
          {photos.instagram.map((p, i) => (
            <li key={i}>
              <Reveal delay={(i % 6) * 60}>
                <a
                  href={p.link ?? business.instagram.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label={`${t.instagram.tile} ${i + 1}`}
                  className="block rounded-[8px] transition-opacity duration-300 hover:opacity-85"
                >
                  <Photo photo={p} decorative tight />
                </a>
              </Reveal>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
