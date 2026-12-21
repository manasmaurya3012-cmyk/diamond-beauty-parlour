# Diamond Beauty Parlour website

A one-page, mobile-first site for Diamond Beauty Parlour (Kachhwa Road, Thathara, Varanasi).
Its one job: turn a visitor into a WhatsApp booking message. Hindi is the default; English is one tap away.

React 19 + Vite + TypeScript + Tailwind CSS 4 + motion + lucide-react. No backend, nothing stored.

```bash
npm install
npm run dev      # local preview at http://localhost:5173
npm run build    # production build in dist/ (Hindi page prerendered to static HTML)
npm run preview  # serve dist/ at http://localhost:4173
```

Needs Node 20.19 or newer (see `.nvmrc`).

---

## Before launch: fill in the placeholders

**Everything is in one file: `src/content.ts`.** Anything still inside `[SQUARE BRACKETS]` shows on
the site as a dashed maroon tag, so nothing invented can go live by accident. To list what is left:

```bash
grep -n "\[" src/content.ts
```

**Still to fill:**

| Placeholder | Where in `content.ts` | Notes |
|---|---|---|
| Search Console code | `business.googleSiteVerification` | Paste only the `content="..."` value of Google Search Console's HTML-tag verification. Then submit `sitemap.xml` (built from `siteUrl`) in Search Console. |
| `[PHOTOS]` | `photos` (see below) | Real Diamond Beauty Parlour photos only, never stock photos. Until one is added, its slot reads "फ़ोटो अभी उपलब्ध नहीं है" / "Photo not available yet" (`photoMissing`). Still needed: skin, waxing, mehandi services. |

**Already filled from the owner's details** (change them in the same places if anything changes):

| What | Where in `content.ts` | Notes |
|---|---|---|
| Reviews | `business.reviews`, `business.videoReview` | Two Google reviews, word for word, each linking to the review; one Instagram video review. Real reviews only, up to three, no stars. If the list is emptied the site shows a `[REVIEWS]` placeholder. |
| Phone and WhatsApp | `business.phone`, `business.whatsapp` | 10 digits, no +91. Every Call button, WhatsApp button and the booking form use these. |
| Opening hours | `visit.hours` (both `hi` and `en`), `business.openingHours` | The second is the machine format for Google, e.g. `Mo-Su 07:00-21:00`. |
| Google Maps link | `business.mapsLink` | The parlour's Maps "Share" link. Powers "Get directions". The embedded map shows the same listing through `business.mapCid`. |
| Prices | `business.servicePrices`, `business.packagePrices`, `business.priceRange` | Write prices as you want them shown, e.g. `₹8,000`. Package contents are in each package's `includes` list (both languages). |
| FAQ answers | `faq.items`, both languages | Advance, trial, home visits, how early to book, products. |
| Site URL | `business.siteUrl` | The live address. Change it if the site moves to its own domain. |

The **six look names** (`looks.items`) describe what each bridal photo shows; the owner can rename them.

Any business detail that is turned back into a placeholder is simply left out of the Google
structured data (`BeautySalon` JSON-LD), so it stays valid.

## Photos

1. Export each photo as **WebP** (free: [squoosh.app](https://squoosh.app), quality ~75).
2. Put the files in `public/photos/`.
3. In `content.ts`, replace that photo's `src: "[PHOTOS]"` with the path, e.g. `"/photos/hero.webp"`,
   and set `width` and `height` to the file's real pixel size (this stops the page jumping while it loads).

For example:

```ts
hero: photo("/photos/hero.webp", 840, 1120, { hi: "...", en: "..." }, { hi: "...", en: "..." }),
// bridal looks can add a small thumbnail as a last argument:
photo("/photos/look-1.webp", 1200, 1500, { ... }, { ... }, "/photos/look-1-thumb.webp"),
```

| Slot | Suggested size | Notes |
|---|---|---|
| `photos.hero` | 840 × 1120, plus a 600 × 800 copy | **Done.** `hero.webp` for computers, `hero-600.webp` (its `small`) for phones. To swap the photo, replace both files at the same sizes. Preloaded automatically. |
| `photos.services.*` | 800 × 1000 (4:5) | One per service card. |
| `photos.looks[0..5]` | 1200 × 1500 (4:5) | **Done.** `look-N.webp`, plus `look-N-800.webp` (800 × 1000) for phones and `look-N-thumb.webp` (240 × 300). Same order as `looks.items`, whose names describe each photo. |
| `photos.instagram[0..5]` | 400 × 400 | **Done.** `ig-N.webp`, the cover of each chosen post or reel. Each tile opens its own post (`link`); no embed scripts. |
| `photos.og` | 1200 × 630 **JPG** | **Done** (`og.jpg`, cropped from the hero photo). The picture shown when the link is shared on WhatsApp/Facebook. Needs `siteUrl` set. |

Every photo has Hindi and English alt text in `content.ts`; adjust it to describe the real photo.

Every real photo (not the small look thumbnails) gets a thin ivory line a little inside its edge
(`.photo-frame` in `src/index.css`; `--frame-inset` sets the gap).

## Deploy (free)

**GitHub Pages (already set up).** `.github/workflows/deploy.yml` builds and publishes the site on every
push to `main`. One-time setup: Settings > Pages > Source: **GitHub Actions**. On a free GitHub account the
repository must be public for Pages. The site appears at `https://<username>.github.io/<repo-name>/`.

Any other static host works too. Build command `npm run build`, publish directory `dist`.

- **Netlify:** New site from Git, then the settings above.
- **Vercel:** Import project; it detects Vite.
- **Cloudflare Pages:** Framework preset "Vite" (or the settings above).

After the first deploy, put the live URL in `business.siteUrl` and deploy again.

---

## How it is built

- `src/content.ts`: all copy (`hi` and `en`), business details, prices, photos, SEO title/description.
  TypeScript fails the build if an English key is missing.
- `src/sections/`: one file per section, in page order (see `src/App.tsx`).
- `src/components/`: buttons, photo/placeholder, section heading, reveal and hairline.
- `vite.config.ts`: writes `<title>`, description, Open Graph tags, hero preload and the JSON-LD into
  `index.html` straight from `content.ts`.
- `scripts/prerender.mjs`: renders the Hindi page to static HTML at build time, so the first paint needs
  no JavaScript; React then takes over in the browser.

**Language.** Hindi by default; the toggle lives in React state only (no storage) and updates `<html lang>`.
Fonts: Tiro Devanagari Hindi / Cormorant Garamond for titles, Noto Sans Devanagari / Jost for body text.
Fonts load without blocking the first paint.

**Motion.** Headlines fade up 16px over 0.8s and the hero arch photo settles from 1.05; champagne hairlines
draw left to right as they scroll in. These are CSS-driven so the prerendered page paints instantly and works
without JavaScript. `motion` handles the bridal-looks crossfade (0.5s) and the FAQ accordion, and its
animation features load after first paint. With `prefers-reduced-motion`, nothing moves and everything is visible.

**Checked on the current build** (placeholders in place):

- Lighthouse mobile: Performance 98 to 100, Accessibility 100, Best Practices 100, SEO 100; CLS 0.
- Every text/background pair is at least 4.5:1 (form field borders and focus rings at least 3:1).
  Champagne is used only for hairlines and the diamond motif. The giant footer "Diamond" is decorative.
- No text below 16px and every tap target at least 48px at 360px wide; no horizontal scroll at 360px.
- Booking form: validates name and 10-digit Indian mobile (accepts `+91`, spaces, dashes), then opens
  `https://wa.me/91<WHATSAPP>?text=…` with name, phone, service, date and message.
