import { MessageCircle, Phone } from "lucide-react";
import { useLang } from "../lib/lang";
import { telHref, waHref } from "../lib/links";

/** Under 768px: Call and WhatsApp, always on screen. */
export function StickyBar() {
  const { t } = useLang();
  return (
    <nav aria-label={t.actions.quickContact} className="sticky-bar md:hidden">
      <a href={telHref} className="bar-btn bar-call">
        <Phone size={20} strokeWidth={1.75} aria-hidden="true" />
        {t.actions.call}
      </a>
      <a href={waHref(t.whatsappHello)} target="_blank" rel="noopener noreferrer" className="bar-btn bar-wa">
        <MessageCircle size={20} strokeWidth={1.75} aria-hidden="true" />
        {t.actions.whatsapp}
        <span className="sr-only"> {t.actions.newTab}</span>
      </a>
    </nav>
  );
}
