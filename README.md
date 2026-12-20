# Diamond Beauty Parlour website

A one-page, mobile-first site for Diamond Beauty Parlour (Kachhawa Road, Thathara, Varanasi).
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

| Placeholder | Where in `content.ts` | Notes |
|---|---|---|
| `[PHONE]` | `business.phone` | 10 digits, no +91. Used by every Call button, the footer and Google data. |
| `[WHATSAPP]` | `business.whatsapp` | 10 digits, no +91. Every WhatsApp button and the booking form send here. |
| `[OPEN HOURS]` | `visit.hours`, in **both** `hi` and `en` | e.g. `रोज़ सुबह 10 से रात 8 बजे तक` / `Daily, 10am to 8pm` |
| `[MAPS LINK]` | `business.mapsLink` | The parlour's Google Maps "Share" link. Powers "Get directions". |
| `[PRICES]` | `business.servicePrices`, `business.packagePrices`, and each package's `includes` list (both languages) | Write prices as you want them shown, e.g. `₹8,000`. |
| `[REVIEWS]` | `business.reviews` | Up to three **real** reviews pasted from Instagram or Google. No stars. |
| `[PHOTOS]` | `photos` (see below) | Real Diamond Beauty Parlour photos only, never stock photos. |
| `[ANSWER, owner to confirm]` | `faq.items[].a`, both languages | One answer per question. |
| `[owner to confirm]` | `business.confirmed` | Set each "Why Diamond" promise to `true` only once the owner confirms it. Delete any she cannot promise (from `why.items` in both languages). |
| `[SITE URL]` | `business.siteUrl` | The live address once deployed. Turns on the canonical URL, link-preview image and URL in Google's business data. |

Also ask the owner to confirm the **six services** (`services.items`) and the **six look names** (`looks.items`).

Until phone, site URL and maps link are filled in, they are simply left out of the Google
structured data (`BeautySalon` JSON-LD) so it stays valid. They appear automatically once filled.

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
| `photos.hero` | 840 × 1120 | Bride in a red lehenga, maang tikka, kundan necklace, green plant backdrop, soft light. Preloaded automatically. |
| `photos.services.*` | 800 × 1000 (4:5) | One per service card. |
| `photos.looks[0..5]` | 1200 × 1500 (4:5) | Same order as `looks.items`. Optional `thumb` at 240 × 300 keeps thumbnails light. |
| `photos.instagram[0..5]` | 600 × 600 | Stills from the best reels. Each links to the profile (no embed scripts). |
| `photos.og` | 1200 × 630 **JPG** | The picture shown when the link is shared on WhatsApp/Facebook. Needs `siteUrl` set. |

Every photo has Hindi and English alt text in `content.ts`; adjust it to describe the real photo.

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
