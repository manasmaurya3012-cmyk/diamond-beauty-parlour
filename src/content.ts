/* ============================================================================
 * Diamond Beauty Parlour: ALL site text and business details live here.
 *
 * How to edit:
 *  - Search this file for "[" to find everything still waiting for the owner.
 *  - Anything left inside [SQUARE BRACKETS] shows on the site as a dashed
 *    placeholder, so nothing invented can go live by accident.
 *  - In titles, wrap ONE word in *stars* to make it italic and maroon.
 *  - Text is under `hi` (Hindi, the default) and `en` (English). Keep both
 *    in step: TypeScript will complain if a key is missing in English.
 * ========================================================================== */

export type Lang = "hi" | "en";
export type Localized = Record<Lang, string>;

export type Photo = {
  /** Path to a WebP file in /public/photos, e.g. "/photos/hero.webp". "[PHOTOS]" = not supplied yet. */
  src: string;
  /** Optional smaller file for thumbnails (bridal looks only). */
  thumb?: string;
  /** Real pixel size of the file. Prevents the page from jumping while it loads. */
  width: number;
  height: number;
  /** Alt text, read aloud by screen readers and used by Google Images. */
  alt: Localized;
  /** What photo belongs here. Only shown on the placeholder. */
  brief: Localized;
};

export type Review = {
  /** Paste the review exactly as the customer wrote it (Instagram or Google). */
  quote: string;
  name: string;
  town: string;
};

/* ----------------------------------------------------------------------------
 * 1. Business details (same in both languages)
 * ------------------------------------------------------------------------- */
export const business = {
  name: "Diamond Beauty Parlour",
  /** 10 digits, no +91, no spaces. Example: "9876543210" */
  phone: "[PHONE]",
  /** 10 digits, no +91, no spaces. The number that receives booking messages. */
  whatsapp: "[WHATSAPP]",
  /** The live address of this website once deployed, e.g. "https://diamondbeautyparlour.in". Used for Google and link previews. */
  siteUrl: "[SITE URL]",
  /** The "Share" link of the parlour on Google Maps, e.g. "https://maps.app.goo.gl/...". */
  mapsLink: "[MAPS LINK]",
  /** What the embedded map searches for. */
  mapQuery: "Diamond Beauty Parlour, Kachhawa Road, Thathara, Varanasi, Uttar Pradesh",
  address: {
    street: "Kachhawa Road, Thathara",
    city: "Varanasi",
    state: "Uttar Pradesh",
    country: "IN",
  },
  instagram: {
    handle: "@diamondbeautyparlourr",
    url: "https://www.instagram.com/diamondbeautyparlourr/",
  },
  youtube: {
    handle: "@diamondbeautyparlour",
    url: "https://www.youtube.com/@diamondbeautyparlour",
  },

  /** "Starting from" price for each service card. Example: "₹8,000" */
  servicePrices: {
    bridal: "[PRICES]",
    party: "[PRICES]",
    hair: "[PRICES]",
    extensions: "[PRICES]",
    skin: "[PRICES]",
    threading: "[PRICES]",
  } as Record<string, string>,

  /** Price shown on each bridal package card. Example: "₹21,000" */
  packagePrices: {
    silver: "[PRICES]",
    gold: "[PRICES]",
    diamond: "[PRICES]",
  } as Record<string, string>,
  /** Which package gets the small "Most booked" label. */
  popularPackage: "gold",

  /**
   * "Why Diamond" promises. Set each to true ONLY after the owner confirms it is
   * true. Until then the line shows an "[owner to confirm]" tag. Delete a line
   * from `why.items` below (both languages) if she cannot promise it.
   */
  confirmed: {
    team: false,
    products: false,
    hygiene: false,
    trial: false,
  } as Record<string, boolean>,

  /**
   * Real reviews only, pasted from Instagram or Google. Up to three.
   * While this list is empty the site shows a clear [REVIEWS] placeholder.
   * Example: { quote: "Meri shaadi ka makeup bilkul waisa hi bana jaisa maine socha tha.", name: "Priya", town: "Varanasi" }
   */
  reviews: [] as Review[],
};

/* ----------------------------------------------------------------------------
 * 2. Photos. Put WebP files in /public/photos and replace "[PHOTOS]" with the
 *    path, e.g. photo("/photos/hero.webp", 840, 1120, ...). Width and height
 *    must be the file's real pixel size.
 *    Suggested sizes: hero 840x1120, services 800x1000, looks 1200x1500
 *    (plus a 240x300 thumb), Instagram 600x600, link preview 1200x630 JPG.
 * ------------------------------------------------------------------------- */
