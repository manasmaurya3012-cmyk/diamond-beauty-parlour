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
  /** Optional smaller copy for phones (hero only): its path and real pixel width. */
  small?: { src: string; width: number };
  /** With `small`: how wide the photo shows on screen, so phones pick the smaller file. */
  sizes?: string;
  /** Instagram tiles only: the post or reel the tile opens. */
  link?: string;
};

export type Review = {
  /** Paste the review exactly as the customer wrote it (Instagram or Google). */
  quote: string;
  /** First name and initial, as on the review. */
  name: string;
  source: "Google" | "Instagram";
  /** The review itself, so anyone can check it. */
  link: string;
};

/* ----------------------------------------------------------------------------
 * 1. Business details (same in both languages)
 * ------------------------------------------------------------------------- */
export const business = {
  name: "Diamond Beauty Parlour",
  /** 10 digits, no +91, no spaces. Example: "9876543210" */
  phone: "9935572639",
  /** 10 digits, no +91, no spaces. The number that receives booking messages. */
  whatsapp: "9935572639",
  /** The live address of this website once deployed, e.g. "https://diamondbeautyparlour.in". Used for Google and link previews. */
  siteUrl: "https://manasmaurya3012-cmyk.github.io/diamond-beauty-parlour",
  /** The "Share" link of the parlour on Google Maps, e.g. "https://maps.app.goo.gl/...". */
  mapsLink: "https://maps.app.goo.gl/U1176HGpthR3krz29?g_st=ac",
  /**
   * The Google Maps listing that mapsLink opens ("Diamond beauty parlour Kachhwa Road,
   * Kachhawa Rd, Thatra, UP 221313", pin at 25.268775,82.7131972). The embedded map shows
   * this listing, so the pin carries the parlour's name, address and Google reviews.
   */
  mapCid: "18294366171259682691",
  /** The listing's pin and PIN code, for Google's structured data. */
  geo: { latitude: 25.268775, longitude: 82.7131972, postalCode: "221313" },
  /**
   * Google Search Console: paste only the content="..." value of the
   * <meta name="google-site-verification"> tag it gives. Empty = no tag.
   */
  googleSiteVerification: "",
  address: {
    street: "Kachhwa Road, Thathara",
    city: "Varanasi",
    state: "Uttar Pradesh",
    country: "IN",
  },
  /** For Google's business data. */
  openingHours: "Mo-Su 07:00-21:00",
  priceRange: "₹500 - ₹25,000",
  instagram: {
    handle: "@diamondbeautyparlourr",
    url: "https://www.instagram.com/diamondbeautyparlourr/",
  },
  youtube: {
    handle: "@diamondbeautyparlour",
    url: "https://www.youtube.com/@diamondbeautyparlour",
  },

  /** "Starting from" price for each service card. */
  servicePrices: {
    bridal: "₹8,000",
    party: "₹1,000",
    engagement: "₹2,500",
    hair: "₹500",
    skin: "₹500",
    waxing: "₹600",
    nails: "₹500",
    mehandi: "₹1,000",
  } as Record<string, string>,

  /** Price shown on each bridal package card. */
  packagePrices: {
    classic: "₹8,000",
    silver: "₹10,000",
    gold: "₹12,000",
    diamond: "₹13,000",
    bodycare: "₹16,000",
    bodypolish: "₹18,000",
    royal: "₹25,000",
  } as Record<string, string>,
  /** Which package gets the small "Most popular" label. */
  popularPackage: "diamond",

  /**
   * Real reviews only, pasted from Instagram or Google, word for word. Up to three.
   * While this list is empty the site shows a clear [REVIEWS] placeholder.
   */
  reviews: [
    {
      quote: "Very nice hair cutting. I'm happy, have great experience. Must visit.",
      name: "Amrita G.",
      source: "Google",
      link: "https://goo.gl/maps/uHUNTC2V5p8VUuv18",
    },
    {
      quote: "Yaha class aur service dono ke liye best h. Impression mst h.",
      name: "Aachal K.",
      source: "Google",
      link: "https://goo.gl/maps/19e82R1KoNLhTcnu9",
    },
  ] as Review[],

  /** A customer's spoken review on Instagram. Shown as a cover that opens the reel (no embed). */
  videoReview: {
    link: "https://www.instagram.com/reel/DfB8dzCxEZX/",
    cover: "/photos/review-video.webp",
  } as { link: string; cover: string } | null,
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

/**
 * A bridal look: /photos/look-N.webp (1200x1500), look-N-800.webp (800x1000) for
 * phones and look-N-thumb.webp (240x300). The big photo is 510px wide on computers
 * and the screen width minus 66px below 1024px.
 */
const look = (n: number, alt: Localized, brief: Localized): Photo => ({
  ...photo(`/photos/look-${n}.webp`, 1200, 1500, alt, brief, `/photos/look-${n}-thumb.webp`),
  small: { src: `/photos/look-${n}-800.webp`, width: 800 },
  sizes: "(min-width: 1024px) 510px, calc(100vw - 66px)",
});

/** An Instagram tile: /photos/ig-N.webp (400x400, the post's cover photo) linking to that post. */
const igTile = (n: number, link: string, alt: Localized): Photo => ({
  ...photo(`/photos/ig-${n}.webp`, 400, 400, alt, alt),
  link,
});

export const photos = {
  hero: {
    ...photo("/photos/hero.webp", 840, 1120,
      { hi: "मरून लहंगे, मांग टीके और कुंदन हार में दुल्हन, Diamond Beauty Parlour वाराणसी का ब्राइडल मेकअप", en: "Bride in a maroon lehenga, maang tikka and kundan necklace: bridal makeup by Diamond Beauty Parlour, Varanasi" },
      { hi: "असली दुल्हन: लाल लहंगा, मांग टीका, कुंदन हार, हरे पौधों का बैकग्राउंड", en: "Real bride: red lehenga, maang tikka, kundan necklace, green plant backdrop" },
    ),
    /** The same photo at 600x800 for phones. The arch is at most 300px wide below 1024px, 420px above. */
    small: { src: "/photos/hero-600.webp", width: 600 },
    sizes: "(min-width: 1024px) 420px, 300px",
  } as Photo,

  /** The best bridal photo, used when the link is shared on WhatsApp or Facebook. JPG, 1200x630. */
  og: "/photos/og.jpg",

  services: {
    /** Same photo as bridal look 3. Cards are at most 253px wide; phones get the 400px copy. */
    bridal: {
      ...photo("/photos/look-3-800.webp", 800, 1000,
        { hi: "ब्राइडल मेकअप: लाल लहंगे और हरे कुंदन हार में दुल्हन, Diamond Beauty Parlour वाराणसी", en: "Bridal makeup: bride in a red lehenga with a green kundan necklace, Diamond Beauty Parlour, Varanasi" },
        { hi: "दुल्हन का क्लोज़-अप", en: "Bride close-up" },
      ),
      small: { src: "/photos/service-bridal-400.webp", width: 400 },
      sizes: "(min-width: 1024px) 260px, 45vw",
    } as Photo,
    party: {
      ...photo("/photos/service-party.webp", 800, 1000,
        { hi: "पार्टी मेकअप: बैंगनी लहंगे और चांदबाली झुमकों में, Diamond Beauty Parlour वाराणसी", en: "Party makeup: purple lehenga and chandbali earrings, Diamond Beauty Parlour, Varanasi" },
        { hi: "पार्टी लुक", en: "Party look" },
      ),
      small: { src: "/photos/service-party-400.webp", width: 400 },
      sizes: "(min-width: 1024px) 260px, 45vw",
    } as Photo,
    engagement: {
      ...photo("/photos/service-engagement.webp", 800, 1000,
        { hi: "सगाई मेकअप: मिंट ग्रीन साड़ी, मांग टीका और डायमंड हार, Diamond Beauty Parlour वाराणसी", en: "Engagement makeup: mint green saree, maang tikka and diamond necklace, Diamond Beauty Parlour, Varanasi" },
        { hi: "सगाई लुक, दुपट्टा सेटिंग", en: "Engagement look, dupatta setting" },
      ),
      small: { src: "/photos/service-engagement-400.webp", width: 400 },
      sizes: "(min-width: 1024px) 260px, 45vw",
    } as Photo,
    hair: {
      ...photo("/photos/service-hair.webp", 800, 1000,
        { hi: "हेयर स्टाइलिंग: लाल गुलाब का जूड़ा और सफ़ेद फूलों से सजी लंबी चोटी, Diamond Beauty Parlour वाराणसी", en: "Hair styling: red rose bun and a long braid dressed in white flowers, Diamond Beauty Parlour, Varanasi" },
        { hi: "फ़्लोरल जूड़ा या गजरा", en: "Floral bun or gajra" },
      ),
      small: { src: "/photos/service-hair-400.webp", width: 400 },
      sizes: "(min-width: 1024px) 260px, 45vw",
    } as Photo,
    skin: photo("[PHOTOS]", 800, 1000,
      { hi: "फ़ेशियल और स्किन केयर, Diamond Beauty Parlour", en: "Facial and skin care, Diamond Beauty Parlour" },
      { hi: "फ़ेशियल", en: "Facial" },
    ),
    waxing: photo("[PHOTOS]", 800, 1000,
      { hi: "वैक्सिंग और बॉडी केयर, Diamond Beauty Parlour", en: "Waxing and body care, Diamond Beauty Parlour" },
      { hi: "बॉडी केयर", en: "Body care" },
    ),
    nails: {
      ...photo("/photos/service-nails.webp", 800, 1000,
        { hi: "नेल आर्ट: सफ़ेद फ़्रेंच टिप, गोल्ड लाइन, ग्लिटर और स्टोन वाले नेल्स, Diamond Beauty Parlour वाराणसी", en: "Nail art: white French tips with gold lines, glitter and stones, Diamond Beauty Parlour, Varanasi" },
        { hi: "नेल आर्ट", en: "Nail art" },
      ),
      small: { src: "/photos/service-nails-400.webp", width: 400 },
      sizes: "(min-width: 1024px) 260px, 45vw",
    } as Photo,
    mehandi: photo("[PHOTOS]", 800, 1000,
      { hi: "दुल्हन की मेहंदी डिज़ाइन, वाराणसी", en: "Bridal mehandi design, Varanasi" },
      { hi: "मेहंदी डिज़ाइन", en: "Mehandi design" },
    ),
  } as Record<string, Photo>,

  /** Six real bridal photos, in the same order as `looks.items` below. */
  looks: [
    look(1,
      { hi: "लाल लहंगे और गजरे वाली चोटी में दो दुल्हनें, Diamond Beauty Parlour वाराणसी", en: "Two brides in red lehengas with gajra braids, Diamond Beauty Parlour, Varanasi" },
      { hi: "दो दुल्हनें, लाल लहंगा", en: "Two brides, red lehengas" },
    ),
    look(2,
      { hi: "मरून वेलवेट लहंगे और लंबी गजरा चोटी में दुल्हन, Diamond Beauty Parlour वाराणसी", en: "Bride in a maroon velvet lehenga with a long gajra braid, Diamond Beauty Parlour, Varanasi" },
      { hi: "मरून वेलवेट, गजरा चोटी", en: "Maroon velvet, gajra braid" },
    ),
    look(3,
      { hi: "लाल लहंगे और हरे कुंदन हार में दुल्हन, Diamond Beauty Parlour वाराणसी", en: "Bride in a red lehenga with a green kundan necklace, Diamond Beauty Parlour, Varanasi" },
      { hi: "लाल लहंगा, हरा कुंदन", en: "Red lehenga, green kundan" },
    ),
    look(4,
      { hi: "मरून वेलवेट लहंगे, पोल्की हार और गजरा जूड़े में दुल्हन, Diamond Beauty Parlour वाराणसी", en: "Bride in a maroon velvet lehenga with a polki necklace and gajra bun, Diamond Beauty Parlour, Varanasi" },
      { hi: "पोल्की हार, गजरा जूड़ा", en: "Polki necklace, gajra bun" },
    ),
    look(5,
      { hi: "माथा पट्टी और मरून लहंगे में दुल्हन, Diamond Beauty Parlour वाराणसी", en: "Bride with a matha patti and maroon lehenga, Diamond Beauty Parlour, Varanasi" },
      { hi: "माथा पट्टी, मरून लहंगा", en: "Matha patti, maroon lehenga" },
    ),
    look(6,
      { hi: "लाल लहंगे और गुलाबी दुपट्टे में मुस्कुराती दुल्हन, Diamond Beauty Parlour वाराणसी", en: "Smiling bride in a red lehenga and pink dupatta, Diamond Beauty Parlour, Varanasi" },
      { hi: "लाल लहंगा, गुलाबी दुपट्टा", en: "Red lehenga, pink dupatta" },
    ),
  ] as Photo[],

  /** Six stills from the best reels. Each tile links to the Instagram profile. */
  instagram: [
    igTile(1, "https://www.instagram.com/p/DgU6EnOp8Wh/", { hi: "Diamond Beauty Parlour Instagram पोस्ट 1", en: "Diamond Beauty Parlour Instagram post 1" }),
    igTile(2, "https://www.instagram.com/reel/DfmlO0uxZoZ/", { hi: "Diamond Beauty Parlour Instagram रील 2", en: "Diamond Beauty Parlour Instagram reel 2" }),
    igTile(3, "https://www.instagram.com/p/DaCr5b3CaSS/?img_index=3", { hi: "Diamond Beauty Parlour Instagram पोस्ट 3", en: "Diamond Beauty Parlour Instagram post 3" }),
    igTile(4, "https://www.instagram.com/p/DhDNCuhxmwB/", { hi: "Diamond Beauty Parlour Instagram पोस्ट 4", en: "Diamond Beauty Parlour Instagram post 4" }),
    igTile(5, "https://www.instagram.com/reel/DhHxZoUxSas/", { hi: "Diamond Beauty Parlour Instagram रील 5", en: "Diamond Beauty Parlour Instagram reel 5" }),
    igTile(6, "https://www.instagram.com/reel/DhJzFgOxEZ8/", { hi: "Diamond Beauty Parlour Instagram रील 6", en: "Diamond Beauty Parlour Instagram reel 6" }),
  ] as Photo[],
};

/* ----------------------------------------------------------------------------
 * 3. Search engines and link previews
 * ------------------------------------------------------------------------- */
export const seo = {
  title: "Diamond Beauty Parlour | Bridal Makeup in Varanasi, Thathara",
  description:
    "वाराणसी का ब्राइडल मेकअप और ब्यूटी पार्लर, कच्छवा रोड, ठठरा। Bridal makeup and beauty parlour in Varanasi: bridal, hair and skin under one roof. Book on WhatsApp.",
};

/* ----------------------------------------------------------------------------
 * 4. Hindi copy (default)
 * ------------------------------------------------------------------------- */
const hi = {
  /** Shown in a photo slot until the owner sends that photo. */
  photoMissing: "फ़ोटो अभी उपलब्ध नहीं है",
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
    sentence: "वाराणसी की भरोसेमंद ब्राइडल मेकअप टीम, कच्छवा रोड, ठठरा।",
    tagline: "वाराणसी की भरोसेमंद ब्राइडल मेकअप आर्टिस्ट",
  },

  trust: ["233K इंस्टाग्राम परिवार", "कच्छवा रोड, ठठरा, वाराणसी", "ब्राइडल, हेयर और स्किन, एक ही छत के नीचे"],

  services: {
    title: "हमारी *सेवाएँ*",
    intro: "शादी के दिन से लेकर रोज़ की देखभाल तक, सब एक ही जगह।",
    from: "{price} से शुरू",
    more: "और भी कई सेवाएँ हैं।",
    ask: "WhatsApp पर पूछें",
    askMessage: "नमस्ते Diamond Beauty Parlour! मुझे आपकी सेवाओं के बारे में जानना है।",
    /**
     * `id` links to servicePrices and photos.services. When a card has a photo,
     * `line` describes that photo; without one it lists what the service covers.
     */
    items: [
      { id: "bridal", name: "ब्राइडल मेकअप", line: "लाल लहंगा, हरा कुंदन हार, मांग टीका और नथ के साथ पूरा ब्राइडल लुक।" },
      { id: "party", name: "पार्टी मेकअप", line: "बैंगनी लहंगा, बड़े चांदबाली झुमके और सॉफ़्ट ग्लैम मेकअप।" },
      { id: "engagement", name: "सगाई लुक", line: "मिंट ग्रीन साड़ी, मांग टीका, डायमंड हार और खुले घुंघराले बाल।" },
      { id: "hair", name: "हेयर स्टाइलिंग", line: "लाल गुलाब का जूड़ा और सफ़ेद फूलों से सजी लंबी चोटी।" },
      { id: "skin", name: "फ़ेशियल और स्किन केयर", line: "डायमंड या गोल्ड ग्लो फ़ेशियल, ब्लीच, क्लीनअप और डी-टैन।" },
      { id: "waxing", name: "वैक्सिंग और बॉडी केयर", line: "फ़ुल बॉडी वैक्स, हाथ और पैर की वैक्स, बॉडी पॉलिशिंग और मसाज।" },
      { id: "nails", name: "नेल आर्ट और एक्सटेंशन", line: "सफ़ेद फ़्रेंच टिप, गोल्ड लाइन, ग्लिटर और स्टोन वाले नेल्स।" },
      { id: "mehandi", name: "मेहंदी", line: "दुल्हन और त्योहारों के लिए ऑर्गेनिक मेहंदी डिज़ाइन।" },
    ],
  },

  looks: {
    title: "हर दुल्हन, एक अलग *नज़र*।",
    intro: "किसी भी फ़ोटो पर टैप करें और हमारी दुल्हनों के लुक देखें।",
    show: "{name} देखें",
    ask: "यह लुक चाहिए? WhatsApp पर पूछें",
    askMessage: "नमस्ते Diamond Beauty Parlour! मुझे \"{name}\" जैसा लुक चाहिए।",
    /** Same order as photos.looks. */
    items: ["दो दुल्हनें, लाल लहंगा", "मरून वेलवेट, गजरा चोटी", "लाल लहंगा, हरा कुंदन", "पोल्की हार, गजरा जूड़ा", "माथा पट्टी, मरून लहंगा", "लाल लहंगा, गुलाबी दुपट्टा"],
  },

  packages: {
    title: "ब्राइडल *पैकेज*",
    intro: "सात पैकेज, ताकि आप अपने दिन और बजट के हिसाब से चुन सकें।",
    popular: "सबसे लोकप्रिय",
    includes: "इसमें शामिल",
    ask: "इस पैकेज के बारे में पूछें",
    askMessage: "नमस्ते Diamond Beauty Parlour! मुझे {name} ब्राइडल पैकेज ({price}) के बारे में जानना है।",
    note: "फ़ाइनल प्राइस HD या एयरब्रश मेकअप, बालों की लंबाई और वेन्यू की जगह पर निर्भर करता है।",
    /** `id` links to packagePrices. `note` shows under the list (leave "" for none). */
    items: [
      {
        id: "classic",
        name: "क्लासिक ऑफ़र",
        includes: ["ब्राइडल मेकअप", "लहंगा और ज्वेलरी ऑफ़र में शामिल", "टेम्पररी नेल्स"],
        note: "इसमें प्री-ब्राइडल सर्विस शामिल नहीं है।",
      },
      {
        id: "silver",
        name: "सिल्वर",
        includes: [
          "ब्राइडल मेकअप",
          "लहंगा और ज्वेलरी ऑफ़र में शामिल",
          "ब्राइडल ब्लीच और ब्राइडल फ़ेशियल",
          "थ्रेडिंग और फ़ेशियल हेयर रिमूवल",
          "हेयर कटिंग",
          "हैंड वैक्स, मसाज और अंडरआर्म्स वैक्स",
          "हाफ़ लेग वैक्स और मसाज",
          "टेम्पररी नेल्स",
        ],
        note: "",
      },
      {
        id: "gold",
        name: "गोल्ड",
        includes: [
          "ब्राइडल मेकअप",
          "हैंड वैक्स, हैंड क्लींज़िंग और हैंड पॉलिशिंग",
          "ब्राइडल फ़ेशियल और ब्राइडल ब्लीच",
          "थ्रेडिंग और फ़ेशियल हेयर रिमूवल",
          "हेयर कटिंग और ट्रिमिंग",
          "टेम्पररी नेल्स",
        ],
        note: "लहंगा और ज्वेलरी ऑप्शनल हैं।",
      },
      {
        id: "diamond",
        name: "डायमंड",
        includes: [
          "ब्राइडल मेकअप",
          "फ़ुल बॉडी वैक्स",
          "हैंड क्लींज़िंग और पॉलिशिंग",
          "ब्राइडल फ़ेशियल और ब्राइडल ब्लीच",
          "थ्रेडिंग और फ़ेशियल हेयर रिमूवल",
          "हेयर कटिंग और ट्रिमिंग",
          "टेम्पररी नेल्स",
        ],
        note: "लहंगा और ज्वेलरी ऑप्शनल हैं।",
      },
      {
        id: "bodycare",
        name: "बॉडी केयर",
        includes: [
          "ब्राइडल मेकअप",
          "फ़ुल बॉडी वैक्स",
          "फ़ुल बॉडी क्लीनअप",
          "फ़ुल बॉडी मसाज",
          "ब्राइडल फ़ेशियल और ब्राइडल ब्लीच",
          "थ्रेडिंग और फ़ेशियल हेयर रिमूवल",
          "हेयर कटिंग और ट्रिमिंग",
          "मैनीक्योर और पेडीक्योर",
          "टेम्पररी नेल्स",
        ],
        note: "लहंगा और ज्वेलरी ऑप्शनल हैं।",
      },
      {
        id: "bodypolish",
        name: "बॉडी पॉलिश",
        includes: [
          "ब्राइडल मेकअप",
          "फ़ुल बॉडी वैक्स",
          "फ़ुल बॉडी क्लींज़िंग और पॉलिशिंग",
          "फ़ुल बॉडी मसाज",
          "ब्राइडल फ़ेशियल और ब्राइडल ब्लीच",
          "थ्रेडिंग और फ़ेशियल हेयर रिमूवल",
          "हेयर कटिंग और ट्रिमिंग",
          "मैनीक्योर और पेडीक्योर",
          "टेम्पररी नेल्स",
        ],
        note: "लहंगा और ज्वेलरी ऑप्शनल हैं।",
      },
      {
        id: "royal",
        name: "रॉयल लग्ज़री",
        includes: [
          "सिग्नेचर ब्राइडल मेकअप",
          "फ़ुल बॉडी वैक्स",
          "फ़ुल बॉडी क्लींज़िंग और पॉलिशिंग",
          "फ़ुल बॉडी मसाज",
          "ब्राइडल फ़ेशियल और ब्राइडल ब्लीच",
          "थ्रेडिंग और फ़ेशियल हेयर रिमूवल",
          "हेयर कटिंग और ट्रिमिंग",
          "मैनीक्योर और पेडीक्योर",
          "टेम्पररी नेल्स",
        ],
        note: "लहंगा और ज्वेलरी ऑप्शनल हैं।",
      },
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
    /** Only facts the owner has given. The hours line must match `visit.hours`. */
    items: [
      { id: "team", text: "ब्राइडल स्पेशलिस्ट टीम", line: "आपके ख़ास दिन के हर लुक पर पूरा ध्यान।" },
      { id: "hd", text: "HD और एयरब्रश मेकअप", line: "साफ़, निखरा फ़िनिश जो फ़ोटो और वीडियो में भी सुंदर दिखे।" },
      { id: "products", text: "प्रोफ़ेशनल-ग्रेड प्रोडक्ट्स", line: "हर मेकअप सर्विस में, बिना किसी समझौते के।" },
      { id: "hygiene", text: "साफ़-सफ़ाई और साफ़ औज़ार", line: "आपकी त्वचा की देखभाल, साफ़-सुथरे माहौल में।" },
      { id: "home", text: "घर पर आकर भी मेकअप", line: "शादी की भागदौड़ में, हम ख़ुद आपके पास आते हैं।" },
      { id: "all", text: "मेकअप, बाल, स्किन, नेल्स और मेहंदी", line: "दुल्हन की पूरी तैयारी, एक ही जगह।" },
      { id: "days", text: "हफ़्ते के सातों दिन खुले", line: "हर दिन सुबह 7 बजे से रात 9 बजे तक।" },
    ],
  },

  reviews: {
    title: "ग्राहकों की *ज़ुबानी*",
    placeholder: "यहाँ Instagram या Google से एक असली रिव्यू आएगा।",
    on: "{source} पर रिव्यू",
    video: "वीडियो रिव्यू",
    videoLine: "हमारी दो ग्राहक अपना अनुभव बता रही हैं। Instagram पर देखें।",
  },

  instagram: {
    title: "233K *परिवार* के साथ जुड़ें",
    cta: "Instagram पर देखें",
    tile: "Instagram पर देखें",
  },

  youtube: {
    title: "YouTube पर भी *जुड़ें*",
    cta: "YouTube पर देखें",
  },

  book: {
    title: "अपनी तारीख़ *पक्की* करें",
    line: "नाम, फ़ोन और तारीख़ भरें, WhatsApp अपने आप खुल जाएगा।",
    privacy: "आपकी जानकारी कहीं सेव नहीं होती, सीधे WhatsApp पर जाती है।",
    fields: {
      name: "आपका नाम",
      phone: "मोबाइल नंबर",
      service: "कौन-सी सेवा चाहिए?",
      date: "शादी या फ़ंक्शन की तारीख़",
      message: "कुछ और बताना हो तो लिखें",
    },
    optional: "ज़रूरी नहीं",
    servicePlaceholder: "जैसे: ब्राइडल मेकअप, Gold पैकेज",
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
    address: "Diamond Beauty Parlour, कच्छवा रोड, ठठरा, वाराणसी, उत्तर प्रदेश",
    hoursLabel: "खुलने का समय",
    hours: "सोमवार से रविवार, सुबह 7 बजे से रात 9 बजे तक",
    directions: "रास्ता देखें",
    mapTitle: "Google Maps पर Diamond Beauty Parlour",
  },

  faq: {
    title: "आपके *सवाल*",
    items: [
      { q: "एडवांस कितना देना होता है?", a: "ब्राइडल मेकअप की बुकिंग पक्की करने के लिए ₹2,000 एडवांस देना होता है।" },
      { q: "क्या ट्रायल लुक मिलता है?", a: "नहीं, हम ट्रायल लुक नहीं देते।" },
      { q: "क्या घर पर आकर मेकअप होता है?", a: "हाँ, हम घर पर आकर भी मेकअप करते हैं। फ़ाइनल प्राइस जगह के हिसाब से तय होता है।" },
      { q: "बुकिंग कितने दिन पहले करें?", a: "कम से कम 10 दिन पहले बुकिंग करें। आप चाहें तो इससे पहले कभी भी बुक कर सकते हैं।" },
      { q: "कौन से प्रोडक्ट्स इस्तेमाल होते हैं?", a: "हम अपनी सभी मेकअप सेवाओं में प्रोफ़ेशनल-ग्रेड प्रोडक्ट्स ही इस्तेमाल करते हैं।" },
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
  photoMissing: "Photo not available yet",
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
    sentence: "Varanasi's trusted bridal makeup team, Kachhwa Road, Thathara.",
    tagline: "Varanasi's trusted bridal makeup artist",
  },

  trust: ["233K Instagram family", "Kachhwa Road, Thathara, Varanasi", "Bridal, hair and skin under one roof"],

  services: {
    title: "What we *do*",
    intro: "From the wedding day to everyday care, all under one roof.",
    from: "Starting from {price}",
    more: "Many more services available.",
    ask: "Ask us on WhatsApp",
    askMessage: "Hi Diamond Beauty Parlour! I'd like to know about your services.",
    items: [
      { id: "bridal", name: "Bridal Makeup", line: "Red lehenga, green kundan necklace, maang tikka and nath: the full bridal look." },
      { id: "party", name: "Party Makeup", line: "Purple lehenga, big chandbali earrings and soft glam makeup." },
      { id: "engagement", name: "Engagement Look", line: "Mint green saree, maang tikka, diamond necklace and soft open curls." },
      { id: "hair", name: "Hair Styling", line: "A red rose bun and a long braid dressed in white flowers." },
      { id: "skin", name: "Facial and Skin Care", line: "Diamond or Gold glow facial, bleach, cleanup and de-tan." },
      { id: "waxing", name: "Waxing and Body Care", line: "Full body wax, hand and leg wax, body polishing and massage." },
      { id: "nails", name: "Nail Art and Extensions", line: "White French tips with gold lines, glitter and stones." },
      { id: "mehandi", name: "Mehandi", line: "Bridal and festive organic henna designs." },
    ],
  },

  looks: {
    title: "Every bride, a different *look*.",
    intro: "Tap any photo to see our brides' looks.",
    show: "Show {name}",
    ask: "Want this look? Ask on WhatsApp",
    askMessage: "Hi Diamond Beauty Parlour! I'd love a look like \"{name}\".",
    items: ["Two Brides, Red Lehengas", "Maroon Velvet, Gajra Braid", "Red Lehenga, Green Kundan", "Polki Necklace, Gajra Bun", "Matha Patti, Maroon Lehenga", "Red Lehenga, Pink Dupatta"],
  },

  packages: {
    title: "Bridal *packages*",
    intro: "Seven packages, so you can choose by your day and your budget.",
    popular: "Most popular",
    includes: "What's included",
    ask: "Ask about this package",
    askMessage: "Hi Diamond Beauty Parlour! I'd like to know about the {name} bridal package ({price}).",
    note: "The final price depends on HD or airbrush makeup, hair length and venue location.",
    items: [
      {
        id: "classic",
        name: "Classic Offer",
        includes: ["Bridal makeup", "Lehenga and jewellery included in the offer", "Temporary nails"],
        note: "No pre-bridal services included.",
      },
      {
        id: "silver",
        name: "Silver",
        includes: [
          "Bridal makeup",
          "Lehenga and jewellery included in the offer",
          "Bridal bleach and bridal facial",
          "Threading and facial hair removal",
          "Hair cutting",
          "Hand wax, massage and underarms wax",
          "Half leg wax and massage",
          "Temporary nails",
        ],
        note: "",
      },
      {
        id: "gold",
        name: "Gold",
        includes: [
          "Bridal makeup",
          "Hand wax, hand cleansing and hand polishing",
          "Bridal facial and bridal bleach",
          "Threading and facial hair removal",
          "Hair cutting and trimming",
          "Temporary nails",
        ],
        note: "Lehenga and jewellery optional.",
      },
      {
        id: "diamond",
        name: "Diamond",
        includes: [
          "Bridal makeup",
          "Full body wax",
          "Hand cleansing and polishing",
          "Bridal facial and bridal bleach",
          "Threading and facial hair removal",
          "Hair cutting and trimming",
          "Temporary nails",
        ],
        note: "Lehenga and jewellery optional.",
      },
      {
        id: "bodycare",
        name: "Body Care",
        includes: [
          "Bridal makeup",
          "Full body wax",
          "Full body cleanup",
          "Full body massage",
          "Bridal facial and bridal bleach",
          "Threading and facial hair removal",
          "Hair cutting and trimming",
          "Manicure and pedicure",
          "Temporary nails",
        ],
        note: "Lehenga and jewellery optional.",
      },
      {
        id: "bodypolish",
        name: "Body Polish",
        includes: [
          "Bridal makeup",
          "Full body wax",
          "Full body cleansing and polishing",
          "Full body massage",
          "Bridal facial and bridal bleach",
          "Threading and facial hair removal",
          "Hair cutting and trimming",
          "Manicure and pedicure",
          "Temporary nails",
        ],
        note: "Lehenga and jewellery optional.",
      },
      {
        id: "royal",
        name: "Royal Luxury",
        includes: [
          "Signature bridal makeup",
          "Full body wax",
          "Full body cleansing and polishing",
          "Full body massage",
          "Bridal facial and bridal bleach",
          "Threading and facial hair removal",
          "Hair cutting and trimming",
          "Manicure and pedicure",
          "Temporary nails",
        ],
        note: "Lehenga and jewellery optional.",
      },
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
    items: [
      { id: "team", text: "Bridal specialist team", line: "Full attention on every look of your big day, start to finish." },
      { id: "hd", text: "HD and airbrush makeup", line: "A clean, radiant finish that looks just as good in photos and video." },
      { id: "products", text: "Professional-grade products", line: "In every makeup service, with no shortcuts." },
      { id: "hygiene", text: "Hygiene and clean tools", line: "Your skin cared for in a clean, tidy space." },
      { id: "home", text: "Makeup at your home too", line: "On a busy wedding day, we come to you." },
      { id: "all", text: "Makeup, hair, skin, nails and mehandi", line: "Your whole bridal prep, under one roof." },
      { id: "days", text: "Open all 7 days", line: "Every day, 7 AM to 9 PM." },
    ],
  },

  reviews: {
    title: "In our clients' *words*",
    placeholder: "A real review from Instagram or Google goes here.",
    on: "Review on {source}",
    video: "Video review",
    videoLine: "Two of our clients talk about their experience. Watch on Instagram.",
  },

  instagram: {
    title: "Join our 233K *family*",
    cta: "See us on Instagram",
    tile: "See on Instagram",
  },

  youtube: {
    title: "Join us on *YouTube*",
    cta: "See us on YouTube",
  },

  book: {
    title: "Lock in your *date*",
    line: "Fill in your name, phone and date, and WhatsApp opens on its own.",
    privacy: "Nothing is saved anywhere. Your details go straight to WhatsApp.",
    fields: {
      name: "Your name",
      phone: "Mobile number",
      service: "Which service do you need?",
      date: "Wedding or event date",
      message: "Anything else we should know",
    },
    optional: "optional",
    servicePlaceholder: "e.g. Bridal makeup, Gold package",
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
    address: "Diamond Beauty Parlour, Kachhwa Road, Thathara, Varanasi, Uttar Pradesh",
    hoursLabel: "Open hours",
    hours: "Monday to Sunday, 7:00 AM to 9:00 PM",
    directions: "Get directions",
    mapTitle: "Diamond Beauty Parlour on Google Maps",
  },

  faq: {
    title: "Your *questions*",
    items: [
      { q: "How much advance do I need to pay?", a: "A ₹2,000 advance confirms your bridal makeup booking." },
      { q: "Do you offer a trial look?", a: "No, we don't offer trial looks." },
      { q: "Do you provide makeup at home?", a: "Yes, we also do makeup at your home. The final price depends on the location." },
      { q: "How many days in advance should I book?", a: "Please book at least 10 days ahead. You're welcome to book earlier, whenever it suits you." },
      { q: "Which products do you use?", a: "We use professional-grade products for all our makeup services." },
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
