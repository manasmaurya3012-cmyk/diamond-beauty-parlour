import { Play } from "lucide-react";
import { Fill } from "../components/Fill";
import { Hairline, Reveal } from "../components/Reveal";
import { SectionHead } from "../components/SectionHead";
import { business } from "../content";
import { useLang } from "../lib/lang";
import { fill } from "../lib/links";

const withBase = (path: string) => import.meta.env.BASE_URL.replace(/\/$/, "") + path;
const newTab = { target: "_blank", rel: "noopener noreferrer" } as const;

type VideoLinkProps = {
  href: string;
  title: string;
  line: string;
  delay: number;
  /** A still from the video; without one the tile is plain maroon with `label`. */
  cover?: string;
  label?: string;
};

/** A row that opens a video on Instagram or YouTube in a new tab. No embeds, no autoplay. */
function VideoLink({ href, title, line, delay, cover, label }: VideoLinkProps) {
  const { t } = useLang();
  return (
    <li>
      <Hairline delay={delay} />
      <Reveal delay={delay} className="py-8 md:py-12">
        <a href={href} {...newTab} className="group flex items-center gap-5 md:gap-8">
          <span
            className={cover ? "photo-frame is-tight w-[104px] shrink-0 md:w-[132px]" : "photo-frame is-tight w-[104px] shrink-0 bg-maroon! md:w-[132px]"}
            style={{ aspectRatio: "4 / 5" }}
          >
            {cover && <img src={withBase(cover)} width={240} height={300} alt="" loading="lazy" decoding="async" />}
            <span className="absolute inset-0 z-[1] flex flex-col items-center justify-center gap-2">
              <span className="grid h-11 w-11 place-items-center rounded-full bg-ivory text-maroon">
                <Play className="ml-0.5 h-5 w-5" fill="currentColor" aria-hidden="true" />
              </span>
              {label && <span className="text-[16px] text-ivory">{label}</span>}
            </span>
          </span>
          <span className="min-w-0">
            <span className="display block text-[26px] italic group-hover:text-maroon md:text-[32px]">{title}</span>
            <span className="muted mt-1 block max-w-[34ch] text-[16px] md:text-[17px]">{line}</span>
            <span className="sr-only"> {t.actions.newTab}</span>
          </span>
        </a>
      </Reveal>
    </li>
  );
}

/** Real reviews only, word for word, no stars. Each links to the review itself. */
export function Reviews() {
  const { t } = useLang();
  const reviews = business.reviews.slice(0, 3);
  const video = business.videoReview;
  return (
    <section id="reviews" aria-labelledby="reviews-title" className="section pt-0! md:pt-0!">
      <div className="wrap">
        <SectionHead id="reviews-title" title={t.reviews.title} />
        <ul className="m-0 list-none p-0">
          {reviews.length > 0
            ? reviews.map((r, i) => (
                <li key={r.link}>
                  <Hairline delay={i * 100} />
                  <Reveal as="figure" delay={i * 100} className="m-0 py-8 md:py-12">
                    <blockquote className="display m-0 max-w-[40ch] text-[26px] leading-[1.35]! italic">
                      “{r.quote}”
                    </blockquote>
                    <figcaption className="muted mt-2 flex flex-wrap items-center gap-x-2 text-[16px]">
                      <span>{r.name}</span>
                      <span aria-hidden="true">·</span>
                      <a href={r.link} {...newTab} className="inline-flex min-h-12 items-center underline underline-offset-4">
                        {fill(t.reviews.on, { source: r.source })}
                        <span className="sr-only"> {t.actions.newTab}</span>
                      </a>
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
          {video && (
            <VideoLink delay={reviews.length * 100} href={video.link} title={t.reviews.video} line={t.reviews.videoLine} cover={video.cover} />
          )}
          <VideoLink delay={(reviews.length + 1) * 100} href={business.youtube.url} title={t.reviews.youtube} line={t.reviews.youtubeLine} label="YouTube" />
          <li aria-hidden="true">
            <Hairline />
          </li>
        </ul>
      </div>
    </section>
  );
}