const photo = (
  src: string,
  width: number,
  height: number,
  alt: Localized,
  brief: Localized,
  /** Optional small file for the bridal-look thumbnails, e.g. "/photos/look-1-thumb.webp" */
  thumb?: string,
): Photo => ({ src, width, height, alt, brief, thumb });

export const photos = {
  hero: photo("[PHOTOS]", 840, 1120,
    { hi: "दुल्हन मेकअप, लाल लहंगा, Diamond Beauty Parlour वाराणसी", en: "Dulhan makeup, red lehenga, Diamond Beauty Parlour Varanasi" },
    { hi: "असली दुल्हन: लाल लहंगा, मांग टीका, कुंदन हार, हरे पौधों का बैकग्राउंड", en: "Real bride: red lehenga, maang tikka, kundan necklace, green plant backdrop" },
  ),

  /** The best bridal photo, used when the link is shared on WhatsApp or Facebook. JPG, 1200x630. */
  og: "[PHOTOS]",

  services: {
    bridal: photo("[PHOTOS]", 800, 1000,
      { hi: "ब्राइडल मेकअप, Diamond Beauty Parlour वाराणसी", en: "Bridal makeup, Diamond Beauty Parlour Varanasi" },
      { hi: "दुल्हन का क्लोज़-अप", en: "Bride close-up" },
    ),
    party: photo("[PHOTOS]", 800, 1000,
      { hi: "सगाई और पार्टी मेकअप, वाराणसी", en: "Engagement and party makeup, Varanasi" },
      { hi: "सगाई या पार्टी लुक", en: "Engagement or party look" },
    ),
    hair: photo("[PHOTOS]", 800, 1000,
      { hi: "ब्राइडल हेयर स्टाइलिंग, जूड़ा", en: "Bridal hair styling, bun" },
      { hi: "जूड़ा या चोटी", en: "Bun or braid" },
    ),
    extensions: photo("[PHOTOS]", 800, 1000,
      { hi: "हेयर एक्सटेंशन के साथ लंबी चोटी", en: "Long braid with hair extensions" },
      { hi: "एक्सटेंशन वाली चोटी", en: "Braid with extensions" },
    ),
    skin: photo("[PHOTOS]", 800, 1000,
      { hi: "फ़ेशियल और स्किन केयर, Diamond Beauty Parlour", en: "Facial and skin care, Diamond Beauty Parlour" },
      { hi: "फ़ेशियल", en: "Facial" },
    ),
    threading: photo("[PHOTOS]", 800, 1000,
      { hi: "थ्रेडिंग और वैक्सिंग, वाराणसी", en: "Threading and waxing, Varanasi" },
      { hi: "आइब्रो थ्रेडिंग", en: "Eyebrow threading" },
    ),
  } as Record<string, Photo>,

  /** Six real bridal photos, in the same order as `looks.items` below. */
  looks: [
    photo("[PHOTOS]", 1200, 1500,
      { hi: "क्लासिक लाल दुल्हन, Diamond Beauty Parlour वाराणसी", en: "Classic red bride, Diamond Beauty Parlour Varanasi" },
      { hi: "क्लासिक लाल दुल्हन", en: "Classic red bride" },
    ),
    photo("[PHOTOS]", 1200, 1500,
      { hi: "सॉफ़्ट ग्लैम दुल्हन मेकअप, वाराणसी", en: "Soft glam bridal makeup, Varanasi" },
      { hi: "सॉफ़्ट ग्लैम दुल्हन", en: "Soft glam bride" },
    ),
    photo("[PHOTOS]", 1200, 1500,
      { hi: "सगाई मेकअप लुक, वाराणसी", en: "Engagement makeup look, Varanasi" },
      { hi: "सगाई लुक", en: "Engagement look" },
    ),
    photo("[PHOTOS]", 1200, 1500,
      { hi: "रिसेप्शन मेकअप लुक, वाराणसी", en: "Reception makeup look, Varanasi" },
      { hi: "रिसेप्शन लुक", en: "Reception look" },
    ),
    photo("[PHOTOS]", 1200, 1500,
      { hi: "मेहंदी लुक, वाराणसी", en: "Mehendi look, Varanasi" },
      { hi: "मेहंदी लुक", en: "Mehendi look" },
    ),
    photo("[PHOTOS]", 1200, 1500,
      { hi: "पार्टी मेकअप लुक, वाराणसी", en: "Party makeup look, Varanasi" },
      { hi: "पार्टी लुक", en: "Party look" },
    ),
  ] as Photo[],

  /** Six stills from the best reels. Each tile links to the Instagram profile. */
  instagram: [
    photo("[PHOTOS]", 600, 600,
      { hi: "Diamond Beauty Parlour Instagram पोस्ट 1", en: "Diamond Beauty Parlour Instagram post 1" },
      { hi: "रील की फ़ोटो 1", en: "Reel still 1" },
    ),
    photo("[PHOTOS]", 600, 600,
      { hi: "Diamond Beauty Parlour Instagram पोस्ट 2", en: "Diamond Beauty Parlour Instagram post 2" },
      { hi: "रील की फ़ोटो 2", en: "Reel still 2" },
    ),
    photo("[PHOTOS]", 600, 600,
      { hi: "Diamond Beauty Parlour Instagram पोस्ट 3", en: "Diamond Beauty Parlour Instagram post 3" },
      { hi: "रील की फ़ोटो 3", en: "Reel still 3" },
    ),
    photo("[PHOTOS]", 600, 600,
      { hi: "Diamond Beauty Parlour Instagram पोस्ट 4", en: "Diamond Beauty Parlour Instagram post 4" },
      { hi: "रील की फ़ोटो 4", en: "Reel still 4" },
    ),
    photo("[PHOTOS]", 600, 600,
      { hi: "Diamond Beauty Parlour Instagram पोस्ट 5", en: "Diamond Beauty Parlour Instagram post 5" },
      { hi: "रील की फ़ोटो 5", en: "Reel still 5" },
    ),
    photo("[PHOTOS]", 600, 600,
      { hi: "Diamond Beauty Parlour Instagram पोस्ट 6", en: "Diamond Beauty Parlour Instagram post 6" },
      { hi: "रील की फ़ोटो 6", en: "Reel still 6" },
    ),
  ] as Photo[],
};

