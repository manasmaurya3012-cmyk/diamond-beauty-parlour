import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, type Plugin } from "vite";
import { business, photos, seo } from "./src/content.ts";
import { isPlaceholder } from "./src/lib/placeholder.ts";

const esc = (s: string) =>
  s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

/**
 * Writes <title>, meta description, Open Graph, the hero preload and the
 * BeautySalon JSON-LD into index.html, straight from src/content.ts.
 * Anything still in [BRACKETS] is left out, so the tags stay valid until the
 * owner fills it in.
 */
function headFromContent(): Plugin {
  let base = "/";
  /** "/photos/x.webp" -> "/diamond-beauty-parlour/photos/x.webp" when served from a sub-folder */
  const withBase = (path: string) => (path.startsWith("/") ? base.replace(/\/$/, "") + path : path);
  return {
    name: "dbp-head-from-content",
    configResolved(config) {
      base = config.base;
    },
    transformIndexHtml(html) {
      const site = isPlaceholder(business.siteUrl) ? null : business.siteUrl.replace(/\/$/, "");
      const phoneOk = /^\d{10}$/.test(business.phone);
      const heroOk = !isPlaceholder(photos.hero.src);
      const ogOk = !isPlaceholder(photos.og) && site;

      const tags = [
        `<title>${esc(seo.title)}</title>`,
        `<meta name="description" content="${esc(seo.description)}" />`,
        `<meta property="og:type" content="website" />`,
        `<meta property="og:site_name" content="${esc(business.name)}" />`,
        `<meta property="og:title" content="${esc(seo.title)}" />`,
        `<meta property="og:description" content="${esc(seo.description)}" />`,
        `<meta property="og:locale" content="hi_IN" />`,
        `<meta property="og:locale:alternate" content="en_IN" />`,
      ];
      if (site) {
        tags.push(`<link rel="canonical" href="${esc(site)}/" />`, `<meta property="og:url" content="${esc(site)}/" />`);
      }
      if (ogOk) {
        tags.push(
          `<meta property="og:image" content="${esc(site + photos.og)}" />`,
          `<meta property="og:image:alt" content="${esc(photos.hero.alt.en)}" />`,
          `<meta name="twitter:card" content="summary_large_image" />`,
        );
      }
      if (heroOk) {
        tags.push(`<link rel="preload" as="image" href="${esc(withBase(photos.hero.src))}" fetchpriority="high" />`);
      }

      const jsonLd = {
        "@context": "https://schema.org",
        "@type": "BeautySalon",
        name: business.name,
        address: {
          "@type": "PostalAddress",
          streetAddress: business.address.street,
          addressLocality: business.address.city,
          addressRegion: business.address.state,
          addressCountry: business.address.country,
        },
        areaServed: business.address.city,
        openingHours: business.openingHours,
        priceRange: business.priceRange,
        sameAs: [business.instagram.url, business.youtube.url],
        ...(phoneOk && { telephone: `+91${business.phone}` }),
        ...(site && { url: `${site}/` }),
        ...(site && heroOk && { image: site + photos.hero.src }),
        ...(!isPlaceholder(business.mapsLink) && { hasMap: business.mapsLink }),
      };
      tags.push(
        `<script type="application/ld+json">${JSON.stringify(jsonLd).replace(/</g, "\\u003c")}</script>`,
      );

      return html.replace("<!--head-->", tags.join("\n    "));
    },
  };
}

export default defineConfig({
  // "/" for Netlify, Vercel, Cloudflare Pages or a custom domain. The GitHub Pages
  // workflow sets BASE_PATH=/<repo-name>/ because that site lives in a sub-folder.
  base: process.env.BASE_PATH || "/",
  plugins: [react(), tailwindcss(), headFromContent()],
});
