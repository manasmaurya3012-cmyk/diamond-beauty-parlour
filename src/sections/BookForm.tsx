import { ChevronDown } from "lucide-react";
import { useId, useRef, useState, type FormEvent } from "react";
import { PrimaryButton } from "../components/Buttons";
import { Emph } from "../components/Fill";
import { Hairline, Reveal } from "../components/Reveal";
import { useLang } from "../lib/lang";
import { fill, waHref } from "../lib/links";

type Errors = { name?: string; phone?: string };

/** Accepts "98765 43210", "+91 98765-43210", "098765..." and returns 10 digits, or null. */
function normalisePhone(raw: string): string | null {
  let digits = raw.replace(/\D/g, "");
  if (digits.length === 12 && digits.startsWith("91")) digits = digits.slice(2);
  if (digits.length === 11 && digits.startsWith("0")) digits = digits.slice(1);
  return /^[6-9]\d{9}$/.test(digits) ? digits : null;
}

/** Builds a WhatsApp message from the form and opens it. Nothing is stored. */
export function BookForm() {
  const { t, lang } = useLang();
  const f = t.book;
  const uid = useId();
  const nameRef = useRef<HTMLInputElement>(null);
  const phoneRef = useRef<HTMLInputElement>(null);
  const [errors, setErrors] = useState<Errors>({});
  const [sentUrl, setSentUrl] = useState<string | null>(null);

  const serviceOptions = [
    ...t.services.items.map((s) => s.name),
    ...t.packages.items.map((p) => fill(f.packageOption, { name: p.name })),
    f.other,
  ];

  function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    const name = String(data.get("name") ?? "").trim();
    const phone = normalisePhone(String(data.get("phone") ?? ""));
    const service = String(data.get("service") ?? "");
    const date = String(data.get("date") ?? "");
    const message = String(data.get("message") ?? "").trim();

    const next: Errors = {};
    if (!name) next.name = f.errors.name;
    if (!phone) next.phone = f.errors.phone;
    setErrors(next);
    if (next.name) return nameRef.current?.focus();
    if (next.phone) return phoneRef.current?.focus();

    const prettyDate = date
      ? new Date(`${date}T12:00:00`).toLocaleDateString(lang === "hi" ? "hi-IN" : "en-IN", {
          day: "numeric",
          month: "long",
          year: "numeric",
        })
      : "";
    const m = f.message;
    const details: [string, string][] = [
      [m.name, name],
      [m.phone, phone!],
      [m.service, service],
      [m.date, prettyDate],
      [m.message, message],
    ];
    const text = [
      m.hello,
      "",
      ...details.filter(([, value]) => value).map(([label, value]) => `${label}: ${value}`),
    ].join("\n");

    const url = waHref(text);
    setSentUrl(url);
    window.open(url, "_blank", "noopener,noreferrer");
  }

  const id = (k: string) => `${uid}-${k}`;

  return (
    <section id="book" aria-labelledby="book-title" className="section bg-blush">
      <div className="wrap grid gap-10 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-16">
        <div>
          <Reveal>
            <h2 id="book-title" className="display t-display m-0 text-balance">
              <Emph text={f.title} />
            </h2>
          </Reveal>
          <Hairline className="mt-6 w-24 md:mt-8 md:w-32" delay={150} />
          <Reveal delay={120}>
            <p className="mt-5 max-w-[34ch] text-[17px] md:mt-6 md:text-[19px]">{f.line}</p>
            <p className="muted mt-4 max-w-[38ch] text-[16px]">{f.privacy}</p>
          </Reveal>
        </div>

        <Reveal>
          <form noValidate onSubmit={onSubmit} className="panel grid gap-5 border border-line bg-ivory p-5 md:grid-cols-2 md:gap-6 md:p-10">
            <div>
              <label htmlFor={id("name")} className="field-label">
                {f.fields.name}
              </label>
              <input
                ref={nameRef}
                id={id("name")}
                name="name"
                type="text"
                autoComplete="name"
                required
                className="field"
                aria-invalid={errors.name ? true : undefined}
                aria-describedby={errors.name ? id("name-err") : undefined}
                onInput={() => errors.name && setErrors((p) => ({ ...p, name: undefined }))}
              />
              {errors.name && (
                <p id={id("name-err")} className="mt-2 text-[16px] font-medium text-maroon">
                  {errors.name}
                </p>
              )}
            </div>

            <div>
              <label htmlFor={id("phone")} className="field-label">
                {f.fields.phone}
              </label>
              <input
                ref={phoneRef}
                id={id("phone")}
                name="phone"
                type="tel"
                inputMode="tel"
                autoComplete="tel-national"
                required
                placeholder="98765 43210"
                className="field"
                aria-invalid={errors.phone ? true : undefined}
                aria-describedby={errors.phone ? id("phone-err") : undefined}
                onInput={() => errors.phone && setErrors((p) => ({ ...p, phone: undefined }))}
              />
              {errors.phone && (
                <p id={id("phone-err")} className="mt-2 text-[16px] font-medium text-maroon">
                  {errors.phone}
                </p>
              )}
            </div>

            <div>
              <label htmlFor={id("service")} className="field-label">
                {f.fields.service}
              </label>
              <div className="relative">
                <select id={id("service")} name="service" className="field" defaultValue="">
                  <option value="">{f.choose}</option>
                  {serviceOptions.map((o) => (
                    <option key={o} value={o}>
                      {o}
                    </option>
                  ))}
                </select>
                <ChevronDown
                  size={20}
                  strokeWidth={1.75}
                  aria-hidden="true"
                  className="pointer-events-none absolute top-1/2 right-4 -translate-y-1/2 text-muted"
                />
              </div>
            </div>

            <div>
              <label htmlFor={id("date")} className="field-label">
                {f.fields.date}
              </label>
              <input id={id("date")} name="date" type="date" className="field" />
            </div>

            <div className="md:col-span-2">
              <label htmlFor={id("message")} className="field-label">
                {f.fields.message} <span className="muted font-normal">({f.optional})</span>
              </label>
              <textarea id={id("message")} name="message" rows={3} className="field" />
            </div>

            <div className="md:col-span-2">
              <PrimaryButton type="submit">{f.submit}</PrimaryButton>
              <p role="status" className="mt-4 text-[16px]">
                {sentUrl && (
                  <>
                    {f.sent}{" "}
                    <a href={sentUrl} target="_blank" rel="noopener noreferrer" className="font-medium text-maroon underline underline-offset-4">
                      {f.sentLink}
                    </a>
                    .
                  </>
                )}
              </p>
            </div>
          </form>
        </Reveal>
      </div>
    </section>
  );
}