/* ----------------------------------------------------------------------------
 * 3. Search engines and link previews
 * ------------------------------------------------------------------------- */
export const seo = {
  title: "Diamond Beauty Parlour | Bridal Makeup in Varanasi, Thathara",
  description:
    "वाराणसी का ब्राइडल मेकअप और ब्यूटी पार्लर, कच्छवा रोड, ठठेरा। Bridal makeup and beauty parlour in Varanasi: bridal, hair and skin under one roof. Book on WhatsApp.",
};

/* ----------------------------------------------------------------------------
 * 4. Hindi copy (default)
 * ------------------------------------------------------------------------- */
const hi = {
  skip: "सीधे बुकिंग फ़ॉर्म पर जाएँ",
  nav: {
    home: "Diamond Beauty Parlour, सबसे ऊपर जाएँ",
    main: "मुख्य मेनू",
    links: [
      { href: "#services", label: "सेवाएँ" },
      { href: "#looks", label: "लुक्स" },
      { href: "#packages", label: "पैकेज" },
      { href: "#faq", label: "सवाल" },
      { href: "#visit", label: "पता" },
    ],
    language: "भाषा चुनें",
    call: "कॉल करें",
  },
  actions: {
    call: "कॉल करें",
    whatsapp: "WhatsApp",
    book: "WhatsApp पर बुक करें",
    quickContact: "तुरंत संपर्क",
    newTab: "(नए टैब में खुलेगा)",
  },
  /** Pre-filled message when someone taps a WhatsApp button. */
  whatsappHello: "नमस्ते Diamond Beauty Parlour! मुझे ब्राइडल मेकअप की बुकिंग के बारे में बात करनी है।",

  hero: {
    line1: "आपकी शादी,",
    line2: "आपका सबसे *खूबसूरत* रूप।",
    sentence: "वाराणसी की भरोसेमंद ब्राइडल मेकअप टीम, कच्छवा रोड, ठठेरा।",
    tagline: "वाराणसी की भरोसेमंद ब्राइडल मेकअप आर्टिस्ट",
  },

  trust: ["233K इंस्टाग्राम परिवार", "कच्छवा रोड, ठठेरा, वाराणसी", "ब्राइडल, हेयर और स्किन, एक ही छत के नीचे"],

  services: {
    title: "हमारी *सेवाएँ*",
    intro: "शादी के दिन से लेकर रोज़ की देखभाल तक, सब एक ही जगह।",
    from: "{price} से शुरू",
    /** The owner will confirm the final list. `id` links to servicePrices and photos.services. */
    items: [
      { id: "bridal", name: "ब्राइडल मेकअप", line: "शादी के दिन के लिए आपका पूरा दुल्हन लुक।" },
      { id: "party", name: "सगाई और पार्टी मेकअप", line: "सगाई, रिसेप्शन और पार्टी के लिए हल्का या भरपूर लुक।" },
      { id: "hair", name: "हेयर स्टाइलिंग", line: "जूड़ा, चोटी या खुले बाल, आपके लुक के हिसाब से।" },
      { id: "extensions", name: "हेयर एक्सटेंशन", line: "जूड़े और चोटी के लिए ज़्यादा लंबाई और घनापन।" },
      { id: "skin", name: "फ़ेशियल और स्किन केयर", line: "बड़े दिन से पहले त्वचा की तैयारी।" },
      { id: "threading", name: "थ्रेडिंग और वैक्सिंग", line: "रोज़ की देखभाल, आराम से और ध्यान से।" },
    ],
  },

  looks: {
    title: "हर दुल्हन, एक अलग *नज़र*।",
    intro: "किसी भी फ़ोटो पर टैप करें और हमारी दुल्हनों के लुक देखें।",
    show: "{name} देखें",
    ask: "यह लुक चाहिए? WhatsApp पर पूछें",
    askMessage: "नमस्ते Diamond Beauty Parlour! मुझे \"{name}\" जैसा लुक चाहिए।",
    /** Same order as photos.looks. */
    items: ["क्लासिक लाल दुल्हन", "सॉफ़्ट ग्लैम दुल्हन", "सगाई लुक", "रिसेप्शन लुक", "मेहंदी लुक", "पार्टी लुक"],
  },

  packages: {
    title: "ब्राइडल *पैकेज*",
    intro: "तीन पैकेज, ताकि आप अपने दिन और बजट के हिसाब से चुन सकें।",
    popular: "सबसे ज़्यादा बुक",
    includes: "इसमें शामिल",
    ask: "इस पैकेज के बारे में पूछें",
    askMessage: "नमस्ते Diamond Beauty Parlour! मुझे {name} ब्राइडल पैकेज के बारे में जानना है।",
    note: "तारीख़ और लुक के हिसाब से फ़ाइनल प्राइस WhatsApp पर बताएँगे।",
    /** `id` links to packagePrices. Replace each "[PRICES] ..." line with what is included. */
    items: [
      { id: "silver", name: "सिल्वर", includes: ["[PRICES] सेवा 1", "[PRICES] सेवा 2", "[PRICES] सेवा 3", "[PRICES] सेवा 4"] },
      { id: "gold", name: "गोल्ड", includes: ["[PRICES] सेवा 1", "[PRICES] सेवा 2", "[PRICES] सेवा 3", "[PRICES] सेवा 4"] },
      { id: "diamond", name: "डायमंड", includes: ["[PRICES] सेवा 1", "[PRICES] सेवा 2", "[PRICES] सेवा 3", "[PRICES] सेवा 4"] },
    ],
  },

  how: {
    title: "बुकिंग कैसे *होती* है",
    steps: [
      { title: "फ़ोटो भेजें", text: "अपना पसंदीदा लुक WhatsApp पर भेजें।" },
      { title: "तारीख़ पक्की करें", text: "तारीख़, समय और एडवांस तय करें।" },
      { title: "आइए और निखरिए", text: "पार्लर आइए, हम बाकी सँभाल लेंगे।" },
    ],
  },

  why: {
    title: "डायमंड ही *क्यों*?",
    unconfirmed: "[owner to confirm]",
    /** `id` links to business.confirmed. */
    items: [
      { id: "team", text: "ब्राइडल स्पेशलिस्ट टीम" },
      { id: "products", text: "सिर्फ़ अच्छी क्वालिटी के प्रोडक्ट्स" },
      { id: "hygiene", text: "साफ़-सफ़ाई और साफ़ औज़ार" },
      { id: "trial", text: "बड़े दिन से पहले ट्रायल लुक" },
    ],
  },

  reviews: {
    title: "दुल्हनों की *ज़ुबानी*",
    placeholder: "यहाँ Instagram या Google से एक असली रिव्यू आएगा।",
  },

  instagram: {
    title: "233K *परिवार* के साथ जुड़ें",
    cta: "Instagram पर देखें",
    tile: "Instagram पर देखें",
  },

  book: {
    title: "अपनी तारीख़ *पक्की* करें",
    line: "नाम, फ़ोन और तारीख़ भरें, WhatsApp अपने आप खुल जाएगा।",
    privacy: "आपकी जानकारी कहीं सेव नहीं होती, सीधे WhatsApp पर जाती है।",
    fields: {
      name: "आपका नाम",
      phone: "मोबाइल नंबर",
      service: "सेवा",
      date: "शादी या फ़ंक्शन की तारीख़",
      message: "कुछ और बताना हो तो लिखें",
    },
    optional: "ज़रूरी नहीं",
    choose: "चुनें",
    other: "कुछ और",
    packageOption: "ब्राइडल पैकेज: {name}",
    submit: "WhatsApp पर भेजें",
    errors: {
      name: "कृपया अपना नाम लिखें।",
      phone: "कृपया 10 अंकों का मोबाइल नंबर लिखें।",
    },
    sent: "WhatsApp खुल गया है। अगर नहीं खुला, तो",
    sentLink: "यहाँ टैप करें",
    message: {
      hello: "नमस्ते Diamond Beauty Parlour! मुझे बुकिंग करनी है।",
      name: "नाम",
      phone: "फ़ोन",
      service: "सेवा",
      date: "तारीख़",
      message: "संदेश",
    },
  },

  visit: {
    title: "हमसे *मिलिए*",
    addressLabel: "पता",
    address: "Diamond Beauty Parlour, कच्छवा रोड, ठठेरा, वाराणसी, उत्तर प्रदेश",
    hoursLabel: "खुलने का समय",
    /** Example: "रोज़ सुबह 10 से रात 8 बजे तक" */
    hours: "[OPEN HOURS]",
    directions: "रास्ता देखें",
    mapTitle: "Google Maps पर Diamond Beauty Parlour",
  },

  faq: {
    title: "आपके *सवाल*",
    items: [
      { q: "एडवांस कितना देना होता है?", a: "[ANSWER, owner to confirm]" },
      { q: "क्या ट्रायल लुक मिलता है?", a: "[ANSWER, owner to confirm]" },
      { q: "क्या घर पर आकर मेकअप होता है?", a: "[ANSWER, owner to confirm]" },
      { q: "बुकिंग कितने दिन पहले करें?", a: "[ANSWER, owner to confirm]" },
      { q: "कौन से प्रोडक्ट्स इस्तेमाल होते हैं?", a: "[ANSWER, owner to confirm]" },
    ],
  },

  footer: {
    visit: "पता",
    contact: "संपर्क",
    follow: "फ़ॉलो करें",
    made: "वाराणसी में प्यार से बनाया गया।",
  },
};

