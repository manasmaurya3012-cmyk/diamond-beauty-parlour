import { Instagram, Youtube } from "lucide-react";
import { DiamondDivider } from "../components/Diamond";
import { Fill } from "../components/Fill";
import { business } from "../content";
import { useLang } from "../lib/lang";
import { formatPhone, telHref, waHref } from "../lib/links";

export function Footer() {
  const { t } = useLang();
  const linkCls =
    "inline-flex min-h-12 items-center gap-2.5 text-[17px] underline decoration-transparent underline-offset-4 transition-colors duration-300 hover:decoration-maroon";

  return (
    <footer className="overflow-hidden bg-ivory pt-16 md:pt-24">
      <div className="wrap">
        <DiamondDivider />
        <div className="grid gap-8 pt-12 md:grid-cols-3 md:gap-10 md:pt-16">
          <div>
            <p className="muted m-0 text-[16px]">{t.footer.visit}</p>
            <address className="mt-2 max-w-[28ch] text-[17px] not-italic">{t.visit.address}</address>
          </div>
          <div>
            <p className="muted m-0 text-[16px]">{t.footer.contact}</p>
            <ul className="mt-1">
              <li>
                <a href={telHref} className={linkCls}>
                  <Fill text={formatPhone(business.phone)} />
                </a>
              </li>
              <li>
                <a href={waHref(t.whatsappHello)} target="_blank" rel="noopener noreferrer" className={linkCls}>
                  WhatsApp
                </a>
              </li>
            </ul>
          </div>
          <div>
            <p className="muted m-0 text-[16px]">{t.footer.follow}</p>
            <ul className="mt-1">
              <li>
                <a href={business.instagram.url} target="_blank" rel="noopener noreferrer" className={linkCls}>
                  <Instagram size={18} strokeWidth={1.6} aria-hidden="true" />
                  Instagram <span className="muted">{business.instagram.handle}</span>
                </a>
              </li>
              <li>
                <a href={business.youtube.url} target="_blank" rel="noopener noreferrer" className={linkCls}>
                  <Youtube size={18} strokeWidth={1.6} aria-hidden="true" />
                  YouTube <span className="muted">{business.youtube.handle}</span>
                </a>
              </li>
            </ul>
          </div>
        </div>
        <p className="muted mt-12 text-[16px] md:mt-16">{t.footer.made}</p>
      </div>
      <svg className="footer-giant mt-8 md:mt-10" viewBox="0 0 372 68" aria-hidden="true" focusable="false">
        <text x="186" y="81.5" fontSize="100" textAnchor="middle">
          Diamond
        </text>
      </svg>
    </footer>
  );
}
