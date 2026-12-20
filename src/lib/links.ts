import { business } from "../content";

/** Fill {tokens} in a template string. */
export const fill = (template: string, vars: Record<string, string>) =>
  template.replace(/\{(\w+)\}/g, (_, key: string) => vars[key] ?? "");

export const telHref = `tel:+91${business.phone}`;

/** wa.me link with a prefilled, URL-encoded message. */
export const waHref = (text: string) =>
  `https://wa.me/91${business.whatsapp}?text=${encodeURIComponent(text)}`;

/** "9876543210" -> "+91 98765 43210". Placeholders pass through untouched. */
export const formatPhone = (phone: string) =>
  /^\d{10}$/.test(phone) ? `+91 ${phone.slice(0, 5)} ${phone.slice(5)}` : phone;

export const mapEmbedSrc = `https://maps.google.com/maps?q=${encodeURIComponent(business.mapQuery)}&z=16&output=embed`;
