import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, type Plugin } from "vite";
import { business, photos, seo } from "./src/content.ts";
import { isPlaceholder } from "./src/lib/placeholder.ts";

const esc = (s: string) =>
  s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

/**
 * Writes <title>, meta description, Open Graph, the Search Console tag and the
 * BeautySalon JSON-LD into index.html, and emits sitemap.xml, straight from src/content.ts.
 * Anything still in [BRACKETS] is left out, so the tags stay valid until the
 * owner fills it in.
 */
function headFromContent(): Plugin {
  return {
    name: "dbp-head-from-content",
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
          `<meta property="og:image:width" content="1200" />`,
          `<meta property="og:image:height" content="630" />`,
          `<meta property="og:image:alt" content="${esc(photos.hero.alt.en)}" />`,
          `<meta name="twitter:card" content="summary_large_image" />`,
        );
      }
      // No hero preload here: React already writes one (with the same srcset)
      // at the top of the prerendered page, because the hero <img> has fetchPriority="high".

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
          postalCode: business.geo.postalCode,
        },
        geo: { "@type": "GeoCoordinates", latitude: business.geo.latitude, longitude: business.geo.longitude },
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

      if (business.googleSiteVerification) {
        tags.push(`<meta name="google-site-verification" content="${esc(business.googleSiteVerification)}" />`);
      }

      return html.replace("<!--head-->", tags.join("\n    "));
    },
    /** sitemap.xml next to index.html, to submit in Google Search Console. */
    generateBundle() {
      if (isPlaceholder(business.siteUrl)) return;
      const site = business.siteUrl.replace(/\/$/, "");
      const today = new Date().toISOString().slice(0, 10);
      this.emitFile({
        type: "asset",
        fileName: "sitemap.xml",
        source: `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>${esc(site)}/</loc><lastmod>${today}</lastmod></url>\n</urlset>\n`,
      });
    },
  };
}

export default defineConfig({
  // "/" for Netlify, Vercel, Cloudflare Pages or a custom domain. The GitHub Pages
  // workflow sets BASE_PATH=/<repo-name>/ because that site lives in a sub-folder.
  base: process.env.BASE_PATH || "/",
  plugins: [react(), tailwindcss(), headFromContent()],
});
