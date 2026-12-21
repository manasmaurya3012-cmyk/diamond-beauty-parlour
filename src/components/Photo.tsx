import clsx from "clsx";
import type { Photo as PhotoSpec } from "../content";
import { useLang } from "../lib/lang";
import { isPlaceholder } from "../lib/placeholder";
import { Diamond } from "./Diamond";

/** "/photos/x.webp" works whether the site is at a domain root or in a sub-folder (GitHub Pages). */
const withBase = (path: string) =>
  path.startsWith("/") ? import.meta.env.BASE_URL.replace(/\/$/, "") + path : path;

type Props = {
  photo: PhotoSpec;
  className?: string;
  /** Above the fold: load eagerly with high priority (hero only). */
  priority?: boolean;
  /** Show what photo belongs here on the placeholder (large slots only). */
  showBrief?: boolean;
  /** Tiny slot: placeholder shows only the diamond. */
  compact?: boolean;
  /** Small slot: less padding, still shows the "not available" text. */
  tight?: boolean;
  /** Use the smaller thumbnail file if there is one. */
  useThumb?: boolean;
  /** Decorative inside a labelled button: empty alt. */
  decorative?: boolean;
};

/**
 * A real photo (WebP, lazy, fixed width/height so nothing jumps), or, while the
 * owner's photo is missing (src "[PHOTOS]"), a calm "Photo not available yet" slot.
 */
export function Photo({ photo, className, priority, showBrief, compact, tight, useThumb, decorative }: Props) {
  const { lang, t } = useLang();
  const ratio = `${photo.width} / ${photo.height}`;

  if (isPlaceholder(photo.src)) {
    return (
      <div
        role={decorative ? undefined : "img"}
        aria-label={decorative ? undefined : t.photoMissing}
        aria-hidden={decorative || undefined}
        className={clsx("photo-ph", compact && "is-compact", tight && "is-tight", className)}
        style={{ aspectRatio: ratio }}
      >
        <Diamond outline className={compact ? "h-4 w-4" : "h-6 w-6"} />
        {!compact && <span className="photo-ph-text">{t.photoMissing}</span>}
        {showBrief && <span className="photo-ph-brief">{photo.brief[lang]}</span>}
      </div>
    );
  }

  const thumb = useThumb && photo.thumb;
  const src = withBase(thumb ? photo.thumb! : photo.src);
  const srcSet =
    !thumb && photo.small && photo.sizes
      ? `${withBase(photo.small.src)} ${photo.small.width}w, ${src} ${photo.width}w`
      : undefined;
  // Thumbnails stay plain; every other photo gets the thin inset line (.photo-frame).
  const framed = !useThumb && !compact;
  const img = (
    <img
      src={src}
      srcSet={srcSet}
      sizes={srcSet ? photo.sizes : undefined}
      width={photo.width}
      height={photo.height}
      alt={decorative ? "" : photo.alt[lang]}
      loading={priority ? "eager" : "lazy"}
      decoding={priority ? "sync" : "async"}
      fetchPriority={priority ? "high" : "auto"}
      className={framed ? undefined : clsx("h-auto w-full rounded-[8px] object-cover", className)}
      style={framed ? undefined : { aspectRatio: ratio }}
    />
  );
  if (!framed) return img;
  return (
    <span className={clsx("photo-frame", tight && "is-tight", className)} style={{ aspectRatio: ratio }}>
      {img}
    </span>
  );
}
