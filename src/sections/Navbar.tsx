import { Phone } from "lucide-react";
import { Diamond } from "../components/Diamond";
import type { Lang } from "../content";
import { useLang } from "../lib/lang";
import { telHref } from "../lib/links";

function LangToggle() {
  const { lang, setLang, t } = useLang();
  const options: { value: Lang; label: string }[] = [
    { value: "hi", label: "हिंदी" },
    { value: "en", label: "EN" },
  ];
  return (
    <div role="group" aria-label={t.nav.language} className="lang-toggle">
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          lang={o.value}
          aria-pressed={lang === o.value}
          onClick={() => setLang(o.value)}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}

export function Navbar() {
  const { t } = useLang();
  return (
    <header className="sticky top-0 z-40 h-[68px] border-b border-line bg-ivory">
      <div className="wrap flex h-full items-center justify-between gap-3">
        <a href="#top" aria-label={t.nav.home} className="flex min-h-12 items-center gap-2.5" lang="en">
          <Diamond className="h-2.5 w-2.5" />
          <span className="display flex flex-col leading-none md:flex-row md:items-baseline md:gap-[0.3em]">
            <span className="text-[24px] md:text-[26px]">Diamond</span>
            <span className="text-[17px] md:text-[26px]">Beauty Parlour</span>
          </span>
        </a>

        <nav aria-label={t.nav.main} className="hidden lg:block">
          <ul className="flex items-center gap-1">
            {t.nav.links.map((l) => (
              <li key={l.href}>
                <a
                  href={l.href}
                  className="inline-flex min-h-12 items-center px-3 text-[16px] text-ink transition-colors duration-300 hover:text-maroon"
                >
                  {l.label}
                </a>
              </li>
            ))}
          </ul>
        </nav>

        <div className="flex items-center gap-2">
          <LangToggle />
          <a href={telHref} aria-label={t.nav.call} className="icon-btn">
            <Phone size={19} strokeWidth={1.75} aria-hidden="true" />
          </a>
        </div>
      </div>
    </header>
  );
}
