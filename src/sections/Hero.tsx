import type { CSSProperties } from "react";
import { PrimaryButton } from "../components/Buttons";
import { Diamond } from "../components/Diamond";
import { Emph } from "../components/Fill";
import { Photo } from "../components/Photo";
import { photos } from "../content";
import { useLang } from "../lib/lang";
import { waHref } from "../lib/links";

const delay = (ms: number) => ({ "--d": `${ms}ms` }) as CSSProperties;

export function Hero() {
  const { t } = useLang();
  return (
    <section id="top" aria-labelledby="hero-title" className="hero">
      <div className="wrap">
        <div className="hero-stage">
          <h1 id="hero-title" className="hero-h1 display">
            <span className="hero-l1 hero-anim" style={delay(60)}>
              {t.hero.line1}
            </span>{" "}
            <span className="hero-slot" aria-hidden="true" />
            <span className="hero-l2 hero-anim" style={delay(200)}>
              <Emph text={t.hero.line2} />
            </span>
          </h1>
          <div className="hero-arch">
            <div className="hero-arch-inner">
              <Photo photo={photos.hero} priority showBrief className="h-full!" />
            </div>
          </div>
        </div>

        <div className="hero-anim mt-9 flex flex-col items-center text-center md:mt-12" style={delay(360)}>
          <p className="max-w-[34ch] text-[17px] md:text-[19px]">{t.hero.sentence}</p>
          <PrimaryButton href={waHref(t.whatsappHello)} className="mt-6">
            {t.actions.book}
          </PrimaryButton>
          <p className="muted mt-6 flex items-center gap-2.5 text-[16px]">
            <Diamond className="h-2.5 w-2.5" />
            {t.hero.tagline}
          </p>
        </div>
      </div>
    </section>
  );
}