export type Copy = typeof hi;

/* ----------------------------------------------------------------------------
 * 5. English copy
 * ------------------------------------------------------------------------- */
const en: Copy = {
  skip: "Skip to the booking form",
  nav: {
    home: "Diamond Beauty Parlour, back to top",
    main: "Main menu",
    links: [
      { href: "#services", label: "Services" },
      { href: "#looks", label: "Looks" },
      { href: "#packages", label: "Packages" },
      { href: "#faq", label: "FAQ" },
      { href: "#visit", label: "Visit" },
    ],
    language: "Choose language",
    call: "Call",
  },
  actions: {
    call: "Call",
    whatsapp: "WhatsApp",
    book: "Book on WhatsApp",
    quickContact: "Quick contact",
    newTab: "(opens in a new tab)",
  },
  whatsappHello: "Hi Diamond Beauty Parlour! I'd like to talk about booking bridal makeup.",

  hero: {
    line1: "Your wedding day,",
    line2: "your most *beautiful* you.",
    sentence: "Varanasi's trusted bridal makeup team, Kachhawa Road, Thathara.",
    tagline: "Varanasi's trusted bridal makeup artist",
  },

  trust: ["233K Instagram family", "Kachhawa Road, Thathara, Varanasi", "Bridal, hair and skin under one roof"],

  services: {
    title: "What we *do*",
    intro: "From the wedding day to everyday care, all under one roof.",
    from: "Starting from {price}",
    items: [
      { id: "bridal", name: "Bridal Makeup", line: "Your complete bridal look for the wedding day." },
      { id: "party", name: "Engagement and Party Makeup", line: "Soft or full glam for engagements, receptions and parties." },
      { id: "hair", name: "Hair Styling", line: "Buns, braids or open hair, styled to your look." },
      { id: "extensions", name: "Hair Extensions", line: "Extra length and volume for buns and braids." },
      { id: "skin", name: "Facial and Skin Care", line: "Skin prep before the big day." },
      { id: "threading", name: "Threading and Waxing", line: "Everyday grooming, done gently and with care." },
    ],
  },

  looks: {
    title: "Every bride, a different *look*.",
    intro: "Tap any photo to see our brides' looks.",
    show: "Show {name}",
    ask: "Want this look? Ask on WhatsApp",
    askMessage: "Hi Diamond Beauty Parlour! I'd love a look like \"{name}\".",
    items: ["Classic Red Bride", "Soft Glam Bride", "Engagement Look", "Reception Look", "Mehendi Look", "Party Look"],
  },

  packages: {
    title: "Bridal *packages*",
    intro: "Three packages, so you can choose by your day and your budget.",
    popular: "Most booked",
    includes: "What's included",
    ask: "Ask about this package",
    askMessage: "Hi Diamond Beauty Parlour! I'd like to know about the {name} bridal package.",
    note: "We'll share the final price on WhatsApp, based on your date and look.",
    items: [
      { id: "silver", name: "Silver", includes: ["[PRICES] item 1", "[PRICES] item 2", "[PRICES] item 3", "[PRICES] item 4"] },
      { id: "gold", name: "Gold", includes: ["[PRICES] item 1", "[PRICES] item 2", "[PRICES] item 3", "[PRICES] item 4"] },
      { id: "diamond", name: "Diamond", includes: ["[PRICES] item 1", "[PRICES] item 2", "[PRICES] item 3", "[PRICES] item 4"] },
    ],
  },

  how: {
    title: "How *booking* works",
    steps: [
      { title: "Send a photo", text: "Send the look you love on WhatsApp." },
      { title: "Confirm your date", text: "We fix the date, time and advance." },
      { title: "Come and glow", text: "Come to the parlour, we'll take care of the rest." },
    ],
  },

  why: {
    title: "Why *Diamond*",
    unconfirmed: "[owner to confirm]",
    items: [
      { id: "team", text: "Bridal specialist team" },
      { id: "products", text: "Quality products only" },
      { id: "hygiene", text: "Hygiene and clean tools" },
      { id: "trial", text: "Trial look before the big day" },
    ],
  },

  reviews: {
    title: "In our brides' *words*",
    placeholder: "A real review from Instagram or Google goes here.",
  },

  instagram: {
    title: "Join our 233K *family*",
    cta: "See us on Instagram",
    tile: "See on Instagram",
  },

  book: {
    title: "Lock in your *date*",
    line: "Fill in your name, phone and date, and WhatsApp opens on its own.",
    privacy: "Nothing is saved anywhere. Your details go straight to WhatsApp.",
    fields: {
      name: "Your name",
      phone: "Mobile number",
      service: "Service",
      date: "Wedding or event date",
      message: "Anything else we should know",
    },
    optional: "optional",
    choose: "Choose",
    other: "Something else",
    packageOption: "Bridal package: {name}",
    submit: "Send on WhatsApp",
    errors: {
      name: "Please enter your name.",
      phone: "Please enter a 10 digit mobile number.",
    },
    sent: "WhatsApp is open. If it did not open,",
    sentLink: "tap here",
    message: {
      hello: "Hi Diamond Beauty Parlour! I'd like to make a booking.",
      name: "Name",
      phone: "Phone",
      service: "Service",
      date: "Date",
      message: "Message",
    },
  },

  visit: {
    title: "Come *visit*",
    addressLabel: "Address",
    address: "Diamond Beauty Parlour, Kachhawa Road, Thathara, Varanasi, Uttar Pradesh",
    hoursLabel: "Open hours",
    hours: "[OPEN HOURS]",
    directions: "Get directions",
    mapTitle: "Diamond Beauty Parlour on Google Maps",
  },

  faq: {
    title: "Your *questions*",
    items: [
      { q: "How much advance do I pay?", a: "[ANSWER, owner to confirm]" },
      { q: "Do you offer a trial look?", a: "[ANSWER, owner to confirm]" },
      { q: "Do you come home for makeup?", a: "[ANSWER, owner to confirm]" },
      { q: "How early should I book?", a: "[ANSWER, owner to confirm]" },
      { q: "Which products do you use?", a: "[ANSWER, owner to confirm]" },
    ],
  },

  footer: {
    visit: "Visit",
    contact: "Contact",
    follow: "Follow",
    made: "Made with love in Varanasi.",
  },
};

export const copy: Record<Lang, Copy> = { hi, en };
