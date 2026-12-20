import { CallButton, PrimaryButton, SecondaryLink } from "../components/Buttons";
import { Fill } from "../components/Fill";
import { Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { business } from "../content";
import { useLang } from "../lib/lang";
import { formatPhone, mapEmbedSrc, telHref, waHref } from "../lib/links";
import { isPlaceholder } from "../lib/placeholder";

export function FindUs() {
  const { t } = useLang();
  const v = t.visit;
  const mapsReady = !isPlaceholder(business.mapsLink);

  return (
    <section id="visit" aria-labelledby="visit-title" className="section">
      <div className="wrap grid gap-10 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-16">
        <div>
          <SectionHead id="visit-title" title={v.title} className="mb-8! md:mb-10!" />
          <Reveal>
            <dl className="m-0 grid gap-6">
              <div>
                <dt className="muted text-[16px]">{v.addressLabel}</dt>
                <dd className="m-0 mt-1 max-w-[30ch] text-[19px]">
                  <address className="not-italic">{v.address}</address>
                </dd>
              </div>
              <div>
                <dt className="muted text-[16px]">{v.hoursLabel}</dt>
                <dd className="m-0 mt-1 text-[19px]">
                  <Fill text={v.hours} />
                </dd>
              </div>
              <div>
                <dt className="muted text-[16px]">{t.footer.contact}</dt>
                <dd className="m-0 mt-1 text-[19px]">
                  <a href={telHref} className="inline-flex min-h-12 items-center underline decoration-line underline-offset-4 hover:decoration-maroon">
                    <Fill text={formatPhone(business.phone)} />
                  </a>
                </dd>
              </div>
            </dl>

            <div className="mt-4 flex flex-wrap items-center gap-x-3">
              <SecondaryLink href={mapsReady ? business.mapsLink : undefined} external={mapsReady}>
                {v.directions}
              </SecondaryLink>
              {!mapsReady && (
                <span className="text-[16px]">
                  <Fill text={business.mapsLink} />
                </span>
              )}
            </div>

            <div className="mt-6 flex flex-wrap gap-3">
              <PrimaryButton href={waHref(t.whatsappHello)}>{t.actions.book}</PrimaryButton>
              <CallButton />
            </div>
          </Reveal>
        </div>

        <Reveal className="min-w-0">
          <iframe
            title={v.mapTitle}
            src={mapEmbedSrc}
            loading="lazy"
            referrerPolicy="no-referrer-when-downgrade"
            className="block aspect-square w-full rounded-[8px] border border-line bg-blush sm:aspect-[4/3] lg:aspect-auto lg:h-full lg:min-h-[480px]"
          />
        </Reveal>
      </div>
    </section>
  );
}
