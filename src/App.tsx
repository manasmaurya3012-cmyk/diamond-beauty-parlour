import { LazyMotion, MotionConfig } from "motion/react";
import { LangProvider, useLang } from "./lib/lang";
import { BookForm } from "./sections/BookForm";
import { BridalLooks } from "./sections/BridalLooks";
import { FAQ } from "./sections/FAQ";
import { FindUs } from "./sections/FindUs";
import { Footer } from "./sections/Footer";
import { Hero } from "./sections/Hero";
import { HowItWorks } from "./sections/HowItWorks";
import { Instagram } from "./sections/Instagram";
import { YouTube } from "./sections/YouTube";
import { Navbar } from "./sections/Navbar";
import { Packages } from "./sections/Packages";
import { Reviews } from "./sections/Reviews";
import { Services } from "./sections/Services";
import { StickyBar } from "./sections/StickyBar";
import { TrustStrip } from "./sections/TrustStrip";
import { WhyDiamond } from "./sections/WhyDiamond";

const loadMotionFeatures = () => import("./lib/motionFeatures").then((mod) => mod.default);

function Page() {
  const { t } = useLang();
  return (
    <>
      <a href="#book" className="skip-link">
        {t.skip}
      </a>
      <Navbar />
      <main>
        <Hero />
        <TrustStrip />
        <Services />
        <BridalLooks />
        <Packages />
        <HowItWorks />
        <WhyDiamond />
        <Reviews />
        <Instagram />
        <YouTube />
        <BookForm />
        <FindUs />
        <FAQ />
      </main>
      <Footer />
      <StickyBar />
    </>
  );
}

export default function App() {
  return (
    <LangProvider>
      <LazyMotion features={loadMotionFeatures} strict>
        <MotionConfig reducedMotion="user">
          <Page />
        </MotionConfig>
      </LazyMotion>
    </LangProvider>
  );
}
